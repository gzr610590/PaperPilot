"""PaperPilot Streamlit UI — Interactive web interface for the research agent.

Run with:  streamlit run app.py
"""

import asyncio
import streamlit as st
from paperpilot.config import Config
from paperpilot.orchestrator import ResearchOrchestrator
from paperpilot.utils.output import save_report

st.set_page_config(page_title="PaperPilot", page_icon="📄", layout="wide")

st.title("📄 PaperPilot")
st.caption("Multi-Agent Academic Paper Research System")

# Sidebar settings
with st.sidebar:
    st.header("Settings")
    version = st.selectbox(
        "Pipeline Version",
        options=["v01", "v02", "v03", "v04", "v05"],
        index=4,
        format_func=lambda v: {
            "v01": "V0.1 — Baseline (no tools)",
            "v02": "V0.2 — RAG + arXiv",
            "v03": "V0.3 — Multi-Agent",
            "v04": "V0.4 — Review Loop",
            "v05": "V0.5 — Optimized",
        }[v],
    )
    max_rounds = st.slider("Max review rounds", 1, 5, 3)
    st.markdown("---")
    st.markdown(
        "**Architecture:**\n"
        "- V0.1: LLM only\n"
        "- V0.2: LLM + arXiv search\n"
        "- V0.3: Planner → Researcher → Writer\n"
        "- V0.4: + Reviewer ↔ Reviser loop\n"
        "- V0.5: + Parallel research"
    )

# Main input
query = st.text_input("Research Topic", placeholder="e.g., Recent advances in LLM reasoning")

if st.button("Start Research", type="primary", disabled=not query):
    with st.status("Researching...", expanded=True) as status:
        async def _run():
            if version in ("v01", "v02"):
                if version == "v01":
                    from paperpilot.v01_baseline import run
                else:
                    from paperpilot.v02_rag import run
                return await run(query)

            orchestrator = ResearchOrchestrator()
            orchestrator.cfg.max_review_rounds = max_rounds
            report = await orchestrator.run(query, version=version)
            return report, orchestrator.tracker

        result = asyncio.run(_run())

        if isinstance(result, tuple):
            report, tracker = result
        else:
            report = result
            tracker = None

        status.update(label="Research complete!", state="complete")

    st.markdown("---")
    st.markdown(report)

    if tracker:
        with st.expander("Cost Summary"):
            st.code(tracker.summary())

    filepath = save_report(report, query)
    st.success(f"Report saved to: {filepath}")
