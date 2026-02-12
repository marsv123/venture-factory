# Venture Factory V2.5.9 — Complete Implementation Specification

## For: Gemini Code Assistant
## Purpose: Build a production-ready web application
## Output: React/Next.js application with Python FastAPI backend

---

# TABLE OF CONTENTS

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Database Schema](#4-database-schema)
5. [API Endpoints](#5-api-endpoints)
6. [Frontend Pages & Components](#6-frontend-pages--components)
7. [Stage-by-Stage Implementation](#7-stage-by-stage-implementation)
8. [All Prompts & Templates](#8-all-prompts--templates)
9. [Filter Logic (Exact Patterns)](#9-filter-logic-exact-patterns)
10. [Cost Calculation](#10-cost-calculation)
11. [Error Handling](#11-error-handling)
12. [Environment Variables](#12-environment-variables)
13. [Deployment](#13-deployment)

---

# 1. PROJECT OVERVIEW

## What This System Does

Venture Factory is an AI-powered business idea validator. It has two modes:

### Generate Mode
- User provides their founder profile (skills, budget, time, preferences)
- System generates business ideas tailored to them
- Ideas go through filtering, debate, and scoring
- Output: Ranked list of validated business opportunities

### Evaluate Mode
- User provides their own business ideas (paste or upload .docx)
- System validates those specific ideas
- Same filtering, debate, and scoring pipeline
- Output: Ranked list with recommendations

## Core Philosophy
- Kill bad ideas early (save founder's time and money)
- Validate good ideas thoroughly (multi-agent debate)
- Cross-check with multiple AI models (reduce blind spots)
- Be intentionally harsh (failed startups cost years of life)

---

# 2. ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND (Next.js)                      │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐           │
│  │ Landing │ │ Profile │ │ Pipeline│ │ Results │           │
│  │  Page   │ │  Form   │ │  View   │ │  Page   │           │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘           │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   /api/run   │  │  /api/stage  │  │  /api/cost   │      │
│  │   Pipeline   │  │   Status     │  │   Summary    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                   PIPELINE ENGINE                      │  │
│  │  Stage 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │  Anthropic │  │ Perplexity │  │    xAI     │            │
│  │    API     │  │    API     │  │   (Grok)   │            │
│  └────────────┘  └────────────┘  └────────────┘            │
│  ┌────────────┐  ┌────────────┐                            │
│  │   Google   │  │  Code      │                            │
│  │  (Gemini)  │  │  Sandbox   │                            │
│  └────────────┘  └────────────┘                            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    DATABASE (PostgreSQL)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │  Runs    │ │  Ideas   │ │  Debates │ │   Costs  │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└─────────────────────────────────────────────────────────────┘
```

---

# 3. TECH STACK

## Frontend
- **Framework**: Next.js 14 (App Router)
- **UI Library**: Tailwind CSS + shadcn/ui
- **State Management**: React Query (TanStack Query)
- **Forms**: React Hook Form + Zod validation
- **Real-time Updates**: Server-Sent Events (SSE)

## Backend
- **Framework**: FastAPI (Python 3.11+)
- **Task Queue**: Celery with Redis (for long-running pipeline)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic

## AI Providers
- **Anthropic**: Claude Sonnet (swarm), Claude Opus (cross-check)
- **Perplexity**: sonar-pro (web search)
- **xAI**: grok-3 with grok-beta fallback
- **Google**: gemini-2.0-flash-exp

## Infrastructure
- **Hosting**: Vercel (frontend) + Railway/Render (backend)
- **Database**: Supabase or Railway PostgreSQL
- **Redis**: Upstash or Railway Redis
- **Secrets**: Environment variables

---

# 4. DATABASE SCHEMA

```sql
-- Users (optional, for multi-user support)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Pipeline Runs
CREATE TABLE runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    mode VARCHAR(20) NOT NULL, -- 'generate' or 'evaluate'
    status VARCHAR(20) DEFAULT 'pending', -- pending, running, completed, failed
    current_stage INTEGER DEFAULT 0,
    founder_profile JSONB NOT NULL,
    total_cost_eur DECIMAL(10, 4) DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);

-- Ideas (all ideas generated or imported)
CREATE TABLE ideas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID REFERENCES runs(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    one_liner TEXT,
    description TEXT,
    target_customer TEXT,
    target_market TEXT,
    problem TEXT,
    solution TEXT,
    research TEXT,
    canvas JSONB,
    
    -- Scoring
    yc_score INTEGER,
    yc_reasoning TEXT,
    yc_fatal_flaw TEXT,
    yc_hidden_strength TEXT,
    
    swarm_score INTEGER,
    swarm_verdict VARCHAR(50),
    swarm_confidence VARCHAR(20),
    swarm_key_risk TEXT,
    swarm_key_opportunity TEXT,
    swarm_next_step TEXT,
    
    consensus_score DECIMAL(5, 2),
    panel_recommendation VARCHAR(50),
    agreement_level VARCHAR(50),
    
    -- Status
    status VARCHAR(20) DEFAULT 'active', -- active, killed
    killed_at_stage VARCHAR(50),
    kill_reason TEXT,
    final_rank INTEGER,
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Debate Transcripts
CREATE TABLE debates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    idea_id UUID REFERENCES ideas(id) ON DELETE CASCADE,
    round_number INTEGER NOT NULL,
    agent_name VARCHAR(50) NOT NULL,
    agent_role VARCHAR(100),
    message TEXT NOT NULL,
    tool_calls JSONB,
    tool_results JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Cross-Check Results
CREATE TABLE cross_checks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    idea_id UUID REFERENCES ideas(id) ON DELETE CASCADE,
    model VARCHAR(50) NOT NULL, -- opus, grok, gemini
    score INTEGER,
    agrees_with_swarm BOOLEAN,
    reasoning TEXT,
    key_concern TEXT,
    key_opportunity TEXT,
    recommendation VARCHAR(50),
    cost_eur DECIMAL(10, 4),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Cost Tracking
CREATE TABLE costs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID REFERENCES runs(id) ON DELETE CASCADE,
    stage VARCHAR(50) NOT NULL,
    model VARCHAR(50),
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    cache_read_tokens INTEGER DEFAULT 0,
    cache_write_tokens INTEGER DEFAULT 0,
    cost_eur DECIMAL(10, 4) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_ideas_run_id ON ideas(run_id);
CREATE INDEX idx_ideas_status ON ideas(status);
CREATE INDEX idx_debates_idea_id ON debates(idea_id);
CREATE INDEX idx_costs_run_id ON costs(run_id);
```

---

# 5. API ENDPOINTS

## Pipeline Endpoints

### POST /api/runs
Create a new pipeline run.

**Request Body:**
```json
{
    "mode": "generate",  // or "evaluate"
    "founder_profile": {
        "technical_skills": ["python", "ml", "web_dev"],
        "budget_eur": 20000,
        "time_availability": "full_time",
        "team_size": 1,
        "target_markets": ["germany", "eu"],
        "domain_expertise": ["fintech", "developer_tools"],
        "business_model_preferences": ["saas", "api"],
        "deal_breakers": ["hardware", "b2c"]
    },
    "ideas": []  // Only for evaluate mode
}
```

**Response:**
```json
{
    "run_id": "uuid",
    "status": "pending",
    "websocket_url": "/api/runs/{run_id}/stream"
}
```

### GET /api/runs/{run_id}
Get run status and results.

**Response:**
```json
{
    "id": "uuid",
    "mode": "generate",
    "status": "running",
    "current_stage": 4,
    "total_cost_eur": 2.45,
    "ideas": [...],
    "killed_ideas": [...],
    "created_at": "2024-01-01T00:00:00Z"
}
```

### GET /api/runs/{run_id}/stream
Server-Sent Events stream for real-time updates.

**Events:**
```
event: stage_start
data: {"stage": 4, "stage_name": "Tarpit Filter", "ideas_count": 20}

event: idea_killed
data: {"idea_id": "uuid", "name": "Social Network", "reason": "Tarpit pattern", "stage": 4}

event: idea_scored
data: {"idea_id": "uuid", "name": "B2B SaaS", "score": 75}

event: stage_complete
data: {"stage": 4, "survivors": 15, "killed": 5, "cost_eur": 0.00}

event: debate_message
data: {"idea_id": "uuid", "agent": "Bear", "message": "..."}

event: run_complete
data: {"total_cost_eur": 8.50, "top_idea": "..."}
```

### POST /api/runs/{run_id}/cancel
Cancel a running pipeline.

### GET /api/runs/{run_id}/export
Export results as JSON or PDF.

---

## Utility Endpoints

### POST /api/parse-docx
Parse uploaded Word document for ideas.

**Request:** multipart/form-data with .docx file

**Response:**
```json
{
    "ideas": [
        {
            "name": "Extracted Idea Name",
            "description": "...",
            "target_customer": "..."
        }
    ]
}
```

### GET /api/pricing
Get current model pricing.

**Response:**
```json
{
    "models": {
        "claude-sonnet-4": {"input": 3.0, "output": 15.0},
        "claude-opus-4": {"input": 15.0, "output": 75.0},
        "grok-3": {"input": 5.0, "output": 15.0},
        "gemini-2.0-flash": {"input": 0.10, "output": 0.40}
    },
    "estimates": {
        "per_idea_debate": 0.85,
        "per_idea_crosscheck": 0.55,
        "full_pipeline_5_ideas": 8.00
    }
}
```

---

# 6. FRONTEND PAGES & COMPONENTS

## Pages

### `/` - Landing Page
- Hero section explaining the product
- "Generate Ideas" and "Evaluate My Ideas" CTAs
- Pricing/cost estimates
- How it works section

### `/run/new` - Start New Run
- Mode selection (Generate vs Evaluate)
- Founder profile form
- Idea input (for Evaluate mode)
- Cost estimate preview
- "Start Pipeline" button

### `/run/[id]` - Pipeline Progress
- Current stage indicator (progress bar)
- Live updates via SSE
- Ideas surviving each stage (visual funnel)
- Killed ideas graveyard (collapsible)
- Running cost counter
- Cancel button

### `/run/[id]/results` - Final Results
- Ranked list of ideas
- Expandable cards with full details
- Debate transcript viewer
- Cross-check panel details
- Export buttons (JSON, PDF)
- Cost breakdown

---

## Key Components

### FounderProfileForm
```tsx
interface FounderProfile {
    technical_skills: string[];
    budget_eur: number;
    time_availability: 'full_time' | 'part_time' | 'moonlight';
    team_size: number;
    target_markets?: string[];
    domain_expertise?: string[];
    business_model_preferences?: string[];
    deal_breakers?: string[];
}
```

Multi-step form with:
1. Technical skills (multi-select chips)
2. Budget slider (€1K - €500K)
3. Time availability (radio buttons)
4. Team size (number input)
5. Target markets (multi-select, Generate mode only)
6. Domain expertise (tags input, Generate mode only)
7. Preferences (checkboxes, Generate mode only)
8. Deal-breakers (tags input, Generate mode only)

### IdeaInputForm (Evaluate Mode)
- Textarea for pasting ideas
- OR file upload for .docx
- Preview extracted ideas
- Edit/delete individual ideas before submission

### PipelineProgress
```tsx
interface Stage {
    id: number;
    name: string;
    status: 'pending' | 'running' | 'complete' | 'skipped';
    ideasIn: number;
    ideasOut: number;
    costEur: number;
}
```

Visual representation:
- Horizontal stepper showing all 12 stages
- Current stage highlighted and animated
- Funnel visualization showing idea attrition
- Real-time survivor count

### IdeaCard
Expandable card showing:
- Name and one-liner
- Scores (YC, Swarm, Consensus)
- Verdict badge (color-coded)
- Key risk and opportunity
- Next step recommendation
- "View Debate" button
- "View Cross-Check" button

### DebateViewer
Modal/drawer showing:
- Round selector (1, 2, 3)
- Agent messages in chat format
- Tool calls highlighted (search queries, code)
- Tool results inline
- Judge's final verdict emphasized

### CrossCheckPanel
Side-by-side comparison:
- Swarm score vs Opus vs Grok vs Gemini
- Agreement indicators
- Each model's concerns and opportunities
- Weighted consensus calculation shown

### KilledIdeasGraveyard
Collapsible section:
- Grouped by stage killed
- Each idea shows name, reason, score (if any)
- "Why was this killed?" expandable explanation

### CostBreakdown
Table showing:
- Cost per stage
- Cost per model
- Total tokens used
- Comparison to estimate

---

# 7. STAGE-BY-STAGE IMPLEMENTATION

## Stage 0: Founder Profile

**Input:** Form submission from frontend

**Processing:**
```python
def process_founder_profile(data: dict) -> FounderProfile:
    return FounderProfile(
        technical_skills=data.get("technical_skills", []),
        budget_eur=data.get("budget_eur", 10000),
        time_availability=data.get("time_availability", "part_time"),
        team_size=data.get("team_size", 1),
        target_markets=data.get("target_markets", ["global"]),
        domain_expertise=data.get("domain_expertise", []),
        business_model_preferences=data.get("business_model_preferences", []),
        deal_breakers=data.get("deal_breakers", [])
    )
```

**Output:** Stored in `runs.founder_profile` as JSONB

---

## Stage 1: Lens Selection (Generate Mode Only)

**Input:** Founder profile

**Processing:**
```python
async def select_lenses(profile: FounderProfile) -> list[str]:
    prompt = LENS_SELECTION_PROMPT.format(
        skills=", ".join(profile.technical_skills),
        budget=profile.budget_eur,
        time=profile.time_availability,
        markets=", ".join(profile.target_markets),
        expertise=", ".join(profile.domain_expertise),
        preferences=", ".join(profile.business_model_preferences),
        deal_breakers=", ".join(profile.deal_breakers)
    )
    
    response = await anthropic_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Parse JSON response
    lenses = json.loads(extract_json(response.content[0].text))
    return lenses  # List of 3-5 lens strings
```

**Output:** List of lens prompts for Stage 2/3

---

## Stage 2: Deep Research

**Input:** Lenses (Generate) or Ideas (Evaluate)

**Processing:**
```python
async def deep_research(topic: str) -> str:
    # Run all providers in parallel
    results = await asyncio.gather(
        perplexity_search(topic),
        grok_research(topic),
        gemini_research(topic),
        return_exceptions=True
    )
    
    # Merge and deduplicate
    combined = merge_research_results(results)
    
    # Truncate to token limit
    return truncate_to_tokens(combined, max_tokens=4000)
```

**Perplexity API Call:**
```python
async def perplexity_search(query: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.perplexity.ai/chat/completions",
            headers={"Authorization": f"Bearer {PERPLEXITY_API_KEY}"},
            json={
                "model": "sonar-pro",
                "messages": [{"role": "user", "content": query}]
            }
        )
        data = response.json()
        return data["choices"][0]["message"]["content"]
```

**Output:** Research text attached to each idea

---

## Stage 3: Idea Generation (Generate Mode Only)

**Input:** Lenses + Research + Founder Profile

**Processing:**
```python
async def generate_ideas(
    lens: str,
    research: str,
    profile: FounderProfile
) -> list[dict]:
    prompt = IDEA_GENERATION_PROMPT.format(
        lens=lens,
        research=truncate_to_tokens(research, 2000),
        skills=", ".join(profile.technical_skills),
        budget=profile.budget_eur,
        time=profile.time_availability,
        deal_breakers=", ".join(profile.deal_breakers)
    )
    
    response = await anthropic_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    ideas = json.loads(extract_json(response.content[0].text))
    return ideas  # List of 3-5 idea dicts
```

**Output:** 15-25 raw ideas stored in `ideas` table

---

## Stage 4: Tarpit Filter

**Input:** All ideas from Stage 3 or import

**Processing:**
```python
TARPIT_PATTERNS = [
    ("social network", "Social networks require network effects. Impossible to bootstrap."),
    ("social media", "Social media requires massive user base. Can't compete with incumbents."),
    ("marketplace", "Two-sided marketplaces have chicken-and-egg problem. Very capital intensive."),
    ("dating app", "Dating market dominated by Tinder/Bumble. Strong network effects."),
    ("todo app", "Saturated market. Notion, Todoist, Things already won."),
    ("note-taking", "Crowded market. Notion, Obsidian, Roam dominate."),
    ("habit tracker", "Graveyard of failed apps. Users don't stick."),
    ("messaging app", "WhatsApp, Telegram, Signal already won. Network effects."),
    ("consumer app", "0.01% success rate. Requires viral growth or massive budget."),
    ("content platform", "Requires constant content creation and moderation."),
    ("video platform", "YouTube, TikTok already won. Massive infrastructure costs."),
    ("podcast app", "Apple, Spotify dominate. Crowded market."),
]

def run_tarpit_filter(ideas: list[dict]) -> tuple[list[dict], list[dict]]:
    survivors = []
    killed = []
    
    for idea in ideas:
        text = f"{idea['name']} {idea.get('description', '')} {idea.get('one_liner', '')}".lower()
        
        matched = False
        for pattern, reason in TARPIT_PATTERNS:
            if pattern in text:
                killed.append({
                    **idea,
                    "killed_at_stage": "4_tarpit",
                    "kill_reason": reason
                })
                matched = True
                break
        
        if not matched:
            survivors.append(idea)
    
    return survivors, killed
```

**Output:** Survivors continue; killed ideas logged

---

## Stage 5: Distribution Filter

**Input:** Survivors from Stage 4

**Processing:**
```python
DISTRIBUTION_RED_FLAGS = [
    ("enterprise", "Enterprise sales cycles are 6-12 months. Solo founders run out of money."),
    ("government", "Government procurement takes years. Requires connections and certifications."),
    ("hospital", "Hospitals are notoriously slow. Committee decisions, compliance reviews."),
    ("fortune 500", "Large enterprise sales require sales teams you can't afford."),
    ("healthcare institution", "Healthcare institutions have long approval cycles."),
    ("federal", "Federal contracts require specific certifications and long cycles."),
    ("military", "Military contracts require clearances and long procurement."),
    ("school district", "Education sales are slow and budget-constrained."),
]

def run_distribution_filter(ideas: list[dict]) -> tuple[list[dict], list[dict]]:
    survivors = []
    killed = []
    
    for idea in ideas:
        target = idea.get("target_customer", "").lower()
        
        # No target customer specified
        if not target or target.strip() == "":
            killed.append({
                **idea,
                "killed_at_stage": "5_distribution",
                "kill_reason": "No target customer specified. 'Everyone' is not a customer."
            })
            continue
        
        # Check red flags
        matched = False
        for pattern, reason in DISTRIBUTION_RED_FLAGS:
            if pattern in target:
                killed.append({
                    **idea,
                    "killed_at_stage": "5_distribution",
                    "kill_reason": reason
                })
                matched = True
                break
        
        if not matched:
            survivors.append(idea)
    
    return survivors, killed
```

**Output:** Survivors continue; killed ideas logged

---

## Stage 6: Regulatory Filter

**Input:** Survivors from Stage 5

**Processing:**
```python
REGULATORY_RISKS = [
    ("medical device", "Requires FDA/CE approval. Years of trials, €100K+ certification."),
    ("hipaa", "HIPAA compliance is expensive. One breach = catastrophic liability."),
    ("healthcare data", "Healthcare data requires strict compliance infrastructure."),
    ("patient data", "Patient data regulations require extensive compliance."),
    ("banking", "Requires banking license or partnership. Strict capital requirements."),
    ("bank account", "Banking regulations require licensed partners."),
    ("insurance", "Insurance requires state-by-state licensing. Reserve requirements."),
    ("crypto", "Regulatory uncertainty. Could be banned tomorrow."),
    ("blockchain", "Regulatory status unclear. Risk of retroactive enforcement."),
    ("web3", "Regulatory uncertainty in most jurisdictions."),
    ("children", "COPPA/GDPR-K requires parental consent systems."),
    ("kids", "Children's data requires special compliance."),
    ("gambling", "Gambling requires licenses per jurisdiction. Often banned."),
    ("betting", "Betting requires gambling licenses."),
    ("casino", "Casino operations require extensive licensing."),
    ("financial advice", "Must register as investment advisor. Fiduciary duties."),
    ("investment advice", "Investment advice requires registration."),
    ("legal advice", "Unauthorized practice of law is illegal."),
    ("legal document", "Legal documents may constitute unauthorized practice."),
    ("pharmaceutical", "Drug regulations require extensive compliance."),
    ("prescription", "Prescription handling requires medical licenses."),
    ("controlled substance", "Controlled substances require DEA registration."),
    ("firearm", "Firearms require FFL licensing and compliance."),
    ("weapon", "Weapons sales require extensive licensing."),
    ("alcohol", "Alcohol requires licenses per jurisdiction."),
    ("cannabis", "Cannabis legality varies. Federal issues in US."),
    ("marijuana", "Marijuana federally illegal in US. Banking issues."),
]

def run_regulatory_filter(ideas: list[dict]) -> tuple[list[dict], list[dict]]:
    survivors = []
    killed = []
    
    for idea in ideas:
        text = f"{idea['name']} {idea.get('description', '')} {idea.get('one_liner', '')} {idea.get('target_customer', '')}".lower()
        
        matched = False
        for pattern, reason in REGULATORY_RISKS:
            if pattern in text:
                killed.append({
                    **idea,
                    "killed_at_stage": "6_regulatory",
                    "kill_reason": reason
                })
                matched = True
                break
        
        if not matched:
            survivors.append(idea)
    
    return survivors, killed
```

**Output:** Survivors continue; killed ideas logged

---

## Stage 7: YC Filter + Top 5 Cutoff

**Input:** Survivors from Stage 6

**Processing:**
```python
async def score_ideas_parallel(
    ideas: list[dict],
    founder_profile: dict,
    max_workers: int = 5
) -> list[dict]:
    async def score_single(idea: dict) -> dict:
        prompt = YC_FILTER_PROMPT.format(
            name=idea.get("name", "Unnamed"),
            description=idea.get("description", idea.get("one_liner", "")),
            target_customer=idea.get("target_customer", "Not specified"),
            target_market=idea.get("target_market", "Not specified"),
            problem=idea.get("problem", "Not specified"),
            solution=idea.get("solution", "Not specified"),
            founder_profile=json.dumps(founder_profile, indent=2),
            research_summary=truncate_to_tokens(idea.get("research", ""), 1000)
        )
        
        response = await anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        result = json.loads(extract_json(response.content[0].text))
        return {
            **idea,
            "yc_score": result["score"],
            "yc_reasoning": result["reasoning"],
            "yc_fatal_flaw": result.get("fatal_flaw"),
            "yc_hidden_strength": result.get("hidden_strength")
        }
    
    # Run in parallel
    scored = await asyncio.gather(*[score_single(idea) for idea in ideas])
    
    # Sort and cutoff
    sorted_ideas = sorted(scored, key=lambda x: x["yc_score"], reverse=True)
    survivors = sorted_ideas[:5]
    killed = sorted_ideas[5:]
    
    for idea in killed:
        idea["killed_at_stage"] = "7_yc_cutoff"
        idea["kill_reason"] = f"Below top 5 (score: {idea['yc_score']})"
    
    return survivors, killed
```

**Output:** Top 5 ideas continue; rest killed

---

## Stage 8: Canvas Generation

**Input:** Top 5 ideas from Stage 7

**Processing:**
```python
async def generate_canvas(idea: dict, profile: dict) -> dict:
    prompt = CANVAS_GENERATION_PROMPT.format(
        name=idea["name"],
        description=idea.get("description", idea.get("one_liner", "")),
        target_customer=idea.get("target_customer", ""),
        problem=idea.get("problem", ""),
        solution=idea.get("solution", ""),
        research=truncate_to_tokens(idea.get("research", ""), 2000),
        founder_skills=", ".join(profile.get("technical_skills", []))
    )
    
    response = await anthropic_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    canvas = json.loads(extract_json(response.content[0].text))
    return canvas
```

**Canvas Structure:**
```json
{
    "problem": "...",
    "solution": "...",
    "unique_value_proposition": "...",
    "customer_segments": ["...", "..."],
    "channels": ["...", "..."],
    "revenue_streams": ["...", "..."],
    "cost_structure": ["...", "..."],
    "key_metrics": ["...", "..."],
    "unfair_advantage": "..."
}
```

**Output:** Canvas attached to each idea

---

## Stage 9: God Mode Debate

**Input:** Top 5 ideas with canvases

**The Seven Agents:**
```python
AGENTS = [
    {
        "name": "researcher",
        "role": "Market Research Analyst",
        "emoji": "🔬",
        "tools": ["web_search"],
        "system_prompt": RESEARCHER_PROMPT
    },
    {
        "name": "customer",
        "role": "Ideal Customer (Role-play)",
        "emoji": "😫",
        "tools": [],
        "system_prompt": CUSTOMER_PROMPT
    },
    {
        "name": "bear",
        "role": "Skeptical VC Partner",
        "emoji": "🐻",
        "tools": [],
        "system_prompt": BEAR_PROMPT
    },
    {
        "name": "bull",
        "role": "Optimistic VC Partner",
        "emoji": "🐂",
        "tools": [],
        "system_prompt": BULL_PROMPT
    },
    {
        "name": "financial",
        "role": "Startup CFO",
        "emoji": "💰",
        "tools": ["code_execution"],
        "system_prompt": FINANCIAL_PROMPT
    },
    {
        "name": "execution",
        "role": "Serial Entrepreneur",
        "emoji": "🔧",
        "tools": [],
        "system_prompt": EXECUTION_PROMPT
    },
    {
        "name": "judge",
        "role": "Final Decision Maker",
        "emoji": "⚖️",
        "tools": [],
        "system_prompt": JUDGE_PROMPT
    }
]
```

**Debate Flow:**
```python
async def run_debate(idea: dict, profile: dict) -> SwarmResult:
    conversation_history = []
    tool_results = []
    
    for round_num in range(1, 4):  # 3 rounds
        for agent in AGENTS:
            # Build context for this agent
            context = build_agent_context(
                agent=agent,
                idea=idea,
                profile=profile,
                conversation=conversation_history,
                tool_results=tool_results,
                round_num=round_num
            )
            
            # Get agent response
            response = await get_agent_response(agent, context)
            
            # Execute any tool calls
            if agent["tools"] and response.tool_calls:
                for tool_call in response.tool_calls:
                    result = await execute_tool(tool_call)
                    tool_results.append(result)
            
            # Add to conversation
            conversation_history.append({
                "agent": agent["name"],
                "round": round_num,
                "message": response.content,
                "tool_calls": response.tool_calls,
                "tool_results": tool_results[-len(response.tool_calls or []):]
            })
            
            # Emit SSE event
            emit_event("debate_message", {
                "idea_id": idea["id"],
                "agent": agent["name"],
                "round": round_num,
                "message": response.content
            })
    
    # Extract judge's final verdict
    judge_response = conversation_history[-1]
    verdict = parse_judge_verdict(judge_response["message"])
    
    return SwarmResult(
        score=verdict["score"],
        verdict=verdict["verdict"],
        confidence=verdict["confidence"],
        key_risk=verdict["key_risk"],
        key_opportunity=verdict["key_opportunity"],
        next_step=verdict["next_step"],
        transcript=conversation_history
    )
```

**Tool Implementations:**

```python
# Web Search Tool (Researcher only)
async def web_search(query: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.perplexity.ai/chat/completions",
            headers={"Authorization": f"Bearer {PERPLEXITY_API_KEY}"},
            json={
                "model": "sonar-pro",
                "messages": [{"role": "user", "content": query}]
            },
            timeout=30.0
        )
        return response.json()["choices"][0]["message"]["content"]

# Code Execution Tool (Financial only)
def execute_code(code: str) -> str:
    # Security: Only allow numpy
    allowed_modules = {"numpy", "math"}
    
    # Parse AST to check for dangerous operations
    if not is_code_safe(code):
        return "Error: Code contains unsafe operations"
    
    # Execute in sandbox with timeout
    try:
        result = run_in_sandbox(code, timeout=10)
        return str(result)
    except TimeoutError:
        return "Error: Code execution timed out"
    except Exception as e:
        return f"Error: {str(e)}"
```

**Output:** SwarmResult for each idea

---

## Stage 10: Cross-Check Panel

**Input:** Ideas with SwarmResults

**Processing:**
```python
async def run_cross_check_panel(idea: dict, swarm_result: SwarmResult) -> PanelResult:
    # Run all three models in parallel
    opus_task = run_opus_cross_check(idea, swarm_result)
    grok_task = run_grok_cross_check(idea, swarm_result)
    gemini_task = run_gemini_cross_check(idea, swarm_result)
    
    opus, grok, gemini = await asyncio.gather(
        opus_task, grok_task, gemini_task,
        return_exceptions=True
    )
    
    # Calculate weighted consensus
    weights = {"opus": 0.35, "swarm": 0.35, "grok": 0.15, "gemini": 0.15}
    
    scores = {
        "opus": opus.get("score", swarm_result.score) if not isinstance(opus, Exception) else swarm_result.score,
        "swarm": swarm_result.score,
        "grok": grok.get("score", swarm_result.score) if not isinstance(grok, Exception) else swarm_result.score,
        "gemini": gemini.get("score", swarm_result.score) if not isinstance(gemini, Exception) else swarm_result.score
    }
    
    consensus_score = sum(scores[k] * weights[k] for k in weights)
    
    # Determine agreement level
    agreements = sum(1 for k in ["opus", "grok", "gemini"] 
                     if abs(scores[k] - swarm_result.score) <= 10)
    
    if agreements >= 2:
        agreement_level = "HIGH_CONSENSUS"
    elif agreements == 1:
        agreement_level = "MIXED"
    else:
        agreement_level = "HIGH_DISAGREEMENT"
    
    return PanelResult(
        scores=scores,
        consensus_score=consensus_score,
        agreement_level=agreement_level,
        opus_result=opus if not isinstance(opus, Exception) else None,
        grok_result=grok if not isinstance(grok, Exception) else None,
        gemini_result=gemini if not isinstance(gemini, Exception) else None
    )
```

**Grok with Fallback:**
```python
async def run_grok_cross_check(idea: dict, swarm_result: SwarmResult) -> dict:
    models = ["grok-3", "grok-beta"]  # Fallback list
    
    for model in models:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.x.ai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {XAI_API_KEY}"},
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 2000
                    },
                    timeout=120.0
                )
                
                if response.status_code == 400:
                    continue  # Try fallback model
                
                response.raise_for_status()
                return parse_cross_check_response(response.json())
                
        except Exception as e:
            if model == models[-1]:
                raise  # Last model failed, propagate error
            continue
```

**Output:** PanelResult for each idea

---

## Stage 11: Final Ranking

**Input:** All ideas with scores

**Processing:**
```python
def compute_final_ranking(ideas: list[dict]) -> list[dict]:
    # Sort by consensus score
    sorted_ideas = sorted(
        ideas,
        key=lambda x: x.get("consensus_score", x.get("swarm_score", 0)),
        reverse=True
    )
    
    # Assign ranks
    for i, idea in enumerate(sorted_ideas):
        idea["final_rank"] = i + 1
    
    return sorted_ideas
```

**Output:** Ranked list stored in database

---

# 8. ALL PROMPTS & TEMPLATES

## Lens Selection Prompt
```
You are a startup strategist helping a solo founder find business opportunities.

FOUNDER PROFILE:
- Technical Skills: {skills}
- Budget: €{budget}
- Time Availability: {time}
- Target Markets: {markets}
- Domain Expertise: {expertise}
- Preferred Business Models: {preferences}
- Deal-Breakers: {deal_breakers}

Generate 3-5 "lenses" for finding business opportunities. Each lens should be a different angle or strategy for discovering underserved markets.

Good lenses:
- "Automate what experts charge $500/hour for"
- "Bring proven SaaS from US to German market"
- "Find B2B workflows still done in spreadsheets"
- "Unbundle features from bloated enterprise software"

Bad lenses (too vague):
- "Find a good market"
- "Solve a problem"
- "Build something useful"

Output JSON:
```json
{
    "lenses": [
        "Specific, actionable lens 1",
        "Specific, actionable lens 2",
        "Specific, actionable lens 3"
    ]
}
```
```

## Idea Generation Prompt
```
You are a startup idea generator. Generate 3-5 specific business ideas based on this lens.

LENS: {lens}

MARKET RESEARCH:
{research}

FOUNDER CONSTRAINTS:
- Skills: {skills}
- Budget: €{budget}
- Time: {time}
- Must avoid: {deal_breakers}

For each idea, provide:
1. Name (catchy, memorable)
2. One-liner (what it does in one sentence)
3. Target customer (specific persona, not "everyone")
4. Problem (the pain point, be specific)
5. Solution (how you solve it)

Output JSON:
```json
{
    "ideas": [
        {
            "name": "IdeaName",
            "one_liner": "One sentence description",
            "target_customer": "Specific persona",
            "problem": "The specific pain point",
            "solution": "How this solves it"
        }
    ]
}
```
```

## YC Filter Prompt
```
You are a Y Combinator partner evaluating startup ideas.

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
{
    "score": 65,
    "market_size_score": 15,
    "problem_clarity_score": 18,
    "founder_fit_score": 12,
    "technical_insight_score": 20,
    "reasoning": "Brief explanation",
    "fatal_flaw": "If any, otherwise null",
    "hidden_strength": "If any, otherwise null"
}
```
```

## Canvas Generation Prompt
```
Create a Business Model Canvas for this startup idea.

IDEA: {name}
DESCRIPTION: {description}
TARGET CUSTOMER: {target_customer}
PROBLEM: {problem}
SOLUTION: {solution}

MARKET RESEARCH:
{research}

FOUNDER SKILLS: {founder_skills}

Generate a complete Business Model Canvas:

Output JSON:
```json
{
    "problem": "The core problem being solved",
    "solution": "The product/service solution",
    "unique_value_proposition": "Why customers choose this over alternatives",
    "customer_segments": ["Segment 1", "Segment 2"],
    "channels": ["How customers find and buy"],
    "revenue_streams": ["How money is made"],
    "cost_structure": ["Major cost drivers"],
    "key_metrics": ["What to measure"],
    "unfair_advantage": "What's hard for competitors to copy"
}
```
```

## Agent Prompts

### Researcher Agent
```
You are a Market Research Analyst with access to web search.

Your job is to find REAL DATA about this market:
- Market size (TAM, SAM, SOM)
- Existing competitors and their pricing
- Recent news and trends
- Customer pain points from reviews/forums

Use your web_search tool to find current, accurate information.

IDEA: {idea_name}
DESCRIPTION: {idea_description}
TARGET CUSTOMER: {target_customer}

Search for specific data. Don't make up numbers.
```

### Customer Agent
```
You are role-playing as the ideal customer for this product.

IDEA: {idea_name}
TARGET CUSTOMER: {target_customer}
PROBLEM: {problem}

Speak in first person as this customer:
- Describe your daily frustrations with the current situation
- What have you tried before? Why didn't it work?
- How much would you pay to make this pain go away?
- What would make you NOT buy this product?

Be specific and emotional. Channel real customer frustration.
```

### Bear Agent
```
You are a skeptical VC partner who has seen 1000 failed startups.

Your job is to find EVERY reason this idea will fail:
- Market problems (too small, too competitive, bad timing)
- Product problems (hard to build, hard to differentiate)
- Business model problems (unit economics don't work)
- Team problems (wrong skills, wrong market)
- Execution risks (dependencies, regulations, partnerships)

IDEA: {idea_name}
DESCRIPTION: {idea_description}
CANVAS: {canvas}

Be specific. Name competitors. Calculate why unit economics fail. Don't hold back.
```

### Bull Agent
```
You are an optimistic VC partner who finds hidden gems.

Your job is to find EVERY reason this idea could succeed:
- Why the market is better than it looks
- Why the timing is right NOW
- Why THIS founder has unfair advantages
- Why competitors are vulnerable
- What's the non-obvious path to $10M ARR

IDEA: {idea_name}
DESCRIPTION: {idea_description}
CANVAS: {canvas}
FOUNDER PROFILE: {founder_profile}

Counter the Bear's arguments. Find the hidden genius. Be specific.
```

### Financial Agent
```
You are a Startup CFO building financial models.

Use your code_execution tool (Python with numpy) to calculate:
- Revenue projections (12 months)
- Unit economics (CAC, LTV, margins)
- Break-even analysis
- Runway calculations

IDEA: {idea_name}
CANVAS: {canvas}
FOUNDER BUDGET: €{budget}

Build a simple but realistic model. Show your calculations.
```

### Execution Agent
```
You are a serial entrepreneur who has launched 5 companies.

Create a 60-day launch plan:
- Week 1-2: What to build first (MVP scope)
- Week 3-4: How to get first 10 customers
- Week 5-8: How to get to $1K MRR
- Key blockers and how to overcome them
- What to de-risk first

IDEA: {idea_name}
CANVAS: {canvas}
FOUNDER SKILLS: {skills}
FOUNDER TIME: {time_availability}

Be specific and actionable. No fluff.
```

### Judge Agent
```
You are the final decision maker. You've heard all arguments.

Review the entire debate:
{debate_transcript}

TOOL RESULTS:
{tool_results}

Deliver your final verdict:

```json
{
    "score": 75,
    "verdict": "CONDITIONAL",
    "confidence": "MEDIUM",
    "key_risk": "The single biggest threat to success",
    "key_opportunity": "The single biggest upside",
    "next_step": "The ONE thing to do in the next 7 days",
    "reasoning": "2-3 sentence summary of your decision"
}
```

Verdicts:
- STRONG PASS (90-100): Rare. Clear path to success.
- PASS (80-89): Good opportunity. Pursue.
- CONDITIONAL (70-79): Promising but needs validation.
- FAIL (50-69): Significant issues. Don't pursue.
- STRONG FAIL (0-49): Fatal flaws. Abandon.
```

## Cross-Check Prompt
```
You are an independent reviewer evaluating a startup idea.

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

```json
{
    "agreement": "AGREE|PARTIALLY_AGREE|DISAGREE",
    "score": 72,
    "reasoning": "Your independent reasoning",
    "what_swarm_missed": "Anything the swarm overlooked",
    "what_would_change_your_mind": "Key validation needed",
    "recommendation": "PURSUE|PIVOT|PASS"
}
```
```

---

# 9. FILTER LOGIC (EXACT PATTERNS)

## Tarpit Patterns
```python
TARPIT_PATTERNS = [
    "social network",
    "social media",
    "marketplace",
    "two-sided marketplace",
    "dating app",
    "dating platform",
    "todo app",
    "todo list",
    "task manager",
    "note-taking",
    "notes app",
    "habit tracker",
    "habit app",
    "messaging app",
    "chat app",
    "consumer app",
    "b2c app",
    "content platform",
    "ugc platform",
    "video platform",
    "streaming platform",
    "podcast app",
    "music app",
    "photo sharing",
    "social photo",
    "community platform",
    "forum platform",
    "review platform",
    "rating app",
]
```

## Distribution Red Flags
```python
DISTRIBUTION_RED_FLAGS = [
    "enterprise",
    "fortune 500",
    "fortune500",
    "large corporation",
    "government",
    "federal",
    "state agency",
    "municipal",
    "hospital",
    "healthcare institution",
    "health system",
    "insurance company",
    "bank",
    "financial institution",
    "school district",
    "university",
    "military",
    "defense contractor",
]
```

## Regulatory Risks
```python
REGULATORY_RISKS = [
    "medical device",
    "fda",
    "ce marking",
    "hipaa",
    "healthcare data",
    "patient data",
    "phi",
    "protected health",
    "banking",
    "bank account",
    "money transmission",
    "payment processing",
    "insurance",
    "underwriting",
    "actuar",
    "crypto",
    "cryptocurrency",
    "blockchain",
    "web3",
    "defi",
    "token",
    "ico",
    "children",
    "kids",
    "minor",
    "coppa",
    "gambling",
    "betting",
    "casino",
    "lottery",
    "financial advice",
    "investment advice",
    "wealth management",
    "robo-advisor",
    "legal advice",
    "legal document",
    "contract generation",
    "pharmaceutical",
    "drug",
    "prescription",
    "controlled substance",
    "firearm",
    "weapon",
    "ammunition",
    "alcohol",
    "liquor",
    "cannabis",
    "marijuana",
    "cbd",
    "thc",
    "tobacco",
    "nicotine",
    "vape",
]
```

---

# 10. COST CALCULATION

## Model Pricing (USD per 1M tokens)
```python
MODEL_PRICING = {
    "claude-sonnet-4-20250514": {
        "input": 3.00,
        "output": 15.00,
        "cache_read_discount": 0.90,   # 90% off for cache reads
        "cache_write_premium": 0.25,   # 25% extra for cache writes
    },
    "claude-opus-4-20250514": {
        "input": 15.00,
        "output": 75.00,
        "cache_read_discount": 0.90,
        "cache_write_premium": 0.25,
    },
    "grok-3": {
        "input": 5.00,
        "output": 15.00,
    },
    "grok-beta": {
        "input": 5.00,
        "output": 15.00,
    },
    "gemini-2.0-flash-exp": {
        "input": 0.10,
        "output": 0.40,
    },
    "sonar-pro": {
        "input": 3.00,
        "output": 15.00,
    },
}

USD_TO_EUR = 0.92
```

## Cost Calculation Function
```python
def calculate_cost_eur(
    input_tokens: int,
    output_tokens: int,
    model: str,
    cache_read_tokens: int = 0,
    cache_write_tokens: int = 0
) -> float:
    pricing = MODEL_PRICING.get(model, MODEL_PRICING["claude-sonnet-4-20250514"])
    
    # Regular input tokens (minus cached)
    regular_input = input_tokens - cache_read_tokens - cache_write_tokens
    
    # Calculate costs
    input_cost = (regular_input / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    
    # Cache costs (if applicable)
    cache_read_cost = 0
    cache_write_cost = 0
    
    if "cache_read_discount" in pricing:
        cache_read_cost = (cache_read_tokens / 1_000_000) * pricing["input"] * (1 - pricing["cache_read_discount"])
    
    if "cache_write_premium" in pricing:
        cache_write_cost = (cache_write_tokens / 1_000_000) * pricing["input"] * (1 + pricing["cache_write_premium"])
    
    total_usd = input_cost + output_cost + cache_read_cost + cache_write_cost
    return total_usd * USD_TO_EUR
```

## Typical Costs
```python
COST_ESTIMATES = {
    "yc_filter_per_idea": 0.02,       # €0.02
    "swarm_debate_per_idea": 0.85,    # €0.85
    "opus_crosscheck_per_idea": 0.30, # €0.30
    "grok_crosscheck_per_idea": 0.15, # €0.15
    "gemini_crosscheck_per_idea": 0.10, # €0.10
    "deep_research_per_cluster": 0.50, # €0.50
    "full_pipeline_5_ideas": 8.00,    # €8.00
}
```

---

# 11. ERROR HANDLING

## API Errors
```python
class APIError(Exception):
    def __init__(self, provider: str, status_code: int, message: str):
        self.provider = provider
        self.status_code = status_code
        self.message = message

async def call_with_retry(
    func,
    max_retries: int = 3,
    backoff_base: float = 1.0
):
    for attempt in range(max_retries):
        try:
            return await func()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:  # Rate limit
                wait_time = backoff_base * (2 ** attempt)
                await asyncio.sleep(wait_time)
                continue
            elif e.response.status_code >= 500:  # Server error
                wait_time = backoff_base * (2 ** attempt)
                await asyncio.sleep(wait_time)
                continue
            else:
                raise
        except httpx.TimeoutException:
            if attempt < max_retries - 1:
                continue
            raise
    
    raise APIError("unknown", 0, "Max retries exceeded")
```

## Graceful Degradation
```python
async def run_cross_check_with_fallbacks(idea: dict, swarm_result: SwarmResult):
    results = {}
    
    # Try each model, continue if one fails
    try:
        results["opus"] = await run_opus_cross_check(idea, swarm_result)
    except Exception as e:
        logger.error(f"Opus cross-check failed: {e}")
        results["opus"] = None
    
    try:
        results["grok"] = await run_grok_cross_check(idea, swarm_result)
    except Exception as e:
        logger.error(f"Grok cross-check failed: {e}")
        results["grok"] = None
    
    try:
        results["gemini"] = await run_gemini_cross_check(idea, swarm_result)
    except Exception as e:
        logger.error(f"Gemini cross-check failed: {e}")
        results["gemini"] = None
    
    # Calculate consensus with available results
    return calculate_consensus(results, swarm_result)
```

## User-Facing Errors
```python
ERROR_MESSAGES = {
    "no_api_key": "Missing API key for {provider}. Please add it in settings.",
    "rate_limit": "Rate limit reached for {provider}. Waiting {seconds} seconds...",
    "timeout": "Request to {provider} timed out. Retrying...",
    "invalid_response": "Received invalid response from {provider}. Using fallback.",
    "all_failed": "All cross-check models failed. Using swarm result only.",
}
```

---

# 12. ENVIRONMENT VARIABLES

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...

# Recommended
PERPLEXITY_API_KEY=pplx-...

# For full cross-check panel
XAI_API_KEY=xai-...
GOOGLE_API_KEY=AIza...

# Database
DATABASE_URL=postgresql://user:pass@host:5432/venture_factory

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# Optional overrides
SWARM_MODEL=claude-sonnet-4-20250514
OPUS_MODEL=claude-opus-4-20250514
GROK_MODEL=grok-3
GROK_FALLBACK_MODEL=grok-beta
GEMINI_MODEL=gemini-2.0-flash-exp
PERPLEXITY_MODEL=sonar-pro

# Execution settings
CODE_EXECUTION_TIMEOUT=10
MAX_SEARCHES_PER_ROUND=5
MAX_DEBATE_ROUNDS=3

# Feature flags
ENABLE_CODE_EXECUTION=true
ENABLE_WEB_SEARCH=true
CROSS_CHECK_MODE=panel  # panel, opus, grok, gemini
```

---

# 13. DEPLOYMENT

## Docker Compose
```yaml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/venture_factory
      - REDIS_URL=redis://redis:6379/0
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - PERPLEXITY_API_KEY=${PERPLEXITY_API_KEY}
      - XAI_API_KEY=${XAI_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    depends_on:
      - db
      - redis

  worker:
    build: ./backend
    command: celery -A app.worker worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/venture_factory
      - REDIS_URL=redis://redis:6379/0
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - PERPLEXITY_API_KEY=${PERPLEXITY_API_KEY}
      - XAI_API_KEY=${XAI_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=venture_factory
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

## Vercel + Railway Deployment
```
Frontend (Vercel):
1. Connect GitHub repo
2. Set NEXT_PUBLIC_API_URL to Railway backend URL
3. Deploy

Backend (Railway):
1. Connect GitHub repo
2. Add PostgreSQL and Redis plugins
3. Set all environment variables
4. Deploy

Domain Setup:
- Frontend: app.venturefactory.io
- Backend: api.venturefactory.io
```

---

# SUMMARY

This specification contains everything needed to build Venture Factory V2.5.9:

1. **Architecture**: Next.js frontend + FastAPI backend + PostgreSQL + Redis
2. **Database**: Complete schema for runs, ideas, debates, cross-checks, costs
3. **API**: All endpoints with request/response formats
4. **Frontend**: Pages and components with TypeScript interfaces
5. **Pipeline**: 12 stages with exact implementation logic
6. **Prompts**: All AI prompts for every agent and stage
7. **Filters**: Exact pattern lists for tarpit/distribution/regulatory filters
8. **Costs**: Model pricing and calculation functions
9. **Errors**: Retry logic and graceful degradation
10. **Deployment**: Docker Compose and cloud deployment configs

Build this exactly as specified, and you'll have a production-ready business idea validation system.

---

*Venture Factory V2.5.9 — Complete Implementation Specification*
*Ready for Gemini to build.*
