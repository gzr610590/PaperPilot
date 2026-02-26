"""V0.4 — Review Loop: Adds Reviewer + Reviser for iterative quality improvement.

Improvements over V0.3:
- Reviewer agent scores the report on multiple criteria
- Reviser agent improves the report based on structured feedback
- Review loop runs up to N rounds (configurable) or until quality threshold
- Reviser can search for additional papers if reviewer finds gaps
- Quality score provides a quantitative measure of improvement

Architecture:
  Planner → Researcher → Writer → Reviewer ↔ Reviser → Done

Known issues (discovered during testing):
- Each review round costs extra tokens (2x LLM calls per round)
- Reviewer may be too strict or too lenient depending on prompt
- Risk of "revision loop" where score oscillates
"""

import asyncio

from .orchestrator import ResearchOrchestrator
from .utils.output import save_report, print_stage


async def run(query: str) -> str:
    print_stage("V0.4 Review Loop", f"Researching: {query}")
    print("  Pipeline: Planner → Researcher → Writer → Reviewer ↔ Reviser")

    orchestrator = ResearchOrchestrator()
    report = await orchestrator.run(query, version="v04")

    filepath = save_report(report, query)
    print(f"\n  Report saved to: {filepath}")
    return report


def main(query: str) -> str:
    return asyncio.run(run(query))
