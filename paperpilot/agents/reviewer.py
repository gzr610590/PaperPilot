"""Reviewer Agent — evaluates report quality and identifies issues.

Responsibilities:
- Score the report on multiple criteria (completeness, accuracy, etc.)
- Identify missing topics or papers
- Provide actionable revision instructions
- Decide whether the report meets quality threshold
"""

import json
from openai import AsyncOpenAI

from ..config import Config
from ..prompts.templates import REVIEWER_PROMPT
from ..utils.cost_tracker import CostTracker
from ..utils.output import print_stage


class ReviewerAgent:
    QUALITY_THRESHOLD = 7  # Reports scoring >= 7 are accepted

    def __init__(self, client: AsyncOpenAI, cfg: Config, tracker: CostTracker):
        self.client = client
        self.cfg = cfg
        self.tracker = tracker

    async def review(self, query: str, report: str,
                     available_papers: str, round_num: int = 1) -> dict:
        """Review a report and return structured feedback.

        Returns a dict with overall_score, criteria scores, and revision instructions.
        """
        print_stage("Reviewer Agent", f"Review round {round_num}")

        response = await self.client.chat.completions.create(
            model=self.cfg.smart_model_name,
            temperature=0.2,
            messages=[{"role": "user",
                       "content": REVIEWER_PROMPT.format(
                           query=query, report=report,
                           available_papers=available_papers)}],
        )
        self.tracker.record(self.cfg.smart_model_name, response.usage.prompt_tokens,
                            response.usage.completion_tokens,
                            stage=f"reviewer_r{round_num}")

        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

        feedback = json.loads(raw)
        score = feedback.get("overall_score", 0)

        print(f"  Overall score: {score}/10")
        for criterion, detail in feedback.get("criteria", {}).items():
            print(f"    {criterion}: {detail.get('score', '?')}/10")
        if feedback.get("missing_topics"):
            print(f"  Missing topics: {feedback['missing_topics']}")

        return feedback

    def is_acceptable(self, feedback: dict) -> bool:
        return feedback.get("overall_score", 0) >= self.QUALITY_THRESHOLD
