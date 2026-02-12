"""
Venture Factory V2.6.1 — Streamlit Application
==============================================

V2.6.1 FIXES (from Grok + Gemini review):
- Fix #1: Curly brace crash — escape {} in user input
- Fix #2: Empty ideas fallback — multi-strategy parsing
- Fix #5: Rate limit protection — semaphores + backoff
- Fix #6: YC Partner failure — retry + model fallback
- Fix #7: Risk aggregation — 2+ HIGH = CRITICAL
- Fix #8: Fallback parsing — split by delimiters
- Fix #9: Auto mode override — user can override AI suggestion

V2.6.0 FEATURES:
- Smart input parsing (paste plain text, AI extracts ideas)
- Multi-model deep research (Perplexity + Grok + Gemini) — always runs
- AI-based risk evaluation (no binary kills)
- Multi-agent YC panel (3 partners debate)
- Multi-model debate swarm (each agent uses best model)

Run with: streamlit run app.py
"""

import streamlit as st
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Optional

# Page config
st.set_page_config(
    page_title="Venture Factory V2.6.1",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTS
# ═══════════════════════════════════════════════════════════════════════════════

try:
    from src.config import (
        logger, calculate_cost_eur,
        TARPIT_PATTERNS, DISTRIBUTION_FLAGS, REGULATORY_FLAGS,
    )
    from src.evaluators import (
        parse_ideas_from_text,
        assess_input_quality,
        run_deep_research_parallel,
        evaluate_all_risks,
        run_yc_panel_parallel,
    )
    from src.agents.swarm import (
        run_swarm, GodModeSwarm, SwarmResult,
        run_cross_check,
        LANGCHAIN_AVAILABLE,
    )
    MODULES_AVAILABLE = True
except ImportError as e:
    MODULES_AVAILABLE = False
    IMPORT_ERROR = str(e)
    logger = None

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════════════════════

def init_session_state():
    defaults = {
        # V2.6.0: No mode — system decides
        "founder_profile": None,
        "founder_profile_complete": False,
        
        # Input
        "raw_input": "",
        "ideas": [],
        
        # Quality assessment
        "input_assessment": None,
        "processing_decision": None,
        
        # Research (V2.6.0: always runs)
        "research_complete": False,
        
        # Risk evaluation (V2.6.0: AI-based, not binary)
        "risk_assessments": {},
        
        # YC Panel (V2.6.0: multi-agent)
        "yc_panel_results": {},
        
        # Pipeline
        "current_stage": 0,
        "post_risk_ideas": [],
        "post_yc_ideas": [],
        
        # Results
        "swarm_results": {},
        "cross_check_results": {},
        "killed_ideas": [],
        
        # Cost tracking
        "total_cost_eur": 0.0,
        "cost_breakdown": {},
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 0: FOUNDER PROFILE
# ═══════════════════════════════════════════════════════════════════════════════

def render_founder_profile():
    st.header("👤 Stage 0: Founder Profile")
    st.info("Tell us about yourself so we can evaluate founder-market fit.")
    
    with st.form("founder_profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Name", placeholder="Your name")
            skills = st.text_area(
                "Technical Skills",
                placeholder="e.g., Python, ML, Cloud, React..."
            )
            domain = st.text_area(
                "Domain Expertise",
                placeholder="e.g., 10 years in fintech, former banker..."
            )
        
        with col2:
            capital = st.selectbox(
                "Available Capital",
                ["€0-1K (Bootstrapping)", "€1K-10K (Seed)", "€10K-50K (Pre-seed)", "€50K+ (Funded)"]
            )
            time_commitment = st.selectbox(
                "Time Commitment",
                ["Side project (5-10 hrs/week)", "Part-time (20-30 hrs/week)", "Full-time (40+ hrs/week)"]
            )
            risk_tolerance = st.selectbox(
                "Risk Tolerance",
                ["Conservative", "Moderate", "Aggressive"]
            )
        
        submitted = st.form_submit_button("Save Profile", type="primary", use_container_width=True)
        
        if submitted:
            st.session_state.founder_profile = {
                "name": name,
                "skills": skills,
                "domain_expertise": domain,
                "capital": capital,
                "time_commitment": time_commitment,
                "risk_tolerance": risk_tolerance,
            }
            st.session_state.founder_profile_complete = True
            st.session_state.current_stage = 1
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 1: SMART INPUT (V2.6.0 — AI Parses Any Format)
# ═══════════════════════════════════════════════════════════════════════════════

def render_smart_input():
    st.header("💡 Stage 1: Your Ideas")
    st.info("**V2.6.1:** Paste your ideas in ANY format. AI will extract and structure them.")
    
    input_method = st.radio(
        "Input method:",
        ["Paste Text", "Upload Word Doc"],
        horizontal=True
    )
    
    raw_text = ""
    
    if input_method == "Paste Text":
        raw_text = st.text_area(
            "Paste your ideas here",
            height=300,
            placeholder="""Examples of what you can paste:

1. Just descriptions:
"An app that helps restaurants manage inventory using AI"
"Tool for freelancers to track time and invoice clients"

2. Multiple ideas separated by lines:
Idea 1: AI-powered recipe generator for home cooks
Idea 2: B2B platform for construction equipment rentals

3. Structured JSON (if you have it):
[{"name": "RecipeAI", "description": "..."}]

The AI will extract and structure everything automatically!"""
        )
    
    elif input_method == "Upload Word Doc" and DOCX_AVAILABLE:
        uploaded_file = st.file_uploader("Upload .docx file", type=["docx"])
        if uploaded_file:
            doc = Document(uploaded_file)
            raw_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
            st.text_area("Extracted text:", raw_text, height=200, disabled=True)
    
    if st.button("Parse & Continue", type="primary", use_container_width=True):
        if not raw_text.strip():
            st.error("Please enter some ideas first!")
            return
        
        with st.spinner("🤖 AI is parsing your ideas..."):
            ideas, parse_cost = parse_ideas_from_text(raw_text)
            st.session_state.cost_breakdown["parsing"] = parse_cost
            st.session_state.total_cost_eur += parse_cost
        
        if not ideas:
            st.error("Could not extract any ideas. Please try rephrasing.")
            return
        
        st.session_state.ideas = ideas
        st.session_state.raw_input = raw_text
        
        st.success(f"✅ Extracted {len(ideas)} ideas!")
        
        # Show extracted ideas
        with st.expander("Preview extracted ideas"):
            for i, idea in enumerate(ideas):
                st.markdown(f"**{i+1}. {idea.get('name', 'Unnamed')}**")
                st.write(idea.get('description', 'No description'))
        
        st.session_state.current_stage = 2
        time.sleep(1)
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 2: QUALITY ASSESSMENT & AUTO-MODE (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

def render_quality_assessment():
    st.header("🔍 Stage 2: Quality Assessment")
    st.info("**V2.6.1:** AI assesses your ideas and suggests a path. You can override if needed.")
    
    ideas = st.session_state.ideas
    founder_profile = st.session_state.founder_profile
    
    # Only run assessment once
    if "input_assessment" not in st.session_state or st.session_state.input_assessment is None:
        with st.spinner("🤖 Assessing idea quality..."):
            assessment, assess_cost = assess_input_quality(ideas, founder_profile)
            st.session_state.cost_breakdown["assessment"] = assess_cost
            st.session_state.total_cost_eur += assess_cost
            st.session_state.input_assessment = assessment
    else:
        assessment = st.session_state.input_assessment
    
    decision = assessment.get("overall_decision", "evaluate_only")
    
    # Display AI recommendation
    st.subheader("AI Recommendation")
    if decision == "evaluate_only":
        st.success("✅ Your ideas are well-formed. AI recommends: **Evaluate as-is**")
    elif decision == "expand_weak":
        st.warning(f"⚠️ Some ideas need expansion: {assessment.get('ideas_needing_expansion', [])}")
        st.write("AI recommends: **Expand weak ideas first**")
    elif decision == "generate_more":
        st.info("💡 AI recommends: **Generate more ideas** based on your profile.")
    
    st.write(f"**Reasoning:** {assessment.get('reasoning', 'N/A')}")
    
    # Show per-idea scores
    with st.expander("Per-idea assessment"):
        for item in assessment.get("ideas_assessment", []):
            st.markdown(f"**{item.get('idea_name', 'Unnamed')}**")
            cols = st.columns(3)
            cols[0].metric("Completeness", f"{item.get('completeness_score', 0)}/100")
            cols[1].metric("Clarity", f"{item.get('clarity_score', 0)}/100")
            cols[2].metric("Specificity", f"{item.get('specificity_score', 0)}/100")
    
    # V2.6.1 FIX #9: User override buttons
    st.divider()
    st.subheader("Your Choice")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Just Evaluate My Ideas", type="primary", use_container_width=True):
            st.session_state.processing_decision = "evaluate_only"
            st.session_state.current_stage = 3
            st.rerun()
    
    with col2:
        if decision != "evaluate_only":
            if st.button("🔄 Follow AI Suggestion", type="secondary", use_container_width=True):
                st.session_state.processing_decision = decision
                # For now, proceed to research even with expand/generate
                # Future: implement expansion/generation logic
                st.session_state.current_stage = 3
                st.rerun()
        else:
            st.button("🔄 AI agrees — Evaluate", type="secondary", use_container_width=True, disabled=True)
    
    st.caption("💡 Tip: If you have specific ideas you want tested, choose 'Just Evaluate'. The AI suggestion is optional.")


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 3: MULTI-MODEL DEEP RESEARCH (V2.6.0 — Always Runs)
# ═══════════════════════════════════════════════════════════════════════════════

def render_deep_research():
    st.header("🔬 Stage 3: Multi-Model Deep Research")
    st.info("**V2.6.0:** Triangulated research using Perplexity + Grok + Gemini. Always runs.")
    
    ideas = st.session_state.ideas
    
    progress = st.progress(0)
    status = st.empty()
    
    status.text(f"Researching {len(ideas)} ideas with 3 AI models each...")
    
    with st.spinner("🔍 Running deep research (this may take a minute)..."):
        researched_ideas, research_cost = run_deep_research_parallel(ideas)
        st.session_state.cost_breakdown["research"] = research_cost
        st.session_state.total_cost_eur += research_cost
    
    progress.progress(100)
    st.session_state.ideas = researched_ideas
    st.session_state.research_complete = True
    
    st.success(f"✅ Research complete! Cost: €{research_cost:.4f}")
    
    # Show research summaries
    with st.expander("Research summaries"):
        for idea in researched_ideas:
            st.markdown(f"### {idea.get('name', 'Unnamed')}")
            research = idea.get("research", {})
            if isinstance(research, dict):
                st.markdown(research.get("merged", "No research")[:2000])
    
    if st.button("Continue to Risk Evaluation", type="primary", use_container_width=True):
        st.session_state.current_stage = 4
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 4: AI RISK EVALUATION (V2.6.0 — No Binary Kills)
# ═══════════════════════════════════════════════════════════════════════════════

def render_risk_evaluation():
    st.header("⚠️ Stage 4: AI Risk Evaluation")
    st.info("**V2.6.0:** AI evaluates each risk intelligently. No automatic kills — AI decides if risks are surmountable.")
    
    ideas = st.session_state.ideas
    founder_profile = st.session_state.founder_profile
    
    progress = st.progress(0)
    total_cost = 0.0
    
    survivors = []
    soft_kills = []
    
    for i, idea in enumerate(ideas):
        st.write(f"Evaluating: **{idea.get('name', f'Idea {i+1}')}**...")
        progress.progress((i + 1) / len(ideas))
        
        risk_assessment, cost = evaluate_all_risks(idea, founder_profile)
        total_cost += cost
        
        idea["risk_assessment"] = risk_assessment
        
        if risk_assessment.get("proceed", True):
            survivors.append(idea)
            
            # Show risk flags if any
            if risk_assessment.get("flags"):
                st.warning(f"⚠️ Proceeding with flags: {', '.join(risk_assessment['flags'])}")
            else:
                st.success("✅ Low risk — proceeding")
        else:
            soft_kills.append(idea)
            st.error(f"🚫 High risk — soft kill: {', '.join(risk_assessment.get('flags', ['Unspecified']))}")
    
    st.session_state.cost_breakdown["risk_eval"] = total_cost
    st.session_state.total_cost_eur += total_cost
    st.session_state.post_risk_ideas = survivors
    st.session_state.killed_ideas.extend([{**idea, "kill_reason": "Failed risk evaluation"} for idea in soft_kills])
    
    # Summary
    st.subheader("Risk Evaluation Summary")
    cols = st.columns(3)
    cols[0].metric("Survivors", len(survivors))
    cols[1].metric("Soft Kills", len(soft_kills))
    cols[2].metric("Cost", f"€{total_cost:.4f}")
    
    if not survivors:
        st.error("No ideas passed risk evaluation. Consider revising your ideas.")
        return
    
    if st.button("Continue to YC Panel", type="primary", use_container_width=True):
        st.session_state.current_stage = 5
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 5: MULTI-AGENT YC PANEL (V2.6.0)
# ═══════════════════════════════════════════════════════════════════════════════

def render_yc_panel():
    st.header("🚀 Stage 5: Multi-Agent YC Panel")
    st.info("**V2.6.0:** Three YC 'partners' evaluate each idea from different angles, then synthesize.")
    
    ideas = st.session_state.post_risk_ideas
    founder_profile = st.session_state.founder_profile
    
    with st.spinner(f"🤖 YC Panel evaluating {len(ideas)} ideas (3 partners × {len(ideas)} ideas)..."):
        evaluated_ideas, panel_cost = run_yc_panel_parallel(ideas, founder_profile)
        st.session_state.cost_breakdown["yc_panel"] = panel_cost
        st.session_state.total_cost_eur += panel_cost
    
    # Sort by score and take top 5
    sorted_ideas = sorted(evaluated_ideas, key=lambda x: x.get("yc_score", 0), reverse=True)
    top_5 = sorted_ideas[:5]
    cut = sorted_ideas[5:]
    
    st.session_state.post_yc_ideas = top_5
    st.session_state.killed_ideas.extend([{**idea, "kill_reason": "Below top 5 YC score"} for idea in cut])
    
    st.subheader("Top 5 by YC Panel Score")
    for i, idea in enumerate(top_5):
        panel = idea.get("yc_panel", {})
        with st.expander(f"{i+1}. **{idea.get('name')}** — Score: {idea.get('yc_score', 'N/A')}/100"):
            cols = st.columns(3)
            cols[0].metric("Technical", panel.get("technical_score", "N/A"))
            cols[1].metric("Market", panel.get("market_score", "N/A"))
            cols[2].metric("Founder Fit", panel.get("founder_score", "N/A"))
            
            st.write(f"**Recommendation:** {panel.get('final_recommendation', 'N/A')}")
            if panel.get("fatal_flaw"):
                st.error(f"⚠️ Fatal Flaw: {panel.get('fatal_flaw')}")
            if panel.get("hidden_strength"):
                st.success(f"💎 Hidden Strength: {panel.get('hidden_strength')}")
    
    st.caption(f"YC Panel cost: €{panel_cost:.4f}")
    
    if st.button("Continue to Debate", type="primary", use_container_width=True):
        st.session_state.current_stage = 6
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# REMAINING STAGES (Debate, Cross-Check, Final) — Use existing logic
# ═══════════════════════════════════════════════════════════════════════════════

def render_debate():
    st.header("⚔️ Stage 6: God Mode Debate")
    st.info("7 agents debate each idea across 3 rounds.")
    
    ideas = st.session_state.post_yc_ideas
    
    if not MODULES_AVAILABLE:
        st.error(f"Swarm modules not available: {IMPORT_ERROR}")
        return
    
    for i, idea in enumerate(ideas):
        st.subheader(f"Debating: {idea.get('name', f'Idea {i+1}')}")
        
        if idea.get("name") in st.session_state.swarm_results:
            st.success("Already debated!")
            continue
        
        with st.spinner("🤖 Running 7-agent debate..."):
            research = idea.get("research", {})
            research_text = research.get("merged", "") if isinstance(research, dict) else ""
            
            # V2.6.1 FIX: Correct parameter name is 'research', not 'research_brief'
            result = run_swarm(
                idea=idea,
                research=research_text[:2000],
                founder_profile=st.session_state.founder_profile,
            )
            
            st.session_state.swarm_results[idea.get("name")] = result
            # V2.6.1 FIX: run_swarm returns a Dict, not SwarmResult - use dict access
            st.session_state.total_cost_eur += result.get("cost_eur", 0)
        
        # V2.6.1 FIX: Access verdict and score from dict
        st.success(f"Verdict: {result.get('verdict', 'UNKNOWN')} (Score: {result.get('score', 50)}/100)")
    
    if st.button("Continue to Cross-Check", type="primary", use_container_width=True):
        st.session_state.current_stage = 7
        st.rerun()


def render_cross_check():
    st.header("🎯 Stage 7: Multi-Model Cross-Check")
    st.info("Independent verification from Opus + Grok + Gemini")
    
    ideas = st.session_state.post_yc_ideas
    
    for idea in ideas:
        idea_name = idea.get("name", "Unnamed")
        swarm_result_dict = st.session_state.swarm_results.get(idea_name)
        
        if not swarm_result_dict:
            continue
        
        if idea_name in st.session_state.cross_check_results:
            continue
        
        with st.spinner(f"Cross-checking: {idea_name}..."):
            # V2.6.1 FIX: run_cross_check expects SwarmResult object, not Dict
            # The Dict has "swarm_result" key containing the actual SwarmResult
            swarm_result_obj = swarm_result_dict.get("swarm_result")
            if swarm_result_obj is None:
                st.warning(f"No SwarmResult for {idea_name}, skipping cross-check")
                continue
            
            cross_check = run_cross_check(idea, swarm_result_obj, mode="panel")
            st.session_state.cross_check_results[idea_name] = cross_check
            st.session_state.total_cost_eur += cross_check.get("total_cost_eur", 0)
    
    st.success("Cross-check complete!")
    
    if st.button("View Final Ranking", type="primary", use_container_width=True):
        st.session_state.current_stage = 8
        st.rerun()


def render_final_ranking():
    st.header("🏆 Stage 8: Final Ranking")
    
    ideas = st.session_state.post_yc_ideas
    
    # Calculate final scores
    for idea in ideas:
        idea_name = idea.get("name")
        swarm = st.session_state.swarm_results.get(idea_name)
        cross = st.session_state.cross_check_results.get(idea_name, {})
        
        # V2.6.1 FIX: swarm is a Dict, not SwarmResult - use dict access
        swarm_score = swarm.get("score", 50) if swarm else 50
        yc_score = idea.get("yc_score", 50)
        # V2.6.1 FIX: cross-check returns "consensus_score", not "weighted_score"
        cross_score = cross.get("consensus_score") or cross.get("score_avg", swarm_score)
        
        idea["final_score"] = (swarm_score * 0.3 + yc_score * 0.3 + cross_score * 0.4)
    
    sorted_ideas = sorted(ideas, key=lambda x: x.get("final_score", 0), reverse=True)
    
    for i, idea in enumerate(sorted_ideas):
        medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i] if i < 5 else f"{i+1}."
        
        with st.expander(f"{medal} **{idea.get('name')}** — Final Score: {idea.get('final_score', 0):.1f}/100"):
            cols = st.columns(4)
            cols[0].metric("YC Panel", f"{idea.get('yc_score', 'N/A')}")
            
            swarm = st.session_state.swarm_results.get(idea.get("name"))
            if swarm:
                # V2.6.1 FIX: swarm is a Dict - use dict access
                cols[1].metric("Swarm", f"{swarm.get('score', 50)}")
                cols[2].metric("Verdict", swarm.get('verdict', 'UNKNOWN'))
            
            cols[3].metric("Risk Level", idea.get("risk_assessment", {}).get("overall_risk_level", "N/A"))
            
            st.write(f"**Description:** {idea.get('description', 'N/A')}")
            
            if swarm:
                # V2.6.1 FIX: swarm is a Dict - use dict access
                st.write(f"**Key Risk:** {swarm.get('key_risk', 'N/A')}")
                st.write(f"**Key Opportunity:** {swarm.get('key_opportunity', 'N/A')}")
                st.write(f"**Next Step:** {swarm.get('next_step', 'N/A')}")
    
    # Cost summary
    st.subheader("💰 Total Cost")
    st.metric("Pipeline Cost", f"€{st.session_state.total_cost_eur:.4f}")
    
    with st.expander("Cost breakdown"):
        for stage, cost in st.session_state.cost_breakdown.items():
            st.write(f"**{stage}:** €{cost:.4f}")
    
    # Export
    if st.button("Export Results (JSON)"):
        export_data = {
            "ideas": sorted_ideas,
            "swarm_results": {k: v.__dict__ if hasattr(v, '__dict__') else v for k, v in st.session_state.swarm_results.items()},
            "cost": st.session_state.total_cost_eur,
            "timestamp": datetime.now().isoformat()
        }
        st.download_button(
            "Download JSON",
            json.dumps(export_data, indent=2, default=str),
            "venture_factory_results.json",
            "application/json"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar():
    with st.sidebar:
        st.title("🏭 Venture Factory")
        st.caption("V2.6.1 — Smart Mode")
        
        st.divider()
        
        if st.session_state.founder_profile:
            st.write(f"👤 {st.session_state.founder_profile.get('name', 'Founder')}")
        
        st.write(f"💡 Ideas: {len(st.session_state.ideas)}")
        st.write(f"📍 Stage: {st.session_state.current_stage}/8")
        st.write(f"💰 Cost: €{st.session_state.total_cost_eur:.4f}")
        
        st.divider()
        
        if st.button("🔄 Reset Pipeline"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    init_session_state()
    render_sidebar()
    
    if not MODULES_AVAILABLE:
        st.error(f"Module import error: {IMPORT_ERROR}")
        st.info("Make sure all dependencies are installed: `pip install -r requirements.txt`")
        return
    
    stage = st.session_state.current_stage
    
    stage_functions = {
        0: render_founder_profile,
        1: render_smart_input,
        2: render_quality_assessment,
        3: render_deep_research,
        4: render_risk_evaluation,
        5: render_yc_panel,
        6: render_debate,
        7: render_cross_check,
        8: render_final_ranking,
    }
    
    if stage in stage_functions:
        stage_functions[stage]()


if __name__ == "__main__":
    main()
