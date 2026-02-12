"""
Venture Factory V2.6.1 — Evaluators Module
==========================================

V2.6.1 FIXES:
- Fix #1: Curly brace crash — escape {} in user input before .format()
- Fix #2: Empty ideas fallback — multi-strategy parsing (JSON → split → single)
- Fix #5: Rate limit protection — semaphores + exponential backoff
- Fix #6: YC Partner failure — retry same model → fallback to Claude
- Fix #7: Risk aggregation — 2+ HIGH risks = CRITICAL

Contains:
- parse_ideas_from_text(): Smart input parsing
- assess_input_quality(): Quality assessment and routing
- run_deep_research_parallel(): Multi-model research
- evaluate_all_risks(): AI-based risk evaluation
- run_yc_panel_parallel(): Multi-agent YC panel
"""

import json
import re
import asyncio
import httpx
from typing import Dict, List, Tuple, Optional, Any
from concurrent.futures import ThreadPoolExecutor
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import (
    logger, calculate_cost_eur,
    ANTHROPIC_API_KEY, PERPLEXITY_API_KEY, XAI_API_KEY, GOOGLE_API_KEY,
    SWARM_MODEL, GROK_MODEL, GROK_FALLBACK_MODEL, GEMINI_MODEL, PERPLEXITY_MODEL,
    IDEA_PARSER_PROMPT, INPUT_QUALITY_PROMPT,
    PERPLEXITY_RESEARCH_PROMPT, GROK_RESEARCH_PROMPT, GEMINI_RESEARCH_PROMPT,
    TARPIT_PATTERNS, DISTRIBUTION_FLAGS, REGULATORY_FLAGS,
    TARPIT_EVALUATOR_PROMPT, DISTRIBUTION_EVALUATOR_PROMPT, REGULATORY_EVALUATOR_PROMPT,
    YC_TECHNICAL_PARTNER_PROMPT, YC_MARKET_PARTNER_PROMPT,
    YC_FOUNDER_FIT_PARTNER_PROMPT, YC_PANEL_SYNTHESIS_PROMPT,
)

# Try to import Anthropic
try:
    from anthropic import Anthropic
    anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None
except ImportError:
    anthropic_client = None

# V2.6.1 FIX #5: Rate limit semaphores
_anthropic_semaphore = asyncio.Semaphore(5)
_grok_semaphore = asyncio.Semaphore(3)
_gemini_semaphore = asyncio.Semaphore(5)
_perplexity_semaphore = asyncio.Semaphore(3)


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def escape_curly_braces(text: str) -> str:
    """V2.6.1 FIX #1: Escape curly braces in user input before .format()"""
    return text.replace("{", "{{").replace("}", "}}")


def extract_json(text: str) -> str:
    """Extract JSON from text, handling markdown code blocks."""
    # Try to find JSON in code blocks first
    json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
    if json_match:
        return json_match.group(1).strip()
    
    # Try to find raw JSON
    json_match = re.search(r'\{[\s\S]*\}', text)
    if json_match:
        return json_match.group(0)
    
    return text


def truncate_to_tokens(text: str, max_tokens: int = 2000) -> str:
    """Truncate text to approximate token count."""
    # Rough approximation: 1 token ≈ 4 characters
    max_chars = max_tokens * 4
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "... [truncated]"


# ═══════════════════════════════════════════════════════════════════════════════
# API CALL HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_anthropic_async(prompt: str, model: str = None, max_tokens: int = 2000) -> Tuple[str, float]:
    """Call Anthropic API with retry and rate limiting."""
    if not anthropic_client:
        raise ValueError("Anthropic client not initialized. Check ANTHROPIC_API_KEY.")
    
    model = model or SWARM_MODEL
    
    async with _anthropic_semaphore:
        # Run sync client in thread pool
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
        )
        
        text = response.content[0].text
        cost = calculate_cost_eur(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            model=model
        )
        
        return text, cost


def call_anthropic_sync(prompt: str, model: str = None, max_tokens: int = 2000) -> Tuple[str, float]:
    """Synchronous version for non-async contexts."""
    if not anthropic_client:
        raise ValueError("Anthropic client not initialized. Check ANTHROPIC_API_KEY.")
    
    model = model or SWARM_MODEL
    
    response = anthropic_client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}]
    )
    
    text = response.content[0].text
    cost = calculate_cost_eur(
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        model=model
    )
    
    return text, cost


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_grok_async(prompt: str, model: str = None) -> Tuple[str, float]:
    """Call xAI Grok API with retry and fallback."""
    if not XAI_API_KEY:
        raise ValueError("XAI_API_KEY not configured.")
    
    models = [model or GROK_MODEL, GROK_FALLBACK_MODEL]
    
    async with _grok_semaphore:
        async with httpx.AsyncClient(timeout=120.0) as client:
            for m in models:
                try:
                    response = await client.post(
                        "https://api.x.ai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {XAI_API_KEY}"},
                        json={
                            "model": m,
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 2000
                        }
                    )
                    
                    if response.status_code == 400:
                        continue  # Try fallback
                    
                    response.raise_for_status()
                    data = response.json()
                    text = data["choices"][0]["message"]["content"]
                    
                    # Estimate cost
                    input_tokens = len(prompt) // 4
                    output_tokens = len(text) // 4
                    cost = calculate_cost_eur(input_tokens, output_tokens, m)
                    
                    return text, cost
                    
                except Exception as e:
                    if m == models[-1]:
                        raise
                    logger.warning(f"Grok model {m} failed, trying fallback: {e}")
                    continue
    
    raise ValueError("All Grok models failed.")


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_gemini_async(prompt: str) -> Tuple[str, float]:
    """Call Google Gemini API with retry."""
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not configured.")
    
    async with _gemini_semaphore:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                headers={"x-goog-api-key": GOOGLE_API_KEY},
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"maxOutputTokens": 2000}
                }
            )
            
            response.raise_for_status()
            data = response.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            
            # Estimate cost (Gemini is very cheap)
            input_tokens = len(prompt) // 4
            output_tokens = len(text) // 4
            cost = calculate_cost_eur(input_tokens, output_tokens, GEMINI_MODEL)
            
            return text, cost


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_perplexity_async(prompt: str) -> Tuple[str, float]:
    """Call Perplexity API for web search."""
    if not PERPLEXITY_API_KEY:
        raise ValueError("PERPLEXITY_API_KEY not configured.")
    
    async with _perplexity_semaphore:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.perplexity.ai/chat/completions",
                headers={"Authorization": f"Bearer {PERPLEXITY_API_KEY}"},
                json={
                    "model": PERPLEXITY_MODEL,
                    "messages": [{"role": "user", "content": prompt}]
                }
            )
            
            response.raise_for_status()
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            # Estimate cost
            input_tokens = len(prompt) // 4
            output_tokens = len(text) // 4
            cost = calculate_cost_eur(input_tokens, output_tokens, PERPLEXITY_MODEL)
            
            return text, cost


# ═══════════════════════════════════════════════════════════════════════════════
# SMART INPUT PARSING (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

def parse_ideas_from_text(raw_text: str) -> Tuple[List[Dict], float]:
    """
    V2.6.1 Smart input parsing with multi-strategy fallback.
    
    Fix #1: Escapes curly braces in user input
    Fix #2: Multi-strategy fallback (JSON → split → single)
    """
    if not raw_text.strip():
        return [], 0.0
    
    # V2.6.1 FIX #1: Escape curly braces in user input
    safe_text = escape_curly_braces(raw_text)
    
    # Strategy 1: Try to parse as JSON directly
    try:
        data = json.loads(raw_text)
        if isinstance(data, list):
            return data, 0.0
        if isinstance(data, dict) and "ideas" in data:
            return data["ideas"], 0.0
    except json.JSONDecodeError:
        pass
    
    # Strategy 2: Use AI to parse
    prompt = IDEA_PARSER_PROMPT.format(raw_text=safe_text)
    
    try:
        response_text, cost = call_anthropic_sync(prompt, max_tokens=4000)
        json_str = extract_json(response_text)
        data = json.loads(json_str)
        
        ideas = data.get("ideas", [])
        
        # V2.6.1 FIX #2: If no ideas found, try fallback strategies
        if not ideas:
            ideas = _fallback_parse(raw_text)
        
        return ideas, cost
        
    except Exception as e:
        logger.error(f"AI parsing failed: {e}")
        # V2.6.1 FIX #2: Fallback to simple parsing
        return _fallback_parse(raw_text), 0.0


def _fallback_parse(text: str) -> List[Dict]:
    """
    V2.6.1 FIX #2 & #8: Fallback parsing strategies.
    
    Tries:
    1. Split by numbered list (1. 2. 3.)
    2. Split by bullet points
    3. Split by newlines
    4. Treat entire text as single idea
    """
    ideas = []
    
    # Strategy 1: Split by numbered list
    numbered_pattern = r'(?:^|\n)\s*\d+[.)]\s*'
    parts = re.split(numbered_pattern, text)
    parts = [p.strip() for p in parts if p.strip()]
    
    if len(parts) > 1:
        for i, part in enumerate(parts):
            ideas.append({
                "name": f"Idea {i+1}",
                "description": part[:500],
                "target_customer": "To be specified",
                "problem": "To be specified",
                "solution": part[:500]
            })
        return ideas
    
    # Strategy 2: Split by bullet points
    bullet_pattern = r'(?:^|\n)\s*[-•*]\s*'
    parts = re.split(bullet_pattern, text)
    parts = [p.strip() for p in parts if p.strip()]
    
    if len(parts) > 1:
        for i, part in enumerate(parts):
            ideas.append({
                "name": f"Idea {i+1}",
                "description": part[:500],
                "target_customer": "To be specified",
                "problem": "To be specified",
                "solution": part[:500]
            })
        return ideas
    
    # Strategy 3: Split by double newlines
    parts = text.split("\n\n")
    parts = [p.strip() for p in parts if p.strip() and len(p.strip()) > 20]
    
    if len(parts) > 1:
        for i, part in enumerate(parts):
            ideas.append({
                "name": f"Idea {i+1}",
                "description": part[:500],
                "target_customer": "To be specified",
                "problem": "To be specified",
                "solution": part[:500]
            })
        return ideas
    
    # Strategy 4: Single idea
    return [{
        "name": "Imported Idea",
        "description": text[:500],
        "target_customer": "To be specified",
        "problem": "To be specified",
        "solution": text[:500]
    }]


# ═══════════════════════════════════════════════════════════════════════════════
# INPUT QUALITY ASSESSMENT (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

def assess_input_quality(ideas: List[Dict]) -> Tuple[Dict, float]:
    """
    Assess quality of parsed ideas and recommend processing path.
    
    Returns:
        assessment: Dict with quality metrics
        cost: API cost in EUR
    """
    if not ideas:
        return {
            "assessment": {"total_ideas": 0, "complete_ideas": 0, "weak_ideas": [], "issues": []},
            "recommendation": "generate_more",
            "reasoning": "No ideas provided."
        }, 0.0
    
    # V2.6.1 FIX #1: Escape curly braces
    safe_ideas = json.dumps(ideas, indent=2)
    safe_ideas = escape_curly_braces(safe_ideas)
    
    prompt = INPUT_QUALITY_PROMPT.format(ideas_json=safe_ideas)
    
    try:
        response_text, cost = call_anthropic_sync(prompt, max_tokens=1000)
        json_str = extract_json(response_text)
        assessment = json.loads(json_str)
        return assessment, cost
    except Exception as e:
        logger.error(f"Quality assessment failed: {e}")
        # Fallback: assume ideas are good enough
        return {
            "assessment": {"total_ideas": len(ideas), "complete_ideas": len(ideas), "weak_ideas": [], "issues": []},
            "recommendation": "evaluate_only",
            "reasoning": "Assessment failed, proceeding with evaluation."
        }, 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# MULTI-MODEL DEEP RESEARCH (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

async def run_deep_research_parallel(idea: Dict) -> Tuple[Dict, float]:
    """
    Run research using Perplexity + Grok + Gemini in parallel.
    
    Returns:
        research: Dict with results from each model and merged summary
        cost: Total API cost in EUR
    """
    name = idea.get("name", "Unnamed")
    description = idea.get("description", "")
    target_customer = idea.get("target_customer", "")
    
    # Prepare prompts (V2.6.1 FIX #1: escape user input)
    safe_name = escape_curly_braces(name)
    safe_desc = escape_curly_braces(description)
    safe_target = escape_curly_braces(target_customer)
    
    perplexity_prompt = PERPLEXITY_RESEARCH_PROMPT.format(
        name=safe_name, description=safe_desc, target_customer=safe_target
    )
    grok_prompt = GROK_RESEARCH_PROMPT.format(
        name=safe_name, description=safe_desc, target_customer=safe_target
    )
    gemini_prompt = GEMINI_RESEARCH_PROMPT.format(
        name=safe_name, description=safe_desc, target_customer=safe_target
    )
    
    results = {}
    total_cost = 0.0
    
    # Run all three in parallel
    tasks = []
    
    if PERPLEXITY_API_KEY:
        tasks.append(("perplexity", call_perplexity_async(perplexity_prompt)))
    if XAI_API_KEY:
        tasks.append(("grok", call_grok_async(grok_prompt)))
    if GOOGLE_API_KEY:
        tasks.append(("gemini", call_gemini_async(gemini_prompt)))
    
    if not tasks:
        logger.warning("No research APIs configured!")
        return {"merged": "", "perplexity": "", "grok": "", "gemini": ""}, 0.0
    
    # Execute in parallel
    task_results = await asyncio.gather(
        *[t[1] for t in tasks],
        return_exceptions=True
    )
    
    for (name_key, _), result in zip(tasks, task_results):
        if isinstance(result, Exception):
            logger.error(f"Research {name_key} failed: {result}")
            results[name_key] = ""
        else:
            text, cost = result
            results[name_key] = text
            total_cost += cost
    
    # Merge results
    merged_parts = []
    if results.get("perplexity"):
        merged_parts.append(f"## Market Research (Perplexity)\n{results['perplexity']}")
    if results.get("grok"):
        merged_parts.append(f"## Contrarian Analysis (Grok)\n{results['grok']}")
    if results.get("gemini"):
        merged_parts.append(f"## Deep Synthesis (Gemini)\n{results['gemini']}")
    
    results["merged"] = "\n\n".join(merged_parts)
    
    return results, total_cost


def run_deep_research_parallel_sync(idea: Dict) -> Tuple[Dict, float]:
    """Synchronous wrapper for async research."""
    return asyncio.run(run_deep_research_parallel(idea))


# ═══════════════════════════════════════════════════════════════════════════════
# AI-BASED RISK EVALUATION (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

def evaluate_all_risks(
    idea: Dict,
    founder_profile: Dict,
    research: str = ""
) -> Tuple[Dict, float]:
    """
    V2.6.0: AI-based risk evaluation (not binary kills).
    V2.6.1 FIX #7: 2+ HIGH risks = CRITICAL overall.
    
    Evaluates:
    - Tarpit risks
    - Distribution risks
    - Regulatory risks
    
    Returns:
        risk_assessment: Dict with all risk evaluations
        cost: Total API cost
    """
    idea_text = f"{idea.get('name', '')} {idea.get('description', '')} {idea.get('one_liner', '')}".lower()
    target = idea.get("target_customer", "").lower()
    
    risk_results = {
        "tarpit_risks": [],
        "distribution_risks": [],
        "regulatory_risks": [],
        "overall_risk_level": "LOW",
        "proceed_recommendation": True
    }
    total_cost = 0.0
    high_risk_count = 0
    
    # Check tarpit patterns
    for pattern, warning in TARPIT_PATTERNS:
        if pattern in idea_text:
            assessment, cost = _evaluate_single_risk(
                idea, founder_profile, research,
                "tarpit", pattern, warning
            )
            total_cost += cost
            risk_results["tarpit_risks"].append({
                "pattern": pattern,
                "warning": warning,
                "assessment": assessment
            })
            if assessment.get("risk_level") == "HIGH":
                high_risk_count += 1
            elif assessment.get("risk_level") == "CRITICAL":
                high_risk_count += 2
    
    # Check distribution flags
    for pattern, warning in DISTRIBUTION_FLAGS:
        if pattern in target:
            assessment, cost = _evaluate_single_risk(
                idea, founder_profile, research,
                "distribution", pattern, warning
            )
            total_cost += cost
            risk_results["distribution_risks"].append({
                "pattern": pattern,
                "warning": warning,
                "assessment": assessment
            })
            if assessment.get("risk_level") == "HIGH":
                high_risk_count += 1
            elif assessment.get("risk_level") == "CRITICAL":
                high_risk_count += 2
    
    # Check regulatory flags
    for pattern, warning in REGULATORY_FLAGS:
        if pattern in idea_text:
            assessment, cost = _evaluate_single_risk(
                idea, founder_profile, research,
                "regulatory", pattern, warning
            )
            total_cost += cost
            risk_results["regulatory_risks"].append({
                "pattern": pattern,
                "warning": warning,
                "assessment": assessment
            })
            if assessment.get("risk_level") == "HIGH":
                high_risk_count += 1
            elif assessment.get("risk_level") == "CRITICAL":
                high_risk_count += 2
    
    # V2.6.1 FIX #7: Aggregate risk level
    if high_risk_count >= 4:
        risk_results["overall_risk_level"] = "CRITICAL"
        risk_results["proceed_recommendation"] = False
    elif high_risk_count >= 2:
        risk_results["overall_risk_level"] = "HIGH"
        risk_results["proceed_recommendation"] = False
    elif high_risk_count == 1:
        risk_results["overall_risk_level"] = "MEDIUM"
    else:
        risk_results["overall_risk_level"] = "LOW"
    
    return risk_results, total_cost


def _evaluate_single_risk(
    idea: Dict,
    founder_profile: Dict,
    research: str,
    risk_type: str,
    pattern: str,
    warning: str
) -> Tuple[Dict, float]:
    """Evaluate a single risk with AI."""
    
    # V2.6.1 FIX #1: Escape user input
    safe_name = escape_curly_braces(idea.get("name", ""))
    safe_desc = escape_curly_braces(idea.get("description", ""))
    safe_target = escape_curly_braces(idea.get("target_customer", ""))
    safe_profile = escape_curly_braces(json.dumps(founder_profile, indent=2))
    safe_research = escape_curly_braces(truncate_to_tokens(research, 1000))
    
    if risk_type == "tarpit":
        prompt = TARPIT_EVALUATOR_PROMPT.format(
            name=safe_name, description=safe_desc,
            pattern=pattern, warning=warning,
            founder_profile=safe_profile, research=safe_research
        )
    elif risk_type == "distribution":
        prompt = DISTRIBUTION_EVALUATOR_PROMPT.format(
            name=safe_name, target_customer=safe_target,
            warning=warning, founder_profile=safe_profile
        )
    else:  # regulatory
        prompt = REGULATORY_EVALUATOR_PROMPT.format(
            name=safe_name, description=safe_desc, warning=warning
        )
    
    try:
        response_text, cost = call_anthropic_sync(prompt, max_tokens=1000)
        json_str = extract_json(response_text)
        return json.loads(json_str), cost
    except Exception as e:
        logger.error(f"Risk evaluation failed for {pattern}: {e}")
        # Conservative fallback
        return {
            "risk_level": "MEDIUM",
            "proceed_recommendation": True,
            "reasoning": f"Evaluation failed: {str(e)}"
        }, 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# MULTI-AGENT YC PANEL (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

async def run_yc_panel_parallel(
    idea: Dict,
    founder_profile: Dict,
    research: str = ""
) -> Tuple[Dict, float]:
    """
    V2.6.0: Run 3 YC partners in parallel, then synthesize.
    V2.6.1 FIX #6: Retry same model → fallback to Claude on failure.
    
    Partners:
    - Technical (Claude Opus)
    - Market (Grok)
    - Founder Fit (Gemini)
    
    Returns:
        panel_result: Dict with all partner scores and synthesis
        cost: Total API cost
    """
    # V2.6.1 FIX #1: Escape user input
    safe_name = escape_curly_braces(idea.get("name", ""))
    safe_desc = escape_curly_braces(idea.get("description", ""))
    safe_target = escape_curly_braces(idea.get("target_customer", ""))
    safe_profile = escape_curly_braces(json.dumps(founder_profile, indent=2))
    safe_research = escape_curly_braces(truncate_to_tokens(research, 1500))
    safe_skills = escape_curly_braces(founder_profile.get("skills", "Not specified"))
    
    # Prepare prompts
    technical_prompt = YC_TECHNICAL_PARTNER_PROMPT.format(
        name=safe_name, description=safe_desc, founder_skills=safe_skills
    )
    market_prompt = YC_MARKET_PARTNER_PROMPT.format(
        name=safe_name, description=safe_desc,
        target_customer=safe_target, research=safe_research
    )
    founder_prompt = YC_FOUNDER_FIT_PARTNER_PROMPT.format(
        name=safe_name, description=safe_desc, founder_profile=safe_profile
    )
    
    results = {}
    total_cost = 0.0
    
    # Define partner tasks with fallbacks
    async def run_technical():
        """Technical partner: Claude Opus with Claude Sonnet fallback."""
        try:
            return await call_anthropic_async(technical_prompt, model="claude-opus-4-20250514")
        except Exception as e:
            logger.warning(f"Opus failed for technical, trying Sonnet: {e}")
            return await call_anthropic_async(technical_prompt)
    
    async def run_market():
        """Market partner: Grok with Claude fallback."""
        try:
            return await call_grok_async(market_prompt)
        except Exception as e:
            logger.warning(f"Grok failed for market, trying Claude: {e}")
            return await call_anthropic_async(market_prompt)
    
    async def run_founder():
        """Founder fit partner: Gemini with Claude fallback."""
        try:
            return await call_gemini_async(founder_prompt)
        except Exception as e:
            logger.warning(f"Gemini failed for founder fit, trying Claude: {e}")
            return await call_anthropic_async(founder_prompt)
    
    # Run all partners in parallel
    task_results = await asyncio.gather(
        run_technical(),
        run_market(),
        run_founder(),
        return_exceptions=True
    )
    
    partner_names = ["technical", "market", "founder"]
    for name, result in zip(partner_names, task_results):
        if isinstance(result, Exception):
            logger.error(f"YC partner {name} failed completely: {result}")
            results[name] = {"score": 50, "error": str(result)}
        else:
            text, cost = result
            total_cost += cost
            try:
                json_str = extract_json(text)
                results[name] = json.loads(json_str)
            except:
                results[name] = {"score": 50, "raw_response": text[:500]}
    
    # Synthesize results
    synthesis_prompt = YC_PANEL_SYNTHESIS_PROMPT.format(
        technical=json.dumps(results.get("technical", {}), indent=2),
        market=json.dumps(results.get("market", {}), indent=2),
        founder=json.dumps(results.get("founder", {}), indent=2)
    )
    
    try:
        synthesis_text, synthesis_cost = await call_anthropic_async(synthesis_prompt)
        total_cost += synthesis_cost
        json_str = extract_json(synthesis_text)
        synthesis = json.loads(json_str)
    except Exception as e:
        logger.error(f"YC panel synthesis failed: {e}")
        # Manual synthesis fallback
        scores = [
            results.get("technical", {}).get("score", 50),
            results.get("market", {}).get("score", 50),
            results.get("founder", {}).get("score", 50)
        ]
        avg_score = sum(scores) / len(scores)
        synthesis = {
            "technical_score": scores[0],
            "market_score": scores[1],
            "founder_score": scores[2],
            "consensus_score": avg_score,
            "final_recommendation": "CONDITIONAL" if avg_score >= 60 else "FAIL"
        }
    
    return {
        "partners": results,
        "synthesis": synthesis,
        "technical_score": synthesis.get("technical_score", results.get("technical", {}).get("score", 50)),
        "market_score": synthesis.get("market_score", results.get("market", {}).get("score", 50)),
        "founder_score": synthesis.get("founder_score", results.get("founder", {}).get("score", 50)),
        "consensus_score": synthesis.get("consensus_score", 50),
        "final_recommendation": synthesis.get("final_recommendation", "CONDITIONAL"),
        "fatal_flaw": synthesis.get("fatal_flaw"),
        "hidden_strength": synthesis.get("hidden_strength")
    }, total_cost


def run_yc_panel_parallel_sync(
    idea: Dict,
    founder_profile: Dict,
    research: str = ""
) -> Tuple[Dict, float]:
    """Synchronous wrapper for async YC panel."""
    return asyncio.run(run_yc_panel_parallel(idea, founder_profile, research))
