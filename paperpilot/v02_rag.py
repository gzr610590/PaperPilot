"""V0.2 — RAG + arXiv Search: Retrieve real papers before generating.

Improvements over V0.1:
- LLM first generates search queries (query decomposition)
- arXiv API retrieves real papers with real metadata
- Papers are injected as context for report generation
- All citations are grounded in actual papers

Architecture:
  User Query → LLM generates search queries → arXiv search → 
  Paper summaries as context → LLM generates report

Known issues (discovered during testing):
- Single-pass retrieval may miss important papers
- No structured analysis of methodology differences
- All logic in one function — hard to extend or debug
- Query generation quality varies
"""

import asyncio
import json
from openai import AsyncOpenAI

from .config import Config
from .prompts.templates import QUERY_GENERATION_PROMPT, RAG_REPORT_PROMPT
from .tools.arxiv_search import search_multiple_queries
from .utils.cost_tracker import CostTracker
from .utils.output import save_report, print_stage


async def _generate_search_queries(client: AsyncOpenAI, cfg: Config,
                                   query: str, tracker: CostTracker) -> list[str]:
    """Use LLM to decompose research topic into arXiv search queries."""
    response = await client.chat.completions.create(
        model=cfg.model_name,
        temperature=0.3,
        messages=[{"role": "user",
                   "content": QUERY_GENERATION_PROMPT.format(query=query, n=4)}],
    )
    tracker.record(cfg.model_name, response.usage.prompt_tokens,
                   response.usage.completion_tokens, stage="query_gen")

    raw = response.choices[0].message.content.strip()
    # Handle LLM wrapping JSON in markdown code fences
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(raw)


async def run(query: str) -> str:
    """Run V0.2: query decomposition → arXiv search → RAG report."""
    cfg = Config()
    cfg.validate()
    tracker = CostTracker()
    client = AsyncOpenAI(api_key=cfg.openai_api_key, base_url=cfg.openai_base_url)

    # Step 1: Generate search queries
    print_stage("V0.2 RAG", f"Researching: {query}")
    print("  Step 1: Generating search queries...")
    search_queries = await _generate_search_queries(client, cfg, query, tracker)
    for i, q in enumerate(search_queries, 1):
        print(f"    Query {i}: {q}")

    # Step 2: Search arXiv
    print("\n  Step 2: Searching arXiv...")
    papers = search_multiple_queries(search_queries, max_per_query=cfg.max_search_results // len(search_queries))
    print(f"    Found {len(papers)} unique papers")
    for p in papers[:5]:
        print(f"    - {p.title} ({p.published})")
    if len(papers) > 5:
        print(f"    ... and {len(papers) - 5} more")

    # Step 3: Build context and generate report
    print("\n  Step 3: Generating report with retrieved context...")
    context = "\n\n---\n\n".join(p.to_context_string() for p in papers)

    response = await client.chat.completions.create(
        model=cfg.smart_model_name,
        temperature=cfg.temperature,
        messages=[{"role": "user",
                   "content": RAG_REPORT_PROMPT.format(query=query, context=context)}],
    )
    tracker.record(cfg.smart_model_name, response.usage.prompt_tokens,
                   response.usage.completion_tokens, stage="report_gen")

    report = response.choices[0].message.content
    filepath = save_report(report, query)
    print(f"\n  Report saved to: {filepath}")
    print(tracker.summary())
    return report


def main(query: str) -> str:
    return asyncio.run(run(query))
