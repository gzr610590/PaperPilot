"""V0.3 — Multi-Agent: Planner + Researcher + Writer via LangGraph.

Improvements over V0.2:
- Separated concerns: each agent has a single responsibility
- Planner generates a structured research plan with sub-questions
- Researcher executes targeted searches per sub-question
- Writer synthesizes all findings into a cohesive report
- LangGraph manages workflow state and execution order

Architecture:
  Planner → Researcher (sequential per sub-question) → Writer

Known issues (discovered during testing):
- No feedback loop: if the report misses something, there's no correction
- Sequential research is slow for many sub-questions
- Writer has no way to request more information
"""

import asyncio

from .orchestrator import ResearchOrchestrator
from .utils.output import save_report, print_stage


async def run(query: str) -> str:
    print_stage("V0.3 Multi-Agent", f"Researching: {query}")
    print("  Pipeline: Planner → Researcher → Writer")

    orchestrator = ResearchOrchestrator()
    report = await orchestrator.run(query, version="v03")

    filepath = save_report(report, query)
    print(f"\n  Report saved to: {filepath}")
    return report


def main(query: str) -> str:
    return asyncio.run(run(query))
