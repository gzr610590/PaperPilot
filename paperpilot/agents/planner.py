"""Planner Agent — decomposes a research topic into a structured plan.

Responsibilities:
- Analyze the user's research question
- Break it into sub-questions targeting different aspects
- Generate arXiv search queries for each sub-question
- Define the expected report structure
"""

import json
from openai import AsyncOpenAI

from ..config import Config
from ..prompts.templates import PLANNER_PROMPT
from ..utils.cost_tracker import CostTracker
from ..utils.output import print_stage


class PlannerAgent:
    def __init__(self, client: AsyncOpenAI, cfg: Config, tracker: CostTracker):
        self.client = client
        self.cfg = cfg
        self.tracker = tracker

    async def plan(self, query: str) -> dict:
        """Generate a structured research plan from a user query.

        Returns a dict with keys: main_topic, sub_questions, expected_sections.
        """
        print_stage("Planner Agent", "Creating research plan...")

        response = await self.client.chat.completions.create(
            model=self.cfg.model_name,
            temperature=0.3,
            messages=[{"role": "user",
                       "content": PLANNER_PROMPT.format(query=query)}],
        )
        self.tracker.record(self.cfg.model_name, response.usage.prompt_tokens,
                            response.usage.completion_tokens, stage="planner")

        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

        plan = json.loads(raw)

        print(f"  Main topic: {plan.get('main_topic', query)}")
        for sq in plan.get("sub_questions", []):
            print(f"  [{sq.get('priority', '?')}] Q{sq['id']}: {sq['question']}")
        print(f"  Planned sections: {plan.get('expected_sections', [])}")

        return plan
