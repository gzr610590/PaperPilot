"""Researcher Agent — executes searches and analyzes papers for each sub-question.

Responsibilities:
- Take a sub-question from the planner
- Search arXiv with the provided queries
- Analyze retrieved papers in context of the sub-question
- Return structured findings
"""

from openai import AsyncOpenAI

from ..config import Config
from ..prompts.templates import RESEARCHER_PROMPT
from ..tools.arxiv_search import search_multiple_queries, PaperResult
from ..utils.cost_tracker import CostTracker
from ..utils.output import print_stage


class ResearcherAgent:
    def __init__(self, client: AsyncOpenAI, cfg: Config, tracker: CostTracker):
        self.client = client
        self.cfg = cfg
        self.tracker = tracker
        self.all_papers: list[PaperResult] = []

    async def research(self, sub_question: dict) -> dict:
        """Research a single sub-question. Returns structured findings."""
        q_id = sub_question["id"]
        question = sub_question["question"]
        queries = sub_question.get("search_queries", [question])

        print_stage("Researcher Agent", f"Q{q_id}: {question}")

        # Search arXiv
        papers = search_multiple_queries(queries, max_per_query=5)
        self.all_papers.extend(papers)
        print(f"  Found {len(papers)} papers")

        if not papers:
            return {"sub_question_id": q_id, "question": question,
                    "findings": "No papers found for this sub-question.",
                    "papers": []}

        # Build context and analyze
        papers_context = "\n\n---\n\n".join(p.to_context_string() for p in papers)

        response = await self.client.chat.completions.create(
            model=self.cfg.model_name,
            temperature=self.cfg.temperature,
            messages=[{"role": "user",
                       "content": RESEARCHER_PROMPT.format(
                           sub_question=question, papers=papers_context)}],
        )
        self.tracker.record(self.cfg.model_name, response.usage.prompt_tokens,
                            response.usage.completion_tokens, stage=f"researcher_q{q_id}")

        findings = response.choices[0].message.content
        print(f"  Analysis complete ({len(findings)} chars)")

        return {
            "sub_question_id": q_id,
            "question": question,
            "findings": findings,
            "papers": [p.to_dict() for p in papers],
        }

    async def research_all(self, sub_questions: list[dict]) -> list[dict]:
        """Research all sub-questions sequentially.

        V0.5 upgrades this to parallel execution.
        """
        results = []
        for sq in sub_questions:
            result = await self.research(sq)
            results.append(result)
        return results
