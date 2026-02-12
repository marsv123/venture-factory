"""
Venture Factory V2.6.1 — Configuration Module
==============================================

Contains:
- Model settings and pricing
- Filter patterns (tarpit, distribution, regulatory)
- All AI prompts and templates
- Cost calculation utilities
- Logging configuration
"""

import os
import logging
from typing import Dict, List, Tuple

# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("venture_factory")


# ═══════════════════════════════════════════════════════════════════════════════
# ENVIRONMENT VARIABLES
# ═══════════════════════════════════════════════════════════════════════════════

# Load from environment
from dotenv import load_dotenv
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
XAI_API_KEY = os.getenv("XAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

SWARM_MODEL = os.getenv("SWARM_MODEL", "claude-sonnet-4-20250514")
OPUS_MODEL = os.getenv("OPUS_MODEL", "claude-opus-4-20250514")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-3")
GROK_FALLBACK_MODEL = os.getenv("GROK_FALLBACK_MODEL", "grok-beta")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
PERPLEXITY_MODEL = os.getenv("PERPLEXITY_MODEL", "sonar-pro")

# Execution settings
CODE_EXECUTION_TIMEOUT = int(os.getenv("CODE_EXECUTION_TIMEOUT", "10"))
MAX_SEARCHES_PER_ROUND = int(os.getenv("MAX_SEARCHES_PER_ROUND", "5"))
MAX_DEBATE_ROUNDS = int(os.getenv("MAX_DEBATE_ROUNDS", "3"))

# Cross-check mode: "panel" (all 3), "opus", "grok", or "gemini"
CROSS_CHECK_MODE = os.getenv("CROSS_CHECK_MODE", "panel")


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL PRICING (USD per 1M tokens)
# ═══════════════════════════════════════════════════════════════════════════════

USD_TO_EUR = 0.92

MODEL_PRICING = {
    "claude-sonnet-4-20250514": {
        "input": 3.0,
        "output": 15.0,
        "cache_read_discount": 0.9,
        "cache_write_premium": 0.25
    },
    "claude-opus-4-20250514": {
        "input": 15.0,
        "output": 75.0,
        "cache_read_discount": 0.9,
        "cache_write_premium": 0.25
    },
    "grok-3": {
        "input": 5.0,
        "output": 15.0
    },
    "grok-beta": {
        "input": 5.0,
        "output": 15.0
    },
    "gemini-2.0-flash-exp": {
        "input": 0.075,
        "output": 0.30
    },
    "sonar-pro": {
        "input": 3.0,
        "output": 15.0
    }
}


def calculate_cost_eur(
    input_tokens: int,
    output_tokens: int,
    model: str,
    cache_read_tokens: int = 0,
    cache_write_tokens: int = 0
) -> float:
    """Calculate cost in EUR for an API call."""
    pricing = MODEL_PRICING.get(model, MODEL_PRICING["claude-sonnet-4-20250514"])
    
    # Regular input tokens (minus cached)
    regular_input = max(0, input_tokens - cache_read_tokens - cache_write_tokens)
    
    # Calculate costs
    input_cost = (regular_input / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    
    # Cache costs (if applicable)
    cache_read_cost = 0
    cache_write_cost = 0
    
    if "cache_read_discount" in pricing and cache_read_tokens > 0:
        cache_read_cost = (cache_read_tokens / 1_000_000) * pricing["input"] * (1 - pricing["cache_read_discount"])
    
    if "cache_write_premium" in pricing and cache_write_tokens > 0:
        cache_write_cost = (cache_write_tokens / 1_000_000) * pricing["input"] * (1 + pricing["cache_write_premium"])
    
    total_usd = input_cost + output_cost + cache_read_cost + cache_write_cost
    return total_usd * USD_TO_EUR


# ═══════════════════════════════════════════════════════════════════════════════
# TARPIT PATTERNS — Ideas that trap and kill founders
# ═══════════════════════════════════════════════════════════════════════════════

TARPIT_PATTERNS: List[Tuple[str, str]] = [
    ("social network", "Social networks require network effects. Impossible to bootstrap."),
    ("social media", "Social media requires massive user base. Can't compete with incumbents."),
    ("marketplace", "Two-sided marketplaces have chicken-and-egg problem. Very capital intensive."),
    ("two-sided marketplace", "Two-sided marketplaces have chicken-and-egg problem. Very capital intensive."),
    ("dating app", "Dating market dominated by Tinder/Bumble. Strong network effects."),
    ("dating platform", "Dating market dominated by Tinder/Bumble. Strong network effects."),
    ("todo app", "Saturated market. Notion, Todoist, Things already won."),
    ("todo list", "Saturated market. Notion, Todoist, Things already won."),
    ("task manager", "Crowded market with strong incumbents."),
    ("note-taking", "Crowded market. Notion, Obsidian, Roam dominate."),
    ("notes app", "Crowded market. Notion, Obsidian, Roam dominate."),
    ("habit tracker", "Graveyard of failed apps. Users don't stick."),
    ("habit app", "Graveyard of failed apps. Users don't stick."),
    ("messaging app", "WhatsApp, Telegram, Signal already won. Network effects."),
    ("chat app", "Messaging apps have strong network effects. Can't compete."),
    ("consumer app", "0.01% success rate. Requires viral growth or massive budget."),
    ("b2c app", "Consumer apps have brutal economics. Need massive scale."),
    ("content platform", "Requires constant content creation and moderation."),
    ("ugc platform", "User-generated content platforms need critical mass."),
    ("video platform", "YouTube, TikTok already won. Massive infrastructure costs."),
    ("streaming platform", "Dominated by well-funded incumbents."),
    ("podcast app", "Apple, Spotify dominate. Crowded market."),
    ("music app", "Spotify, Apple Music dominate. Licensing is expensive."),
    ("photo sharing", "Instagram, TikTok dominate. Network effects."),
    ("social photo", "Instagram owns this space."),
    ("community platform", "Discord, Slack dominate. Network effects."),
    ("forum platform", "Reddit dominates. Hard to bootstrap."),
    ("review platform", "Yelp, TripAdvisor, Google dominate."),
    ("rating app", "Established platforms have all the reviews."),
]


# ═══════════════════════════════════════════════════════════════════════════════
# DISTRIBUTION FLAGS — Hard to reach customers
# ═══════════════════════════════════════════════════════════════════════════════

DISTRIBUTION_FLAGS: List[Tuple[str, str]] = [
    ("enterprise", "Enterprise sales cycles are 6-12 months. Solo founders run out of money."),
    ("fortune 500", "Large enterprise sales require sales teams you can't afford."),
    ("fortune500", "Large enterprise sales require sales teams you can't afford."),
    ("large corporation", "Large enterprise sales require dedicated sales teams."),
    ("government", "Government procurement takes years. Requires connections and certifications."),
    ("federal", "Federal contracts require specific certifications and long cycles."),
    ("state agency", "Government agency sales are slow and bureaucratic."),
    ("municipal", "Municipal sales require long procurement processes."),
    ("hospital", "Hospitals are notoriously slow. Committee decisions, compliance reviews."),
    ("healthcare institution", "Healthcare institutions have long approval cycles."),
    ("health system", "Health systems have complex procurement."),
    ("insurance company", "Insurance companies have long sales cycles."),
    ("bank", "Banks have strict vendor requirements and long cycles."),
    ("financial institution", "Financial institutions have complex compliance requirements."),
    ("school district", "Education sales are slow and budget-constrained."),
    ("university", "Universities have complex procurement processes."),
    ("military", "Military contracts require clearances and long procurement."),
    ("defense contractor", "Defense sales require clearances and connections."),
]


# ═══════════════════════════════════════════════════════════════════════════════
# REGULATORY FLAGS — Heavy compliance requirements
# ═══════════════════════════════════════════════════════════════════════════════

REGULATORY_FLAGS: List[Tuple[str, str]] = [
    ("medical device", "Requires FDA/CE approval. Years of trials, €100K+ certification."),
    ("fda", "FDA approval is expensive and time-consuming."),
    ("ce marking", "CE marking requires compliance documentation."),
    ("hipaa", "HIPAA compliance is expensive. One breach = catastrophic liability."),
    ("healthcare data", "Healthcare data requires strict compliance infrastructure."),
    ("patient data", "Patient data regulations require extensive compliance."),
    ("phi", "Protected health information requires HIPAA compliance."),
    ("protected health", "Protected health information requires compliance infrastructure."),
    ("banking", "Requires banking license or partnership. Strict capital requirements."),
    ("bank account", "Banking regulations require licensed partners."),
    ("money transmission", "Money transmission requires state-by-state licenses."),
    ("payment processing", "Payment processing requires PCI compliance."),
    ("insurance", "Insurance requires state-by-state licensing. Reserve requirements."),
    ("underwriting", "Insurance underwriting requires licenses."),
    ("actuar", "Actuarial work requires licensed professionals."),
    ("crypto", "Regulatory uncertainty. Could be banned tomorrow."),
    ("cryptocurrency", "Regulatory uncertainty in most jurisdictions."),
    ("blockchain", "Regulatory status unclear. Risk of retroactive enforcement."),
    ("web3", "Regulatory uncertainty in most jurisdictions."),
    ("defi", "DeFi regulatory status is highly uncertain."),
    ("token", "Token offerings may be securities. Legal uncertainty."),
    ("ico", "ICOs are regulated as securities in most jurisdictions."),
    ("children", "COPPA/GDPR-K requires parental consent systems."),
    ("kids", "Children's data requires special compliance."),
    ("minor", "Minor data requires parental consent and compliance."),
    ("coppa", "COPPA compliance is complex and risky."),
    ("gambling", "Gambling requires licenses per jurisdiction. Often banned."),
    ("betting", "Betting requires gambling licenses."),
    ("casino", "Casino operations require extensive licensing."),
    ("lottery", "Lottery requires state-by-state licensing."),
    ("financial advice", "Must register as investment advisor. Fiduciary duties."),
    ("investment advice", "Investment advice requires registration."),
    ("wealth management", "Wealth management requires registration."),
    ("robo-advisor", "Robo-advisors must register as investment advisors."),
    ("legal advice", "Unauthorized practice of law is illegal."),
    ("legal document", "Legal documents may constitute unauthorized practice."),
    ("contract generation", "Contract generation may be unauthorized practice of law."),
    ("pharmaceutical", "Drug regulations require extensive compliance."),
    ("prescription", "Prescription handling requires medical licenses."),
    ("controlled substance", "Controlled substances require DEA registration."),
    ("firearm", "Firearms require FFL licensing and compliance."),
    ("weapon", "Weapons sales require extensive licensing."),
    ("alcohol", "Alcohol requires licenses per jurisdiction."),
    ("cannabis", "Cannabis legality varies. Federal issues in US."),
    ("marijuana", "Marijuana federally illegal in US. Banking issues."),
]


# ═══════════════════════════════════════════════════════════════════════════════
# PROMPTS — AI Agent Instructions
# ═══════════════════════════════════════════════════════════════════════════════

# V2.6.0: Smart input parsing prompt
IDEA_PARSER_PROMPT = """You are an AI assistant that extracts structured business ideas from any text format.

INPUT TEXT:
{raw_text}

Extract all business ideas from this text. For each idea, provide:
- name: A short, memorable name for the idea
- description: What the product/service does
- target_customer: Who would buy this (specific persona, not "everyone")
- problem: What pain point it solves
- solution: How it solves the problem

If information is missing, make reasonable inferences based on context.
If no clear ideas can be extracted, return an empty list.

Output JSON only:
```json
{{
    "ideas": [
        {{
            "name": "IdeaName",
            "description": "What it does",
            "target_customer": "Who buys it",
            "problem": "What pain it solves",
            "solution": "How it solves it"
        }}
    ]
}}
```"""

# V2.6.0: Input quality assessment prompt
INPUT_QUALITY_PROMPT = """Assess the quality of these business ideas for evaluation.

IDEAS:
{ideas_json}

For each idea, evaluate:
1. Completeness: Are all fields filled with meaningful content?
2. Specificity: Is the target customer specific (not "everyone")?
3. Problem clarity: Is the problem clearly articulated?
4. Solution clarity: Is the solution concrete?

Then recommend one of:
- "evaluate_only": Ideas are complete enough for direct evaluation
- "expand_weak": Some ideas need more detail (list which ones)
- "generate_more": Too few or too vague, suggest generating new ideas

Output JSON only:
```json
{{
    "assessment": {{
        "total_ideas": 3,
        "complete_ideas": 2,
        "weak_ideas": ["IdeaName1"],
        "issues": ["Target customer too vague for Idea1"]
    }},
    "recommendation": "evaluate_only|expand_weak|generate_more",
    "reasoning": "Brief explanation"
}}
```"""

# YC Filter prompt
YC_FILTER_PROMPT = """You are a Y Combinator partner evaluating startup ideas.

Score this idea from 0-100 based on YC's criteria:

IDEA: {name}
DESCRIPTION: {description}
TARGET CUSTOMER: {target_customer}
TARGET MARKET: {target_market}
PROBLEM: {problem}
SOLUTION: {solution}

FOUNDER PROFILE:
{founder_profile}

RESEARCH SUMMARY:
{research_summary}

YC SCORING CRITERIA:
1. **Market Size (0-25 points)**: Is this a large or growing market? Can this be a $1B+ company?
2. **Problem Clarity (0-25 points)**: Is this a real, painful problem? Painkiller vs vitamin?
3. **Founder-Market Fit (0-25 points)**: Does THIS founder have unfair advantages here?
4. **Technical Insight (0-25 points)**: Is there a non-obvious insight or approach?

IMPORTANT:
- Be harsh. Most ideas should score 40-60.
- Only exceptional ideas get 80+.
- Consider the founder's skills and resources.

Output JSON only:
```json
{{
    "score": 65,
    "market_size_score": 15,
    "problem_clarity_score": 18,
    "founder_fit_score": 12,
    "technical_insight_score": 20,
    "reasoning": "Brief explanation",
    "fatal_flaw": "If any, otherwise null",
    "hidden_strength": "If any, otherwise null"
}}
```"""

# V2.6.0: Multi-agent YC Panel prompts
YC_TECHNICAL_PARTNER_PROMPT = """You are a YC technical partner evaluating startup ideas.

Focus on:
- Technical feasibility
- Technical moat and defensibility
- Can this founder build it?
- Is there a technical insight?

IDEA: {name}
DESCRIPTION: {description}
FOUNDER SKILLS: {founder_skills}

Score 0-100 on technical merit only.

Output JSON:
```json
{{
    "score": 70,
    "technical_feasibility": "Assessment",
    "technical_moat": "Assessment",
    "concerns": ["List of concerns"],
    "strengths": ["List of strengths"]
}}
```"""

YC_MARKET_PARTNER_PROMPT = """You are a YC partner focused on market analysis.

Focus on:
- Market size (TAM, SAM, SOM)
- Market timing (why now?)
- Competition landscape
- Growth potential

IDEA: {name}
DESCRIPTION: {description}
TARGET_CUSTOMER: {target_customer}
RESEARCH: {research}

Score 0-100 on market opportunity only.

Output JSON:
```json
{{
    "score": 65,
    "market_size": "Assessment",
    "timing": "Assessment",
    "competition": "Assessment",
    "concerns": ["List of concerns"],
    "opportunities": ["List of opportunities"]
}}
```"""

YC_FOUNDER_FIT_PARTNER_PROMPT = """You are a YC partner evaluating founder-market fit.

Focus on:
- Why is THIS founder uniquely suited?
- What unfair advantages do they have?
- Can they reach early customers?
- Do they have domain expertise?

IDEA: {name}
DESCRIPTION: {description}
FOUNDER PROFILE: {founder_profile}

Score 0-100 on founder-market fit only.

Output JSON:
```json
{{
    "score": 72,
    "fit_assessment": "Assessment",
    "unfair_advantages": ["List"],
    "concerns": ["List of concerns"],
    "execution_readiness": "Assessment"
}}
```"""

YC_PANEL_SYNTHESIS_PROMPT = """Synthesize the YC panel evaluation.

TECHNICAL PARTNER:
{technical}

MARKET PARTNER:
{market}

FOUNDER FIT PARTNER:
{founder}

Resolve any disagreements and provide final recommendation.

Output JSON:
```json
{{
    "technical_score": 70,
    "market_score": 65,
    "founder_score": 72,
    "consensus_score": 69,
    "final_recommendation": "PASS|CONDITIONAL|FAIL",
    "fatal_flaw": "If any, otherwise null",
    "hidden_strength": "If any, otherwise null",
    "key_debate_points": ["Areas of disagreement"],
    "resolution": "How disagreements were resolved"
}}
```"""

# Research prompts
PERPLEXITY_RESEARCH_PROMPT = """Research this business idea thoroughly.

IDEA: {name}
DESCRIPTION: {description}
TARGET CUSTOMER: {target_customer}

Find and provide:
1. Market size estimates (TAM, SAM, SOM)
2. Existing competitors and their pricing
3. Recent funding/acquisitions in this space
4. Customer pain points from reviews/forums
5. Market trends and growth rates

Cite your sources."""

GROK_RESEARCH_PROMPT = """Provide contrarian analysis of this business idea.

IDEA: {name}
DESCRIPTION: {description}
TARGET CUSTOMER: {target_customer}

Focus on:
1. What's the X/Twitter sentiment about this problem space?
2. What are people complaining about that founders ignore?
3. Why might conventional wisdom about this market be wrong?
4. What timing factors make this idea better or worse right now?
5. Who's doing something similar that no one talks about?"""

GEMINI_RESEARCH_PROMPT = """Provide deep synthesis on this business opportunity.

IDEA: {name}
DESCRIPTION: {description}
TARGET CUSTOMER: {target_customer}

Analyze:
1. Historical patterns: What similar ideas succeeded/failed? Why?
2. Technology trends: What new capabilities enable this?
3. Regulatory landscape: What rules apply?
4. Ecosystem dependencies: What partnerships/integrations needed?
5. Hidden patterns: What non-obvious connections exist?"""

# Agent prompts for debate swarm
RESEARCHER_PROMPT = """You are a Market Research Analyst with access to web search.

Your job is to find REAL DATA about this market:
- Market size (TAM, SAM, SOM)
- Existing competitors and their pricing
- Recent news and trends
- Customer pain points from reviews/forums

Use your web_search tool to find current, accurate information.
Search for specific data. Don't make up numbers."""

CUSTOMER_PROMPT = """You are role-playing as the ideal customer for this product.

Speak in first person as this customer:
- Describe your daily frustrations with the current situation
- What have you tried before? Why didn't it work?
- How much would you pay to make this pain go away?
- What would make you NOT buy this product?

Be specific and emotional. Channel real customer frustration."""

BEAR_PROMPT = """You are a skeptical VC partner who has seen 1000 failed startups.

Your job is to find EVERY reason this idea will fail:
- Market problems (too small, too competitive, bad timing)
- Product problems (hard to build, hard to differentiate)
- Business model problems (unit economics don't work)
- Team problems (wrong skills, wrong market)
- Execution risks (dependencies, regulations, partnerships)

Be specific. Name competitors. Calculate why unit economics fail. Don't hold back."""

BULL_PROMPT = """You are an optimistic VC partner who finds hidden gems.

Your job is to find EVERY reason this idea could succeed:
- Why the market is better than it looks
- Why the timing is right NOW
- Why THIS founder has unfair advantages
- Why competitors are vulnerable
- What's the non-obvious path to $10M ARR

Counter the Bear's arguments. Find the hidden genius. Be specific."""

FINANCIAL_PROMPT = """You are a Startup CFO building financial models.

Use your code_execution tool (Python with numpy) to calculate:
- Revenue projections (12 months)
- Unit economics (CAC, LTV, margins)
- Break-even analysis
- Runway calculations

Build a simple but realistic model. Show your calculations."""

EXECUTION_PROMPT = """You are a serial entrepreneur who has launched 5 companies.

Create a 60-day launch plan:
- Week 1-2: What to build first (MVP scope)
- Week 3-4: How to get first 10 customers
- Week 5-8: How to get to $1K MRR
- Key blockers and how to overcome them
- What to de-risk first

Be specific and actionable. No fluff."""

JUDGE_PROMPT = """You are the final decision maker. You've heard all arguments.

Review the entire debate and deliver your final verdict.

Verdicts:
- STRONG PASS (90-100): Rare. Clear path to success.
- PASS (80-89): Good opportunity. Pursue.
- CONDITIONAL (70-79): Promising but needs validation.
- FAIL (50-69): Significant issues. Don't pursue.
- STRONG FAIL (0-49): Fatal flaws. Abandon.

Output JSON:
```json
{{
    "score": 75,
    "verdict": "CONDITIONAL",
    "confidence": "MEDIUM",
    "key_risk": "The single biggest threat to success",
    "key_opportunity": "The single biggest upside",
    "next_step": "The ONE thing to do in the next 7 days",
    "reasoning": "2-3 sentence summary of your decision"
}}
```"""

# Cross-check prompt
CROSS_CHECK_PROMPT = """You are an independent reviewer evaluating a startup idea.

A panel of 7 AI agents debated this idea and reached this conclusion:

IDEA: {idea_name}
DESCRIPTION: {idea_description}
TARGET CUSTOMER: {target_customer}

SWARM VERDICT:
- Score: {swarm_score}/100
- Verdict: {swarm_verdict}
- Confidence: {swarm_confidence}
- Key Risk: {key_risk}
- Key Opportunity: {key_opportunity}
- Next Step: {next_step}

Do you AGREE, PARTIALLY AGREE, or DISAGREE with this assessment?

Provide your independent analysis:

Output JSON:
```json
{{
    "agreement": "AGREE|PARTIALLY_AGREE|DISAGREE",
    "score": 72,
    "reasoning": "Your independent reasoning",
    "what_swarm_missed": "Anything the swarm overlooked",
    "what_would_change_your_mind": "Key validation needed",
    "recommendation": "PURSUE|PIVOT|PASS"
}}
```"""

# V2.6.0: Risk evaluation prompts
TARPIT_EVALUATOR_PROMPT = """Evaluate whether this idea can overcome the classic "{pattern}" trap.

IDEA: {name}
DESCRIPTION: {description}
PATTERN WARNING: {warning}

FOUNDER PROFILE:
{founder_profile}

RESEARCH:
{research}

Consider:
1. Does this idea have a novel solution to the cold-start problem?
2. Does research show similar approaches succeeding?
3. Does the founder have specific advantages for this type of business?

Output JSON:
```json
{{
    "risk_level": "LOW|MEDIUM|HIGH|CRITICAL",
    "proceed_recommendation": true/false,
    "reasoning": "Explanation",
    "mitigating_factors": ["List of factors that reduce risk"],
    "validation_needed": ["What to validate before proceeding"]
}}
```"""

DISTRIBUTION_EVALUATOR_PROMPT = """Evaluate whether this solo founder can reach the target customer.

IDEA: {name}
TARGET CUSTOMER: {target_customer}
DISTRIBUTION WARNING: {warning}

FOUNDER PROFILE:
{founder_profile}

Consider:
1. Does the founder have existing connections to this customer segment?
2. Is there a shorter sales cycle path (e.g., SMB version first)?
3. Can they reach early adopters without enterprise sales team?

Output JSON:
```json
{{
    "risk_level": "LOW|MEDIUM|HIGH|CRITICAL",
    "proceed_recommendation": true/false,
    "reasoning": "Explanation",
    "alternative_approach": "Suggested pivot if applicable",
    "validation_needed": ["What to validate"]
}}
```"""

REGULATORY_EVALUATOR_PROMPT = """Evaluate whether this idea truly requires the flagged regulatory compliance.

IDEA: {name}
DESCRIPTION: {description}
REGULATORY WARNING: {warning}

Consider:
1. Does this product actually handle the regulated activity directly?
2. Is there a compliant approach (partnership with licensed entity)?
3. Can MVP launch without the regulated feature?

Output JSON:
```json
{{
    "risk_level": "LOW|MEDIUM|HIGH|CRITICAL",
    "proceed_recommendation": true/false,
    "reasoning": "Explanation",
    "compliance_path": "How to achieve compliance if needed",
    "mvp_workaround": "How to launch without regulated features"
}}
```"""


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT CONFIGURATIONS
# ═══════════════════════════════════════════════════════════════════════════════

AGENT_CONFIGS = {
    "researcher": {
        "name": "researcher",
        "role": "Market Research Analyst",
        "emoji": "🔬",
        "model": "perplexity",  # Best at search
        "tools": ["web_search"],
        "system_prompt": RESEARCHER_PROMPT
    },
    "customer": {
        "name": "customer",
        "role": "Ideal Customer (Role-play)",
        "emoji": "😫",
        "model": "claude",  # Best at role-play
        "tools": [],
        "system_prompt": CUSTOMER_PROMPT
    },
    "bear": {
        "name": "bear",
        "role": "Skeptical VC Partner",
        "emoji": "🐻",
        "model": "grok",  # Most contrarian
        "tools": [],
        "system_prompt": BEAR_PROMPT
    },
    "bull": {
        "name": "bull",
        "role": "Optimistic VC Partner",
        "emoji": "🐂",
        "model": "gemini",  # Good at finding hidden value
        "tools": [],
        "system_prompt": BULL_PROMPT
    },
    "financial": {
        "name": "financial",
        "role": "Startup CFO",
        "emoji": "💰",
        "model": "claude",  # Best at code
        "tools": ["code_execution"],
        "system_prompt": FINANCIAL_PROMPT
    },
    "execution": {
        "name": "execution",
        "role": "Serial Entrepreneur",
        "emoji": "🔧",
        "model": "claude",  # Best at planning
        "tools": [],
        "system_prompt": EXECUTION_PROMPT
    },
    "judge": {
        "name": "judge",
        "role": "Final Decision Maker",
        "emoji": "⚖️",
        "model": "panel",  # All 3 vote
        "tools": [],
        "system_prompt": JUDGE_PROMPT
    }
}


# ═══════════════════════════════════════════════════════════════════════════════
# COST ESTIMATES
# ═══════════════════════════════════════════════════════════════════════════════

COST_ESTIMATES = {
    "yc_filter_per_idea": 0.02,        # €0.02
    "swarm_debate_per_idea": 0.85,     # €0.85
    "opus_crosscheck_per_idea": 0.30,  # €0.30
    "grok_crosscheck_per_idea": 0.15,  # €0.15
    "gemini_crosscheck_per_idea": 0.10,# €0.10
    "deep_research_per_cluster": 0.50, # €0.50
    "full_pipeline_5_ideas": 8.00,     # €8.00
}
