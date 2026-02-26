"""Reviser Agent — improves a report based on reviewer feedback.

Responsibilities:
- Parse reviewer feedback
- Search for additional papers if missing topics were identified
- Rewrite/improve the report while preserving valid content
"""

import json
from openai import AsyncOpenAI

from ..config import Config
from ..prompts.templates import REVISER_PROMPT
from ..tools.arxiv_search import search_multiple_queries
from ..utils.cost_tracker import CostTracker
from ..utils.output import print_stage


class ReviserAgent:
    def __init__(self, client: AsyncOpenAI, cfg: Config, tracker: CostTracker):
        self.client = client
        self.cfg = cfg
        self.tracker = tracker

    async def revise(self, report: str, feedback: dict, round_num: int = 1) -> str:
        """Revise a report based on reviewer feedback.

        If the reviewer identified missing topics, searches for additional papers first.
        """
        print_stage("Reviser Agent", f"Revision round {round_num}")

        # Search for additional papers if missing topics were identified
        additional_context = ""
        missing = feedback.get("missing_topics", [])
        if missing:
            print(f"  Searching for {len(missing)} missing topics...")
            extra_papers = search_multiple_queries(missing, max_per_query=3)
            if extra_papers:
                additional_context = "\n\n---\n\n".join(
                    p.to_context_string() for p in extra_papers)
                print(f"  Found {len(extra_papers)} additional papers")

        feedback_str = json.dumps(feedback, indent=2, ensure_ascii=False)

        response = await self.client.chat.completions.create(
            model=self.cfg.smart_model_name,
            temperature=self.cfg.temperature,
            messages=[{"role": "user",
                       "content": REVISER_PROMPT.format(
                           report=report, feedback=feedback_str,
                           additional_context=additional_context or "None")}],
        )
        self.tracker.record(self.cfg.smart_model_name, response.usage.prompt_tokens,
                            response.usage.completion_tokens,
                            stage=f"reviser_r{round_num}")

        revised = response.choices[0].message.content
        print(f"  Revision complete ({len(revised)} chars)")
        return revised
