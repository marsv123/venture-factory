# Venture Factory V2.5.9 — How It Works

A plain English guide to understanding the system, its flows, constraints, and logic.

---

## Table of Contents

1. [Overview: What This System Does](#overview)
2. [The Two Modes](#two-modes)
3. [Stage 0: Founder Profile](#stage-0)
4. [Stage 1: Lens Selection (Generate Mode Only)](#stage-1)
5. [Stage 2: Deep Research](#stage-2)
6. [Stage 3: Idea Generation (Generate Mode Only)](#stage-3)
7. [Stage 4: Tarpit Filter](#stage-4)
8. [Stage 5: Distribution Filter](#stage-5)
9. [Stage 6: Regulatory Filter](#stage-6)
10. [Stage 7: YC Filter + Top 5 Cutoff](#stage-7)
11. [Stage 8: Canvas Generation](#stage-8)
12. [Stage 9: God Mode Debate](#stage-9)
13. [Stage 10: Cross-Check Panel](#stage-10)
14. [Stage 11: Final Ranking](#stage-11)
15. [Cost Summary](#costs)

---

<a name="overview"></a>
## 1. Overview: What This System Does

Venture Factory is an AI-powered business idea validator. It takes your situation (skills, budget, time) and either:

- **Generates** new business ideas tailored to you, OR
- **Evaluates** your existing ideas

Then it ruthlessly filters, debates, and scores each idea using multiple AI models to answer one question:

> "Should this founder pursue this idea?"

The system is designed to **kill bad ideas early** and **validate good ideas thoroughly**. It's intentionally harsh because a failed startup costs years of your life and potentially hundreds of thousands of euros.

---

<a name="two-modes"></a>
## 2. The Two Modes

### Generate Mode (Full Pipeline)
**Use when:** You don't have specific ideas yet and want the system to suggest opportunities based on your profile.

**What happens:**
1. You answer questions about yourself (skills, budget, time, interests)
2. The system picks "lenses" (angles for generating ideas)
3. It researches markets using those lenses
4. It generates 15-25 raw ideas
5. Filters kill the weak ones
6. Survivors get debated and scored
7. You get a ranked list

**Stages run:** All 11 (0 through 11)

---

### Evaluate Mode (Your Ideas)
**Use when:** You already have business ideas (in a Word doc or in your head) and want them validated.

**What happens:**
1. You answer 4 quick questions about yourself
2. You upload or paste your ideas
3. The system researches your specific ideas
4. Same filters, debate, and scoring as Generate mode
5. You get a ranked list with recommendations

**Stages run:** 0, 2, 4-11 (skips Stage 1 lens selection and Stage 3 idea generation)

---

<a name="stage-0"></a>
## 3. Stage 0: Founder Profile

### What Happens
You answer questions about yourself so the system knows what you can actually build.

### Questions Asked

| Question | Why It Matters |
|----------|----------------|
| **Technical skills** | Determines what you can build without hiring |
| **Budget** | Affects what's possible (€5K vs €100K opens different doors) |
| **Time available** | Full-time founder vs side project changes everything |
| **Team situation** | Solo founder has different options than a team of 3 |
| **Target markets** (Generate mode) | Where you want to sell (Germany, EU, US, Global) |
| **Domain expertise** (Generate mode) | Industries where you have insider knowledge |
| **Business model preferences** (Generate mode) | SaaS, marketplace, services, etc. |
| **Deal-breakers** (Generate mode) | What you refuse to build (e.g., "no hardware") |

### Constraints Applied
- In Evaluate mode, only 4 questions are asked (skills, budget, time, team)
- Other fields are inferred from your uploaded ideas

### Output
A founder profile object that's used throughout the pipeline to personalize filtering and scoring.

---

<a name="stage-1"></a>
## 4. Stage 1: Lens Selection (Generate Mode Only)

### What Happens
The system picks 3-5 "lenses" — different angles for generating ideas — based on your founder profile.

### Example Lenses

| Lens | What It Does |
|------|--------------|
| "Automate what experts do manually" | Looks for tasks that require expensive human expertise |
| "Bring X from industry A to industry B" | Takes proven solutions and transplants them |
| "Make expensive things cheap" | Finds high-cost services that technology can commoditize |
| "Unbundle the bundled" | Breaks apart all-in-one solutions into focused tools |
| "Pick the market everyone ignores" | Finds underserved niches with real pain |

### Constraints Applied
- Lens selection considers your skills (technical lenses for developers)
- Lens selection considers your budget (capital-intensive lenses only for higher budgets)
- Lens selection considers your time (moonshot lenses only for full-time founders)

### Output
3-5 lens prompts that will be used in Stage 2 and Stage 3.

---

<a name="stage-2"></a>
## 5. Stage 2: Deep Research

### What Happens
The system spends 2-3 minutes per idea cluster gathering real market data using multiple AI providers.

### Research Sources

| Provider | What It Contributes |
|----------|---------------------|
| **Perplexity** | Web search with citations (market size, competitors, news) |
| **Grok** | Different training data, hot takes, trend analysis |
| **Gemini** | Google's knowledge graph, different perspective |

### Information Gathered
- **Market size**: Total addressable market (TAM), serviceable market (SAM)
- **Competitors**: Who else is doing this? How are they priced?
- **Trends**: Is this market growing or shrinking?
- **Pain points**: What do customers complain about?
- **News**: Recent developments, funding rounds, acquisitions
- **Pricing**: What do existing solutions charge?

### Constraints Applied
- Research is truncated to ~2000 tokens for most agents (to manage costs)
- Full research (~10,000 tokens) is given only to the Researcher agent in debates
- Research from each provider is merged and deduplicated

### Output
A 2,000-4,000 word research brief per idea cluster, attached to each idea for later stages.

---

<a name="stage-3"></a>
## 6. Stage 3: Idea Generation (Generate Mode Only)

### What Happens
For each lens from Stage 1, the system generates 3-5 raw business ideas using your founder profile and the research.

### Generation Logic
Each idea is generated with:
- Your specific skills in mind ("Given that you know Python and ML...")
- Your budget constraints ("With €20K, you could...")
- Your time availability ("For a part-time project...")
- The market research from Stage 2

### Output Structure
Each raw idea includes:
- **Name**: Short, descriptive title
- **One-liner**: What it does in one sentence
- **Target customer**: Who buys this
- **Problem**: What pain it solves
- **Solution**: How it solves it

### Constraints Applied
- Ideas must be technically feasible for the founder
- Ideas must be achievable within the stated budget
- Ideas should match preferred business models (if specified)
- Deal-breakers are excluded (e.g., if you said "no B2C", no consumer apps)

### Output
15-25 raw idea sketches, ready for filtering.

---

<a name="stage-4"></a>
## 7. Stage 4: Tarpit Filter

### What Happens
The system checks each idea against known "tarpit" patterns — attractive-looking ideas that trap and kill founders.

### Tarpit Patterns (Ideas That Get Killed)

| Pattern | Why It's a Trap |
|---------|-----------------|
| **Social network** | Requires network effects. Without users, there's no value. Almost impossible for solo founders to bootstrap. |
| **Two-sided marketplace** | Chicken-and-egg problem. Need buyers to attract sellers, need sellers to attract buyers. Extremely capital-intensive. |
| **Consumer app** | 0.01% success rate. Requires viral growth or massive marketing budget. App store discovery is brutal. |
| **Dating app** | Saturated market with strong network effects. Tinder, Bumble, Hinge already won. |
| **Todo app** | Thousands exist. Notion, Todoist, Things, TickTick. Zero differentiation possible. |
| **Note-taking app** | Crowded market dominated by Notion, Obsidian, Roam, Bear. |
| **Habit tracker** | Graveyard of failed apps. Users don't stick. Low willingness to pay. |
| **Messaging app** | WhatsApp, Telegram, Signal already won. Network effects make switching impossible. |

### Logic Applied
1. Extract idea name, description, and one-liner
2. Check against pattern list (case-insensitive)
3. If match found → KILL with reason
4. If no match → SURVIVE to next stage

### Output
- **Survivors**: Ideas that passed (move to Stage 5)
- **Killed**: Ideas that matched tarpit patterns (with specific reasons)

---

<a name="stage-5"></a>
## 8. Stage 5: Distribution Filter

### What Happens
The system asks: "How will the first 100 customers find this product?"

Ideas without a clear distribution path are killed.

### Distribution Red Flags (Ideas That Get Killed)

| Red Flag | Why It's a Problem |
|----------|-------------------|
| **Enterprise target** | Enterprise sales require 6-12 month cycles. A solo founder can't survive that long without revenue. Need relationships, RFPs, procurement. |
| **Government target** | Government procurement is slow, bureaucratic, and requires connections. Often mandates local presence, certifications, security clearances. |
| **Hospital/healthcare institution** | Notoriously hard to sell to. Long approval cycles, IT security reviews, HIPAA compliance, committee decisions. |
| **Fortune 500 target** | Large enterprise sales cycles incompatible with bootstrapping. Need sales team, legal, enterprise features. |
| **No target customer specified** | If you can't name who buys this, you don't have a business. "Everyone" is not a customer segment. |

### Logic Applied
1. Check if target customer field is empty → KILL
2. Check if target customer matches red flag patterns → KILL
3. Otherwise → SURVIVE

### Constraint Philosophy
The filter is intentionally conservative. It's better to kill a potentially viable idea than to let a founder spend 2 years on something they can't sell.

### Output
- **Survivors**: Ideas with clear, reachable customer segments
- **Killed**: Ideas with distribution problems (with reasons)

---

<a name="stage-6"></a>
## 9. Stage 6: Regulatory Filter

### What Happens
The system checks for regulatory landmines that would make the idea impractical for a bootstrapped founder.

### Regulatory Risks (Ideas That Get Killed)

| Risk Area | Why It's a Problem |
|-----------|-------------------|
| **Medical device** | Requires FDA approval (US) or CE marking (EU). Years of clinical trials, documentation, quality management systems. €100K+ just for certification. |
| **Healthcare/HIPAA** | Must comply with patient data regulations. Security requirements, audits, BAAs with every vendor. One breach = catastrophic liability. |
| **Banking** | Requires banking license or partnership with licensed entity. Strict capital requirements, ongoing compliance, regulatory examinations. |
| **Insurance** | Complex regulations, state-by-state licensing (US), reserve requirements, actuarial needs. |
| **Crypto/Web3** | Regulatory uncertainty. May be securities, may be commodities, may be banned. Changes constantly. Risk of retroactive enforcement. |
| **Children's data** | COPPA compliance (US), GDPR-K (EU). Parental consent requirements, data minimization, regular audits. |
| **Gambling** | Gambling licenses required in each jurisdiction. Often banned or heavily restricted. Ongoing compliance costs. |
| **Financial advice** | Requires registration as investment advisor. Fiduciary duties, compliance costs, liability. |
| **Legal advice** | Unauthorized practice of law is illegal. Bar associations actively prosecute. |
| **Pharmaceuticals** | Drug regulations, prescribing requirements, controlled substance handling. |

### Logic Applied
1. Concatenate all idea text (name, description, one-liner, target customer)
2. Check against regulatory risk patterns
3. If match found → KILL with specific regulatory concern
4. Otherwise → SURVIVE

### Output
- **Survivors**: Ideas without major regulatory burden
- **Killed**: Ideas that would require legal/regulatory infrastructure beyond a solo founder's capacity

---

<a name="stage-7"></a>
## 10. Stage 7: YC Filter + Top 5 Cutoff

### What Happens
The system scores each surviving idea using Y Combinator's investment criteria, then keeps only the top 5.

### How Scoring Works (V2.5.9)
Each idea is scored by Claude using a structured prompt:

**Scoring Criteria** (25 points each, 100 total):

| Criterion | What It Measures |
|-----------|------------------|
| **Market Size (0-25)** | Is this a large or growing market? Can this be a $1B+ company? Even if you're bootstrapping, bigger markets = more room for error. |
| **Problem Clarity (0-25)** | Is this a real, painful problem? Painkiller vs vitamin? Would customers pay to make this pain go away? |
| **Founder-Market Fit (0-25)** | Does THIS founder have unfair advantages? Domain expertise, network, technical skills that matter for this specific problem? |
| **Technical Insight (0-25)** | Is there a non-obvious approach? Why now? What has changed that makes this possible today but not 5 years ago? |

### Scoring Philosophy
- Most ideas score 40-60 (mediocre)
- Only exceptional ideas get 80+
- The system is intentionally harsh

### Output Per Idea
```json
{
  "score": 65,
  "market_size_score": 15,
  "problem_clarity_score": 18,
  "founder_fit_score": 12,
  "technical_insight_score": 20,
  "reasoning": "Brief explanation",
  "fatal_flaw": "If any, null otherwise",
  "hidden_strength": "If any, null otherwise"
}
```

### Cutoff Logic
1. Score all surviving ideas (in parallel for speed)
2. Sort by total score (descending)
3. Keep top 5
4. Kill the rest (with their scores as the reason)

### Why Only 5?
- Debate is expensive (~€0.85 per idea)
- Debate is time-consuming (~3-5 minutes per idea)
- Most value is in deeply analyzing a few good ideas, not shallowly analyzing many mediocre ones

### Output
- **Survivors**: Top 5 ideas by YC score
- **Killed**: Ideas below the cutoff (with scores)

---

<a name="stage-8"></a>
## 11. Stage 8: Canvas Generation

### What Happens
The system generates a Business Model Canvas for each surviving idea.

### Canvas Components

| Component | What It Contains |
|-----------|------------------|
| **Problem** | The specific pain point being solved |
| **Solution** | How the product solves it |
| **Unique Value Proposition** | Why customers would choose this over alternatives |
| **Customer Segments** | Who exactly are the buyers (specific personas) |
| **Channels** | How customers will find and buy the product |
| **Revenue Streams** | How money is made (subscription, transaction, etc.) |
| **Cost Structure** | Major cost drivers (hosting, development, marketing) |
| **Key Metrics** | What numbers to track (MRR, churn, CAC, LTV) |
| **Unfair Advantage** | What's hard for competitors to copy |

### Why Canvases?
The canvas format forces structured thinking and provides consistent input for the debate. Agents can refer to specific components rather than interpreting freeform text.

### Output
5 detailed Business Model Canvases, one per surviving idea.

---

<a name="stage-9"></a>
## 12. Stage 9: God Mode Debate

### What Happens
Seven AI agents debate each idea across 3 rounds. Each agent has a specific role and perspective.

### The Seven Agents

| Agent | Role | Tools | What They Do |
|-------|------|-------|--------------|
| 🔬 **Researcher** | Market Analyst | Web search | Finds real data: market size, competitors, pricing. Verifies claims with actual sources. |
| 😫 **Customer** | Ideal Buyer (Role-play) | None | Speaks as the target customer. Describes pain viscerally. Says what they've tried and why it failed. |
| 🐻 **Bear** | Skeptical VC | None | Tries to kill the idea. Finds every failure mode. Names specific competitors. Attacks unit economics. |
| 🐂 **Bull** | Optimistic VC | None | Defends the idea. Finds hidden genius. Counters Bear's arguments with specific rebuttals. |
| 💰 **Financial** | Startup CFO | Code execution | Builds financial models. Calculates revenue projections, unit economics, break-even. Uses numpy. |
| 🔧 **Execution** | Serial Founder | None | Creates a 60-day launch plan. Identifies blockers, dependencies, de-risking experiments. |
| ⚖️ **Judge** | Final Arbiter | None | Weighs all evidence. Gives final score (0-100) and verdict. Sees all tool results. |

### Debate Flow

**Round 1: Opening Statements**
- Each agent speaks in order (Researcher → Customer → Bear → Bull → Financial → Execution → Judge)
- Researcher searches for real market data
- Customer describes their pain
- Bear attacks the idea
- Bull defends
- Financial runs calculations
- Execution outlines the plan
- Judge summarizes the state of the debate

**Round 2: Deepening**
- Agents respond to each other's arguments
- Researcher can do more searches based on Bear's questions
- Financial can refine models based on feedback
- Bear and Bull go back and forth
- Judge tracks which arguments are winning

**Round 3: Final Arguments**
- Each agent gives their final position
- Judge delivers the verdict

### Tool Usage

**Web Search (Researcher only)**
- Max 5 searches per round (rate limited)
- Results are cached to avoid duplicate queries
- Search results are visible to all agents (especially Judge)

**Code Execution (Financial only)**
- Runs in isolated sandbox (security)
- Has numpy for calculations
- Cannot access files, network, or dangerous functions
- Timeout after 10 seconds (prevents infinite loops)

### Context Retention
All tool results (search results, calculation outputs) are appended to the conversation history. This means the Judge sees the actual data, not just summaries.

### Judge's Verdict

| Score | Verdict | Meaning |
|-------|---------|---------|
| 90-100 | STRONG PASS | Rare. Clear path to $1M+ ARR. Execute immediately. |
| 80-89 | PASS | Good opportunity. Manageable risks. Recommended to pursue. |
| 70-79 | CONDITIONAL | Promising but needs specific validation before committing. |
| 50-69 | FAIL | Significant issues. Not recommended for this founder. |
| 0-49 | STRONG FAIL | Fatal flaws. Do not pursue. |

### Output Per Idea
```json
{
  "score": 75,
  "verdict": "CONDITIONAL",
  "confidence": "MEDIUM",
  "key_risk": "The single biggest thing that could kill this",
  "key_opportunity": "The single biggest upside",
  "next_step": "The ONE thing to do in the next 7 days"
}
```

---

<a name="stage-10"></a>
## 13. Stage 10: Cross-Check Panel

### What Happens
Three different AI models independently review the swarm's verdict. This catches blind spots from any single model's training.

### The Panel

| Model | Weight | Why Included |
|-------|--------|--------------|
| **Claude Opus** | 35% | Anthropic's smartest model. Best at nuanced reasoning. |
| **Grok** | 15% | Different training data (Twitter/X). Different perspective on markets and trends. |
| **Gemini** | 15% | Google's model. Access to different data and knowledge. |
| **Swarm** (original) | 35% | The 7-agent debate result. Already has deep context. |

### What Each Model Is Asked
1. Do you AGREE, PARTIALLY AGREE, or DISAGREE with the swarm's score?
2. What did the swarm MISS or get WRONG?
3. What's YOUR independent score (0-100)?
4. What's the ONE thing that would change your mind?
5. Final recommendation: PURSUE, PIVOT, or PASS?

### Parallel Execution
All three models run simultaneously (not sequentially) to reduce wait time from ~45 seconds to ~15 seconds.

### Consensus Calculation

**Weighted Score:**
```
Consensus = (Opus × 0.35) + (Swarm × 0.35) + (Grok × 0.15) + (Gemini × 0.15)
```

**Agreement Level:**
- HIGH_CONSENSUS: 2+ models agree with swarm
- MIXED: Split opinions
- HIGH_DISAGREEMENT: 2+ models disagree with swarm

**Panel Recommendation:**
- PURSUE: 2+ models recommend pursuing
- PASS: 2+ models recommend passing
- NEEDS_MORE_VALIDATION: Split opinion

### Why Multiple Models?
Each model has different:
- Training data (different internet snapshots, different sources)
- Biases (some are more optimistic, some more skeptical)
- Knowledge gaps (each knows things the others don't)

Consensus across different models is stronger signal than any single model's confidence.

### Output
```json
{
  "panel_scores": {
    "opus": 78,
    "grok": 72,
    "gemini": 75,
    "swarm": 74
  },
  "consensus_score": 75.3,
  "score_spread": 6,
  "agreement_level": "HIGH_CONSENSUS",
  "panel_recommendation": "PURSUE",
  "key_concerns": [
    "opus: Market timing risk",
    "grok: Founder-market fit unclear",
    "gemini: Competition from incumbents"
  ],
  "key_opportunities": [
    "opus: Strong technical moat",
    "grok: Underserved niche",
    "gemini: Network effects potential"
  ]
}
```

---

<a name="stage-11"></a>
## 14. Stage 11: Final Ranking

### What Happens
All surviving ideas are ranked by consensus score and presented with full details.

### Ranking Logic
1. Sort ideas by consensus_score (descending)
2. Assign ranks (1st, 2nd, 3rd, etc.)
3. Display with full details

### Output Per Idea

| Field | Description |
|-------|-------------|
| **Rank** | Position in final ranking |
| **Name** | Idea name |
| **Consensus Score** | Weighted average across all models |
| **Swarm Score** | Original 7-agent debate score |
| **Verdict** | STRONG PASS / PASS / CONDITIONAL / FAIL / STRONG FAIL |
| **Agreement Level** | HIGH_CONSENSUS / MIXED / HIGH_DISAGREEMENT |
| **Panel Recommendation** | PURSUE / PIVOT / PASS / NEEDS_MORE_VALIDATION |
| **Key Risk** | The biggest thing that could kill this |
| **Key Opportunity** | The biggest upside |
| **Next Step** | The ONE thing to do in the next 7 days |

### Ideas Graveyard
All killed ideas are collected with:
- Stage where they were killed
- Specific reason for killing

This helps you understand why certain ideas didn't make it.

### Cost Summary
Total pipeline cost in EUR, broken down by:
- YC filter scoring
- Swarm debates
- Cross-check panel

---

<a name="costs"></a>
## 15. Cost Summary

### Typical Costs Per Stage

| Stage | Cost | Notes |
|-------|------|-------|
| Deep Research | ~€0.50 | Per idea cluster (Perplexity + processing) |
| YC Filter | ~€0.02 | Per idea (Claude Sonnet, short prompt) |
| Swarm Debate | ~€0.85 | Per idea (7 agents × 3 rounds) |
| Opus Cross-Check | ~€0.30 | Per idea |
| Grok Cross-Check | ~€0.15 | Per idea |
| Gemini Cross-Check | ~€0.10 | Per idea |

### Typical Full Pipeline Cost

| Scenario | Ideas In | Ideas Debated | Total Cost |
|----------|----------|---------------|------------|
| Generate Mode (20 raw ideas) | 20 | 5 | ~€8-10 |
| Evaluate Mode (10 imported ideas) | 10 | 5 | ~€6-8 |
| Evaluate Mode (5 imported ideas) | 5 | 5 | ~€5-7 |

### Cost Optimization Options

1. **Lite Mode**: Skip tools (no web search, no code execution). Faster and cheaper but less thorough.
2. **Single Cross-Check**: Use only Opus instead of full panel. Saves ~€0.25 per idea.
3. **Fewer Rounds**: Run 2 debate rounds instead of 3. Saves ~30% on swarm costs.

---

## Summary: The Pipeline at a Glance

```
YOUR INPUT
    ↓
Stage 0: Who are you? (skills, budget, time)
    ↓
[Generate Mode: Stages 1 & 3 create ideas]
[Evaluate Mode: You provide ideas]
    ↓
Stage 2: Research your ideas deeply
    ↓
Stage 4: Kill tarpit ideas (social networks, marketplaces, todo apps)
    ↓
Stage 5: Kill ideas you can't reach customers for (enterprise, government)
    ↓
Stage 6: Kill ideas with regulatory nightmares (medical, banking, crypto)
    ↓
Stage 7: Score remaining ideas, keep top 5 only
    ↓
Stage 8: Build Business Model Canvas for each
    ↓
Stage 9: 7 agents debate each idea (3 rounds)
    ↓
Stage 10: 3 models cross-check (Opus, Grok, Gemini)
    ↓
Stage 11: Final ranking with recommendations
    ↓
YOUR OUTPUT: Ranked list with scores, risks, opportunities, and next steps
```

**The goal**: Kill bad ideas early, validate good ideas thoroughly, and give you confidence (or appropriate caution) before you commit years of your life.

---

*Venture Factory V2.5.9 — Now you know how it works.*
