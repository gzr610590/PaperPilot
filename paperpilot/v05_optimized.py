"""V0.5 — Optimized: Parallel research + model routing + cost tracking.

Improvements over V0.4:
- Parallel research: sub-questions run concurrently via asyncio.gather
- Model routing: planner/researcher use cheaper model, writer/reviewer use smart model
- Full cost tracking with per-stage breakdown
- Structured output ready for Streamlit UI

Architecture:
  Planner → Researcher (parallel) → Writer → Reviewer ↔ Reviser → Done

Design decisions:
- asyncio.gather for parallelism (no threading overhead, plays well with async LLM calls)
- Model routing already built into agent constructors (cfg.model_name vs cfg.smart_model_name)
- CostTracker accumulated across all agents via shared reference
"""

import asyncio

from .orchestrator import ResearchOrchestrator
from .utils.output import save_report, print_stage


async def run(query: str) -> str:
    print_stage("V0.5 Optimized", f"Researching: {query}")
    print("  Pipeline: Planner → Researcher (parallel) → Writer → Reviewer ↔ Reviser")

    orchestrator = ResearchOrchestrator()
    report = await orchestrator.run(query, version="v05")

    filepath = save_report(report, query)
    print(f"\n  Report saved to: {filepath}")
    return report


def main(query: str) -> str:
    return asyncio.run(run(query))
