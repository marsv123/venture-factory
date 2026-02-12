# Venture Factory V2.6.0 — Changes Summary

## Overview

V2.6.0 is a **major architectural upgrade** that makes the system smarter and more autonomous.

---

## Change 1: No Manual Mode Selection

### Before (V2.5.9)
```
User clicks: [Generate Mode] or [Evaluate Mode]
```

### After (V2.6.0)
```
User pastes ideas → AI assesses quality → AI decides path:
  - "evaluate_only" (ideas are complete)
  - "expand_weak" (some ideas need detail)
  - "generate_more" (too few/vague ideas)
```

**Code Location:** `src/evaluators.py` → `assess_input_quality()`

---

## Change 2: Smart Input Parsing

### Before (V2.5.9)
```python
# User fills form:
name = st.text_input("Name")
description = st.text_area("Description")
problem = st.text_area("Problem")
# ... 6 more fields
```

### After (V2.6.0)
```python
# User pastes ANY text
raw_text = st.text_area("Paste your ideas")
ideas, cost = parse_ideas_from_text(raw_text)  # AI extracts structure
```

**Code Location:** `src/evaluators.py` → `parse_ideas_from_text()`

**Prompt:** `IDEA_PARSER_PROMPT` in `src/config.py`

---

## Change 3: Multi-Model Deep Research (Always On)

### Before (V2.5.9)
```python
# Optional, single model
if user_wants_research:
    research = perplexity.search(idea)
```

### After (V2.6.0)
```python
# Always runs, 3 models in parallel
def run_deep_research(idea):
    with ThreadPoolExecutor(3) as executor:
        perplexity_result = executor.submit(call_perplexity, prompt)
        grok_result = executor.submit(call_grok, prompt)
        gemini_result = executor.submit(call_gemini, prompt)
    
    return merge_results(perplexity, grok, gemini)
```

**Code Location:** `src/evaluators.py` → `run_deep_research()`

**Prompts:**
- `PERPLEXITY_RESEARCH_PROMPT` — Market data, competitors
- `GROK_RESEARCH_PROMPT` — Contrarian analysis, timing
- `GEMINI_RESEARCH_PROMPT` — Deep synthesis, patterns

---

## Change 4: AI-Based Risk Evaluation (No Binary Kills)

### Before (V2.5.9)
```python
# Binary pattern matching
TARPIT_PATTERNS = [("marketplace", "Two-sided problem")]

for pattern, reason in TARPIT_PATTERNS:
    if pattern in idea_text:
        kill(idea)  # Instant death, no appeal
```

### After (V2.6.0)
```python
# AI evaluation for each triggered pattern
for pattern, reason in TARPIT_PATTERNS:
    if pattern in idea_text:
        assessment = evaluate_tarpit_risk(
            idea, pattern, reason,
            founder_profile, research_summary
        )
        
        if assessment["risk_level"] == "CRITICAL" and not assessment["proceed_recommendation"]:
            soft_kill(idea, reasoning=assessment["reasoning"])
        else:
            proceed_with_flag(idea, flag=pattern)
```

**Code Location:** `src/evaluators.py` → `evaluate_tarpit_risk()`, `evaluate_distribution_risk()`, `evaluate_regulatory_risk()`

**Key Prompts:**
- `TARPIT_EVALUATOR_PROMPT` — "Can this overcome the classic trap?"
- `DISTRIBUTION_EVALUATOR_PROMPT` — "Can solo founder reach this customer?"
- `REGULATORY_EVALUATOR_PROMPT` — "Does this ACTUALLY need licenses?"

---

## Change 5: Multi-Agent YC Panel

### Before (V2.5.9)
```python
# Single Claude call
def score_idea_with_yc_filter(idea, founder_profile):
    response = claude.call(YC_FILTER_PROMPT)
    return {"score": response.score}
```

### After (V2.6.0)
```python
# 3 partners evaluate in parallel, then synthesize
def run_yc_panel_evaluation(idea, founder_profile):
    with ThreadPoolExecutor(3) as executor:
        technical = executor.submit(call_claude_opus, YC_TECHNICAL_PARTNER_PROMPT)
        market = executor.submit(call_grok, YC_MARKET_PARTNER_PROMPT)
        founder = executor.submit(call_gemini, YC_FOUNDER_FIT_PARTNER_PROMPT)
    
    synthesis = call_claude(YC_PANEL_SYNTHESIS_PROMPT.format(
        technical=technical.result(),
        market=market.result(),
        founder=founder.result()
    ))
    
    return synthesis  # Includes debate resolution
```

**Code Location:** `src/evaluators.py` → `run_yc_panel_evaluation()`

**Prompts:**
- `YC_TECHNICAL_PARTNER_PROMPT` — Technical moat, defensibility
- `YC_MARKET_PARTNER_PROMPT` — Market size, timing
- `YC_FOUNDER_FIT_PARTNER_PROMPT` — Founder advantages
- `YC_PANEL_SYNTHESIS_PROMPT` — Debate resolution

---

## Change 6: Multi-Model Debate Agents

### Before (V2.5.9)
```python
AGENT_CONFIGS = {
    "researcher": {"model": "claude", ...},
    "bear": {"model": "claude", ...},
    "bull": {"model": "claude", ...},
    # All agents use Claude
}
```

### After (V2.6.0)
```python
AGENT_CONFIGS = {
    "researcher": {"model": "perplexity", ...},  # Best at search
    "customer": {"model": "claude", ...},        # Best at role-play
    "bear": {"model": "grok", ...},              # Most contrarian
    "bull": {"model": "gemini", ...},            # Best at hidden value
    "financial": {"model": "claude", ...},       # Best at code
    "execution": {"model": "claude", ...},       # Best at planning
    "judge": {"model": "panel", ...},            # All 3 vote
}
```

**Code Location:** `src/config.py` → `AGENT_CONFIGS`

---

## File Changes Summary

| File | V2.5.9 Lines | V2.6.0 Lines | Change |
|------|-------------|-------------|--------|
| `src/config.py` | 514 | 580 | +66 (new prompts) |
| `src/evaluators.py` | 0 | 520 | NEW FILE |
| `app.py` | 985 | 615 | -370 (simplified) |

---

## New Prompts Added

| Prompt | Purpose |
|--------|---------|
| `IDEA_PARSER_PROMPT` | Extract structured ideas from any text |
| `INPUT_QUALITY_PROMPT` | Assess idea quality, decide path |
| `PERPLEXITY_RESEARCH_PROMPT` | Market data, competitors |
| `GROK_RESEARCH_PROMPT` | Contrarian analysis |
| `GEMINI_RESEARCH_PROMPT` | Deep synthesis |
| `TARPIT_EVALUATOR_PROMPT` | Can idea overcome tarpit? |
| `DISTRIBUTION_EVALUATOR_PROMPT` | Can solo founder reach customer? |
| `REGULATORY_EVALUATOR_PROMPT` | Does product need licenses? |
| `YC_TECHNICAL_PARTNER_PROMPT` | Technical scoring |
| `YC_MARKET_PARTNER_PROMPT` | Market scoring |
| `YC_FOUNDER_FIT_PARTNER_PROMPT` | Founder scoring |
| `YC_PANEL_SYNTHESIS_PROMPT` | Debate resolution |

---

## Renamed Constants

| V2.5.9 | V2.6.0 | Reason |
|--------|--------|--------|
| `TARPIT_PATTERNS` | `TARPIT_PATTERNS` | Same (now flags, not kills) |
| `DISTRIBUTION_RED_FLAGS` | `DISTRIBUTION_FLAGS` | Softer naming |
| `REGULATORY_RISKS` | `REGULATORY_FLAGS` | Softer naming |

---

## API Requirements Change

| V2.5.9 | V2.6.0 |
|--------|--------|
| Anthropic: Required | Anthropic: Required |
| Perplexity: Recommended | Perplexity: **Required** |
| xAI: Optional | xAI: **Required** |
| Google: Optional | Google: **Required** |

**V2.6.0 requires ALL 4 API keys for full functionality.**

---

## Pipeline Stages Comparison

| V2.5.9 | V2.6.0 |
|--------|--------|
| 0: Founder Profile | 0: Founder Profile |
| 1: Mode Selection | ~~REMOVED~~ |
| 2: Idea Input (forms) | 1: Smart Input (any format) |
| 3: Deep Research (optional) | 2: Quality Assessment (NEW) |
| 4: Tarpit Filter (kill) | 3: Deep Research (always) |
| 5: Distribution Filter (kill) | 4: AI Risk Evaluation (smart) |
| 6: Regulatory Filter (kill) | 5: YC Panel (multi-agent) |
| 7: YC Filter (Claude only) | 6: Debate |
| 8: Canvas | 7: Cross-Check |
| 9: Debate | 8: Final Ranking |
| 10: Cross-Check | |
| 11: Final Ranking | |

**Reduced from 12 stages to 9 stages** (consolidated filters into single AI evaluation).
