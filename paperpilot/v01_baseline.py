"""V0.1 — Naive Baseline: Single LLM call, no tools.

This is the simplest possible implementation: send the research query
directly to an LLM and let it generate a report from its training data.

Known issues (discovered during testing):
- Hallucinated paper titles and authors
- Outdated information (training data cutoff)
- No real citations or arXiv IDs
- Inconsistent quality depending on topic familiarity
"""

import asyncio
from openai import AsyncOpenAI

from .config import Config
from .prompts.templates import BASELINE_SYSTEM, BASELINE_USER
from .utils.cost_tracker import CostTracker
from .utils.output import save_report, print_stage


async def run(query: str) -> str:
    """Run V0.1 baseline: single LLM call with no external tools."""
    cfg = Config()
    cfg.validate()
    tracker = CostTracker()

    print_stage("V0.1 Baseline", f"Researching: {query}")
    print("  Strategy: Direct LLM generation (no tools, no retrieval)")

    client = AsyncOpenAI(api_key=cfg.openai_api_key, base_url=cfg.openai_base_url)

    response = await client.chat.completions.create(
        model=cfg.model_name,
        temperature=cfg.temperature,
        messages=[
            {"role": "system", "content": BASELINE_SYSTEM},
            {"role": "user", "content": BASELINE_USER.format(query=query)},
        ],
    )

    report = response.choices[0].message.content
    usage = response.usage
    tracker.record(cfg.model_name, usage.prompt_tokens, usage.completion_tokens, stage="baseline")

    filepath = save_report(report, query)
    print(f"\n  Report saved to: {filepath}")
    print(tracker.summary())
    return report


def main(query: str) -> str:
    return asyncio.run(run(query))
