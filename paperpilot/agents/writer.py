"""Writer Agent — synthesizes research findings into a cohesive report.

Responsibilities:
- Take the research plan and all research findings
- Synthesize into a structured literature review
- Ensure proper citations and coherent narrative
- Generate methodology comparison tables
"""

from openai import AsyncOpenAI

from ..config import Config
from ..prompts.templates import WRITER_PROMPT
from ..utils.cost_tracker import CostTracker
from ..utils.output import print_stage


class WriterAgent:
    def __init__(self, client: AsyncOpenAI, cfg: Config, tracker: CostTracker):
        self.client = client
        self.cfg = cfg
        self.tracker = tracker

    async def write(self, query: str, plan: dict, research_results: list[dict]) -> str:
        """Write a comprehensive research report from plan and findings."""
        print_stage("Writer Agent", "Synthesizing research report...")

        # Format research results for the prompt
        results_text = ""
        for r in research_results:
            results_text += f"\n### Sub-question {r['sub_question_id']}: {r['question']}\n"
            results_text += r["findings"]
            results_text += "\n"

        import json
        plan_str = json.dumps(plan, indent=2, ensure_ascii=False)

        response = await self.client.chat.completions.create(
            model=self.cfg.smart_model_name,
            temperature=self.cfg.temperature,
            messages=[{"role": "user",
                       "content": WRITER_PROMPT.format(
                           query=query, plan=plan_str,
                           research_results=results_text)}],
        )
        self.tracker.record(self.cfg.smart_model_name, response.usage.prompt_tokens,
                            response.usage.completion_tokens, stage="writer")

        report = response.choices[0].message.content
        print(f"  Report generated ({len(report)} chars)")
        return report
