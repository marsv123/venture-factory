# Venture Factory V2.6.1 — Smart Mode

## 🔧 V2.6.1 Fixes (from Grok + Gemini Review)

| Fix | Issue | Solution |
|-----|-------|----------|
| #1 | Curly brace crash | Escape `{}` before `.format()` |
| #2 | Empty ideas silent fail | Multi-strategy fallback (JSON → split → single) |
| #5 | Rate limit collisions | Semaphores + exponential backoff |
| #6 | YC Partner failure | Retry same model → fallback to Claude |
| #7 | Risk aggregation | 2+ HIGH risks = CRITICAL |
| #8 | Fallback parsing | Split by bullets/numbers before single-idea |
| #9 | Auto mode annoying | User override button added |

## 🆕 V2.6.0 Features

### 1. Smart Input Parsing
Paste plain text in ANY format. AI extracts structured ideas.
```
INPUT: "App for restaurants to manage inventory with AI predictions"

AI EXTRACTS:
{
  "name": "Restaurant AI Inventory",
  "description": "AI-powered inventory management for restaurants",
  "problem": "Restaurants waste food due to poor inventory management",
  "target_customer": "Restaurant owners"
}
```

### 2. Multi-Model Deep Research (Always On)
Triangulated research using 3 models in parallel:

| Model | Strength |
|-------|----------|
| Perplexity | Real-time web search, citations |
| Grok | Contrarian takes, X/Twitter sentiment |
| Gemini | Deep synthesis, pattern recognition |

### 3. AI-Based Risk Evaluation (No Binary Kills)
Instead of instant kill on "marketplace", AI evaluates:
- Does THIS idea have a novel cold-start solution?
- Does research show similar approaches succeeding?
- Does founder have specific advantages?

### 4. Multi-Agent YC Panel
Three "YC Partners" evaluate from different angles:

| Partner | Model | Focus |
|---------|-------|-------|
| Technical | Claude Opus | Technical moat, defensibility |
| Market | Grok | Market size, timing, competition |
| Founder Fit | Gemini | Founder-market fit, execution |

### 5. Multi-Model Debate Swarm
Each agent uses the best model for their role:

| Agent | Model | Why |
|-------|-------|-----|
| 🔬 Researcher | Perplexity | Best at real-time search |
| 😫 Customer | Claude | Best at role-play |
| 🐻 Bear | Grok | Most contrarian |
| 🐂 Bull | Gemini | Good at hidden value |
| 💰 Financial | Claude | Best at code execution |
| 🔧 Execution | Claude | Best at planning |
| ⚖️ Judge | Panel | All 3 vote |

## 📁 File Structure

```
venture_factory_v261/
├── app.py                 # Streamlit UI
├── requirements.txt
├── .env.example
└── src/
    ├── __init__.py
    ├── config.py          # All prompts & settings
    ├── evaluators.py      # AI risk evaluators (V2.6.1 fixes here)
    └── agents/
        └── swarm.py       # Debate engine
```

## 🚀 Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add ALL 4 API keys
streamlit run app.py
```

## 🔑 Required API Keys

| Key | Purpose |
|-----|---------|
| `ANTHROPIC_API_KEY` | Claude agents |
| `PERPLEXITY_API_KEY` | Deep research |
| `XAI_API_KEY` | Grok agents |
| `GOOGLE_API_KEY` | Gemini agents |

**All 4 required for full functionality.**

## 📊 Pipeline (9 Stages)

```
Stage 0: Founder Profile
    ↓
Stage 1: Smart Input (paste any format)
    ↓
Stage 2: Quality Assessment + User Override
    ↓
Stage 3: Multi-Model Deep Research
    ↓
Stage 4: AI Risk Evaluation
    ↓
Stage 5: Multi-Agent YC Panel
    ↓
Stage 6: Multi-Model Debate
    ↓
Stage 7: Cross-Check Panel
    ↓
Stage 8: Final Ranking
```

## 💰 Cost Estimate

| Stage | Cost |
|-------|------|
| Input + Assessment | ~€0.10 |
| Deep Research (3 models × N ideas) | ~€1.50 |
| Risk Evaluation | ~€0.50 |
| YC Panel (3 partners × N ideas) | ~€2.00 |
| Debate (7 agents × 5 ideas) | ~€4.00 |
| Cross-Check | ~€2.00 |
| **Total (5 ideas)** | **~€10-12** |

## 📝 Changelog

### V2.6.1 (Current) — Stability Fixes
- Fix curly brace crash in user input
- Fix empty ideas silent failure
- Add rate limit protection (semaphores)
- Better YC partner failure handling (retry + fallback)
- Fix risk aggregation (2+ HIGH = CRITICAL)
- Add user override for auto mode

### V2.6.0 — Smart Mode
- Smart input parsing
- Multi-model deep research (always on)
- AI-based risk evaluation
- Multi-agent YC panel
- Multi-model debate swarm
