"""
Venture Factory V2.6.1 — Swarm Debate Engine
=============================================

V2.6.1 FIXES:
- Fix #5: Rate limit protection — uses semaphores from evaluators
- Returns Dict instead of SwarmResult object for consistency

Contains:
- GodModeSwarm: LangChain-based multi-agent debate
- run_swarm(): Main debate function
- run_cross_check(): Multi-model verification panel
- SwarmResult: Result dataclass
"""

import json
import re
import asyncio
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any, Tuple
from concurrent.futures import ThreadPoolExecutor

from ..config import (
    logger, calculate_cost_eur,
    ANTHROPIC_API_KEY, PERPLEXITY_API_KEY, XAI_API_KEY, GOOGLE_API_KEY,
    SWARM_MODEL, OPUS_MODEL, GROK_MODEL, GEMINI_MODEL,
    AGENT_CONFIGS, MAX_DEBATE_ROUNDS, MAX_SEARCHES_PER_ROUND,
    CODE_EXECUTION_TIMEOUT, CROSS_CHECK_MODE, CROSS_CHECK_PROMPT,
)
from ..evaluators import (
    escape_curly_braces, extract_json, truncate_to_tokens,
    call_anthropic_sync, call_grok_async, call_gemini_async, call_perplexity_async,
)

# Check LangChain availability
try:
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not available. Using basic debate mode.")


# ═══════════════════════════════════════════════════════════════════════════════
# DATA CLASSES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SwarmResult:
    """Result from a swarm debate."""
    score: int
    verdict: str
    confidence: str
    key_risk: str
    key_opportunity: str
    next_step: str
    reasoning: str = ""
    transcript: List[Dict] = None
    tool_results: List[Dict] = None
    cost_eur: float = 0.0
    
    def to_dict(self) -> Dict:
        return asdict(self)


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL IMPLEMENTATIONS
# ═══════════════════════════════════════════════════════════════════════════════

async def web_search_tool(query: str) -> str:
    """Web search tool for Researcher agent."""
    if not PERPLEXITY_API_KEY:
        return "Web search unavailable: PERPLEXITY_API_KEY not configured."
    
    try:
        result, _ = await call_perplexity_async(query)
        return result[:3000]  # Truncate to avoid context explosion
    except Exception as e:
        logger.error(f"Web search failed: {e}")
        return f"Search failed: {str(e)}"


def code_execution_tool(code: str) -> str:
    """
    Code execution tool for Financial agent.
    
    Only allows numpy for calculations.
    Runs in restricted sandbox with timeout.
    """
    import ast
    
    # Validate code safety
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"Syntax error: {e}"
    
    # Check for dangerous operations
    dangerous_nodes = (
        ast.Import, ast.ImportFrom,  # We'll whitelist numpy
    )
    
    allowed_imports = {"numpy", "math"}
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in allowed_imports:
                    return f"Import not allowed: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            if node.module not in allowed_imports:
                return f"Import not allowed: {node.module}"
    
    # Execute in sandbox
    import numpy as np
    import math
    
    sandbox_globals = {
        "__builtins__": {
            "range": range,
            "len": len,
            "sum": sum,
            "min": min,
            "max": max,
            "abs": abs,
            "round": round,
            "int": int,
            "float": float,
            "str": str,
            "list": list,
            "dict": dict,
            "print": print,
        },
        "np": np,
        "numpy": np,
        "math": math,
    }
    
    sandbox_locals = {}
    
    try:
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("Code execution timed out")
        
        # Set timeout (Unix only)
        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(CODE_EXECUTION_TIMEOUT)
        except AttributeError:
            pass  # Windows doesn't have SIGALRM
        
        exec(code, sandbox_globals, sandbox_locals)
        
        try:
            signal.alarm(0)  # Cancel alarm
        except AttributeError:
            pass
        
        # Return any printed output or variable values
        result_parts = []
        for key, value in sandbox_locals.items():
            if not key.startswith("_"):
                result_parts.append(f"{key} = {value}")
        
        return "\n".join(result_parts) if result_parts else "Code executed successfully (no output)."
        
    except TimeoutError:
        return "Error: Code execution timed out after {CODE_EXECUTION_TIMEOUT} seconds."
    except Exception as e:
        return f"Execution error: {str(e)}"


# ═══════════════════════════════════════════════════════════════════════════════
# GOD MODE SWARM CLASS
# ═══════════════════════════════════════════════════════════════════════════════

class GodModeSwarm:
    """
    Multi-agent debate swarm using LangChain (if available).
    
    Agents:
    - Researcher (Perplexity): Market research with web search
    - Customer (Claude): Role-play as ideal customer
    - Bear (Grok): Skeptical VC, finds all failure modes
    - Bull (Gemini): Optimistic VC, finds hidden opportunities
    - Financial (Claude): CFO with code execution for models
    - Execution (Claude): Serial entrepreneur, 60-day plan
    - Judge (Panel): Final verdict from all models
    """
    
    def __init__(self):
        self.transcript = []
        self.tool_results = []
        self.total_cost = 0.0
        self.search_count = 0
        
        if LANGCHAIN_AVAILABLE and ANTHROPIC_API_KEY:
            self.llm = ChatAnthropic(
                model=SWARM_MODEL,
                api_key=ANTHROPIC_API_KEY,
                max_tokens=2000
            )
        else:
            self.llm = None
    
    def run_debate(
        self,
        idea: Dict,
        founder_profile: Dict,
        research: str = ""
    ) -> SwarmResult:
        """Run the full debate across all agents and rounds."""
        
        # Build initial context
        context = self._build_context(idea, founder_profile, research)
        
        # Run debate rounds
        for round_num in range(1, MAX_DEBATE_ROUNDS + 1):
            logger.info(f"Starting round {round_num}")
            
            for agent_name, agent_config in AGENT_CONFIGS.items():
                response = self._run_agent(
                    agent_name, agent_config, context, round_num
                )
                
                self.transcript.append({
                    "agent": agent_name,
                    "role": agent_config["role"],
                    "emoji": agent_config["emoji"],
                    "round": round_num,
                    "message": response
                })
                
                # Update context with this response
                context += f"\n\n[{agent_config['emoji']} {agent_config['role']}]: {response}"
        
        # Extract judge's verdict
        judge_response = self.transcript[-1]["message"]
        verdict = self._parse_verdict(judge_response)
        
        return SwarmResult(
            score=verdict.get("score", 50),
            verdict=verdict.get("verdict", "CONDITIONAL"),
            confidence=verdict.get("confidence", "MEDIUM"),
            key_risk=verdict.get("key_risk", "Unknown"),
            key_opportunity=verdict.get("key_opportunity", "Unknown"),
            next_step=verdict.get("next_step", "Validate core assumptions"),
            reasoning=verdict.get("reasoning", ""),
            transcript=self.transcript,
            tool_results=self.tool_results,
            cost_eur=self.total_cost
        )
    
    def _build_context(self, idea: Dict, founder_profile: Dict, research: str) -> str:
        """Build initial context for debate."""
        return f"""# Business Idea Evaluation

## Idea
- **Name**: {idea.get('name', 'Unnamed')}
- **Description**: {idea.get('description', idea.get('one_liner', 'Not provided'))}
- **Target Customer**: {idea.get('target_customer', 'Not specified')}
- **Problem**: {idea.get('problem', 'Not specified')}
- **Solution**: {idea.get('solution', 'Not specified')}

## Founder Profile
- **Skills**: {founder_profile.get('skills', 'Not specified')}
- **Budget**: {founder_profile.get('capital', 'Not specified')}
- **Time**: {founder_profile.get('time_commitment', 'Not specified')}
- **Risk Tolerance**: {founder_profile.get('risk_tolerance', 'Moderate')}

## Research Summary
{truncate_to_tokens(research, 2000) if research else 'No research available.'}

---

# Debate Transcript
"""
    
    def _run_agent(
        self,
        agent_name: str,
        agent_config: Dict,
        context: str,
        round_num: int
    ) -> str:
        """Run a single agent."""
        
        system_prompt = agent_config["system_prompt"]
        tools = agent_config.get("tools", [])
        model = agent_config.get("model", "claude")
        
        # Build agent prompt
        agent_prompt = f"""{system_prompt}

CURRENT CONTEXT:
{context}

ROUND: {round_num} of {MAX_DEBATE_ROUNDS}

Provide your analysis. Be specific and reference prior arguments."""
        
        # Run tool calls if needed
        tool_output = ""
        if "web_search" in tools and self.search_count < MAX_SEARCHES_PER_ROUND * round_num:
            # Let agent decide what to search
            search_prompt = f"Based on this idea, what should we search for?\n\nIdea: {context[:1000]}"
            search_query = self._quick_llm_call(search_prompt)
            
            if search_query:
                result = asyncio.run(web_search_tool(search_query[:200]))
                self.search_count += 1
                self.tool_results.append({
                    "tool": "web_search",
                    "query": search_query,
                    "result": result
                })
                tool_output = f"\n\n[Search Result for '{search_query}']: {result[:1500]}"
        
        if "code_execution" in tools:
            # Let agent write calculation code
            code_prompt = f"Write Python code (using numpy) to calculate unit economics for this idea. Only output the code.\n\nContext: {context[:1500]}"
            code = self._quick_llm_call(code_prompt)
            
            if code and "import" in code.lower() or "=" in code:
                result = code_execution_tool(code)
                self.tool_results.append({
                    "tool": "code_execution",
                    "code": code,
                    "result": result
                })
                tool_output = f"\n\n[Calculation Result]:\n```\n{result}\n```"
        
        # Add tool output to prompt
        full_prompt = agent_prompt + tool_output
        
        # Call appropriate model
        try:
            if model == "perplexity" and PERPLEXITY_API_KEY:
                response, cost = asyncio.run(call_perplexity_async(full_prompt))
            elif model == "grok" and XAI_API_KEY:
                response, cost = asyncio.run(call_grok_async(full_prompt))
            elif model == "gemini" and GOOGLE_API_KEY:
                response, cost = asyncio.run(call_gemini_async(full_prompt))
            elif model == "panel":
                # Judge uses all models and synthesizes
                response, cost = self._run_panel_judgment(full_prompt)
            else:
                # Default to Claude
                response, cost = call_anthropic_sync(full_prompt)
            
            self.total_cost += cost
            return response
            
        except Exception as e:
            logger.error(f"Agent {agent_name} failed: {e}")
            return f"[Agent error: {str(e)}]"
    
    def _run_panel_judgment(self, prompt: str) -> Tuple[str, float]:
        """Run panel of all models for final judgment."""
        results = {}
        total_cost = 0.0
        
        # Try each model
        try:
            claude_response, cost = call_anthropic_sync(prompt, model=OPUS_MODEL)
            results["claude"] = claude_response
            total_cost += cost
        except:
            results["claude"] = None
        
        if XAI_API_KEY:
            try:
                grok_response, cost = asyncio.run(call_grok_async(prompt))
                results["grok"] = grok_response
                total_cost += cost
            except:
                results["grok"] = None
        
        if GOOGLE_API_KEY:
            try:
                gemini_response, cost = asyncio.run(call_gemini_async(prompt))
                results["gemini"] = gemini_response
                total_cost += cost
            except:
                results["gemini"] = None
        
        # Synthesize results
        synthesis_prompt = f"""Three AI models evaluated this idea. Synthesize their verdicts into a final judgment.

CLAUDE OPUS:
{results.get('claude', 'Not available')}

GROK:
{results.get('grok', 'Not available')}

GEMINI:
{results.get('gemini', 'Not available')}

Provide the final verdict as JSON:
```json
{{
    "score": 75,
    "verdict": "CONDITIONAL",
    "confidence": "MEDIUM",
    "key_risk": "...",
    "key_opportunity": "...",
    "next_step": "...",
    "reasoning": "..."
}}
```"""
        
        synthesis, cost = call_anthropic_sync(synthesis_prompt)
        total_cost += cost
        
        return synthesis, total_cost
    
    def _quick_llm_call(self, prompt: str) -> str:
        """Quick LLM call for tool decisions."""
        try:
            response, cost = call_anthropic_sync(prompt, max_tokens=500)
            self.total_cost += cost
            return response
        except:
            return ""
    
    def _parse_verdict(self, judge_response: str) -> Dict:
        """Parse judge's verdict from response."""
        try:
            json_str = extract_json(judge_response)
            return json.loads(json_str)
        except:
            # Fallback parsing
            score = 50
            verdict = "CONDITIONAL"
            
            if "STRONG PASS" in judge_response.upper():
                score = 90
                verdict = "STRONG PASS"
            elif "PASS" in judge_response.upper():
                score = 75
                verdict = "PASS"
            elif "STRONG FAIL" in judge_response.upper():
                score = 30
                verdict = "STRONG FAIL"
            elif "FAIL" in judge_response.upper():
                score = 45
                verdict = "FAIL"
            
            return {
                "score": score,
                "verdict": verdict,
                "confidence": "LOW",
                "key_risk": "Unable to parse full verdict",
                "key_opportunity": "See transcript for details",
                "next_step": "Review debate manually"
            }


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def run_swarm(
    idea: Dict,
    research: str = "",
    founder_profile: Dict = None
) -> Dict:
    """
    Main entry point for running a swarm debate.
    
    V2.6.1: Returns Dict (not SwarmResult) for consistency with app.py expectations.
    
    Args:
        idea: Business idea dict
        research: Research summary string
        founder_profile: Founder profile dict
    
    Returns:
        Dict with score, verdict, key_risk, key_opportunity, next_step, cost_eur, swarm_result
    """
    founder_profile = founder_profile or {}
    
    swarm = GodModeSwarm()
    result = swarm.run_debate(idea, founder_profile, research)
    
    return {
        "score": result.score,
        "verdict": result.verdict,
        "confidence": result.confidence,
        "key_risk": result.key_risk,
        "key_opportunity": result.key_opportunity,
        "next_step": result.next_step,
        "reasoning": result.reasoning,
        "cost_eur": result.cost_eur,
        "swarm_result": result  # Include full SwarmResult for cross_check
    }


def run_cross_check(
    idea: Dict,
    swarm_result: SwarmResult,
    mode: str = None
) -> Dict:
    """
    Run multi-model cross-check on swarm result.
    
    Args:
        idea: Business idea dict
        swarm_result: SwarmResult from debate
        mode: "panel" (all 3), "opus", "grok", or "gemini"
    
    Returns:
        Dict with panel scores, consensus, and recommendations
    """
    mode = mode or CROSS_CHECK_MODE
    
    # V2.6.1 FIX #1: Escape user input
    safe_name = escape_curly_braces(idea.get("name", ""))
    safe_desc = escape_curly_braces(idea.get("description", ""))
    safe_target = escape_curly_braces(idea.get("target_customer", ""))
    
    cross_check_prompt = CROSS_CHECK_PROMPT.format(
        idea_name=safe_name,
        idea_description=safe_desc,
        target_customer=safe_target,
        swarm_score=swarm_result.score,
        swarm_verdict=swarm_result.verdict,
        swarm_confidence=swarm_result.confidence,
        key_risk=escape_curly_braces(swarm_result.key_risk),
        key_opportunity=escape_curly_braces(swarm_result.key_opportunity),
        next_step=escape_curly_braces(swarm_result.next_step)
    )
    
    results = {}
    total_cost = 0.0
    
    # Run requested models
    if mode in ["panel", "opus"]:
        try:
            response, cost = call_anthropic_sync(cross_check_prompt, model=OPUS_MODEL)
            json_str = extract_json(response)
            results["opus"] = json.loads(json_str)
            total_cost += cost
        except Exception as e:
            logger.error(f"Opus cross-check failed: {e}")
            results["opus"] = {"score": swarm_result.score, "error": str(e)}
    
    if mode in ["panel", "grok"] and XAI_API_KEY:
        try:
            response, cost = asyncio.run(call_grok_async(cross_check_prompt))
            json_str = extract_json(response)
            results["grok"] = json.loads(json_str)
            total_cost += cost
        except Exception as e:
            logger.error(f"Grok cross-check failed: {e}")
            results["grok"] = {"score": swarm_result.score, "error": str(e)}
    
    if mode in ["panel", "gemini"] and GOOGLE_API_KEY:
        try:
            response, cost = asyncio.run(call_gemini_async(cross_check_prompt))
            json_str = extract_json(response)
            results["gemini"] = json.loads(json_str)
            total_cost += cost
        except Exception as e:
            logger.error(f"Gemini cross-check failed: {e}")
            results["gemini"] = {"score": swarm_result.score, "error": str(e)}
    
    # Calculate consensus
    weights = {"opus": 0.35, "swarm": 0.35, "grok": 0.15, "gemini": 0.15}
    
    scores = {
        "opus": results.get("opus", {}).get("score", swarm_result.score),
        "swarm": swarm_result.score,
        "grok": results.get("grok", {}).get("score", swarm_result.score),
        "gemini": results.get("gemini", {}).get("score", swarm_result.score)
    }
    
    # Only include weights for available results
    available_weights = {}
    for model, weight in weights.items():
        if model == "swarm" or model in results:
            available_weights[model] = weight
    
    # Normalize weights
    total_weight = sum(available_weights.values())
    normalized_weights = {k: v / total_weight for k, v in available_weights.items()}
    
    consensus_score = sum(scores[k] * normalized_weights.get(k, 0) for k in scores)
    
    # Determine agreement level
    score_spread = max(scores.values()) - min(scores.values())
    if score_spread <= 10:
        agreement_level = "HIGH_CONSENSUS"
    elif score_spread <= 20:
        agreement_level = "MODERATE_CONSENSUS"
    else:
        agreement_level = "LOW_CONSENSUS"
    
    # Determine recommendation
    recommendations = []
    for model, result in results.items():
        rec = result.get("recommendation", "").upper()
        if "PURSUE" in rec:
            recommendations.append("PURSUE")
        elif "PASS" in rec or "ABANDON" in rec:
            recommendations.append("PASS")
        else:
            recommendations.append("CONDITIONAL")
    
    if recommendations.count("PURSUE") >= len(recommendations) / 2:
        panel_recommendation = "PURSUE"
    elif recommendations.count("PASS") >= len(recommendations) / 2:
        panel_recommendation = "PASS"
    else:
        panel_recommendation = "NEEDS_MORE_VALIDATION"
    
    return {
        "panel_scores": scores,
        "consensus_score": consensus_score,
        "score_avg": consensus_score,  # Alias for compatibility
        "score_spread": score_spread,
        "agreement_level": agreement_level,
        "panel_recommendation": panel_recommendation,
        "model_results": results,
        "total_cost_eur": total_cost
    }
