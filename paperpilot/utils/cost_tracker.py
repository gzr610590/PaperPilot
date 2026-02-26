"""Track API costs and token usage across the research pipeline."""

import tiktoken
from dataclasses import dataclass, field


@dataclass
class UsageRecord:
    model: str
    prompt_tokens: int
    completion_tokens: int
    cost: float
    stage: str  # e.g. "planner", "researcher", "writer"


class CostTracker:
    """Accumulates token usage and estimated costs for each pipeline stage."""

    PRICE_PER_1K = {
        "gpt-4o": {"input": 0.0025, "output": 0.01},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    }

    def __init__(self):
        self.records: list[UsageRecord] = []

    def record(self, model: str, prompt_tokens: int, completion_tokens: int, stage: str):
        prices = self.PRICE_PER_1K.get(model, {"input": 0.002, "output": 0.002})
        cost = (prompt_tokens / 1000) * prices["input"] + (completion_tokens / 1000) * prices["output"]
        self.records.append(UsageRecord(model=model, prompt_tokens=prompt_tokens,
                                        completion_tokens=completion_tokens, cost=cost, stage=stage))

    @property
    def total_cost(self) -> float:
        return sum(r.cost for r in self.records)

    @property
    def total_tokens(self) -> int:
        return sum(r.prompt_tokens + r.completion_tokens for r in self.records)

    def summary(self) -> str:
        lines = ["=== Cost Summary ==="]
        by_stage: dict[str, float] = {}
        for r in self.records:
            by_stage[r.stage] = by_stage.get(r.stage, 0) + r.cost
        for stage, cost in by_stage.items():
            lines.append(f"  {stage}: ${cost:.4f}")
        lines.append(f"  Total: ${self.total_cost:.4f}  ({self.total_tokens} tokens)")
        return "\n".join(lines)
