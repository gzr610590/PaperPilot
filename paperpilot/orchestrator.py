"""LangGraph orchestrator for multi-agent research workflow.

V0.3: Linear pipeline  — Planner → Researcher → Writer
V0.4: Adds review loop  — ... → Writer → Reviewer → (Reviser → Reviewer)* → Done
V0.5: Adds parallelism  — Researcher runs sub-questions concurrently

The workflow is defined as a StateGraph where each node is an agent action
and edges define the execution order and conditional routing.
"""

import asyncio
import json
from typing import TypedDict, Annotated
from operator import add

from langgraph.graph import StateGraph, END
from openai import AsyncOpenAI

from .config import Config
from .agents import PlannerAgent, ResearcherAgent, WriterAgent, ReviewerAgent, ReviserAgent
from .utils.cost_tracker import CostTracker
from .utils.output import print_stage


# ── State schema shared by all agents ──────────────────────────────────

class ResearchState(TypedDict, total=False):
    """State passed between agents in the LangGraph workflow."""
    query: str
    plan: dict
    research_results: list[dict]
    all_papers_context: str
    report: str
    review_feedback: dict
    review_round: int
    max_review_rounds: int
    version: str  # "v03", "v04", "v05" — controls which nodes are active


# ── Orchestrator ───────────────────────────────────────────────────────

class ResearchOrchestrator:
    """Builds and runs the multi-agent research workflow."""

    def __init__(self, cfg: Config | None = None):
        self.cfg = cfg or Config()
        self.cfg.validate()
        self.tracker = CostTracker()
        self.client = AsyncOpenAI(
            api_key=self.cfg.openai_api_key, base_url=self.cfg.openai_base_url)

        self.planner = PlannerAgent(self.client, self.cfg, self.tracker)
        self.researcher = ResearcherAgent(self.client, self.cfg, self.tracker)
        self.writer = WriterAgent(self.client, self.cfg, self.tracker)
        self.reviewer = ReviewerAgent(self.client, self.cfg, self.tracker)
        self.reviser = ReviserAgent(self.client, self.cfg, self.tracker)

    # ── Node functions (each takes and returns ResearchState) ──────────

    async def _plan(self, state: ResearchState) -> dict:
        plan = await self.planner.plan(state["query"])
        return {"plan": plan}

    async def _research(self, state: ResearchState) -> dict:
        sub_questions = state["plan"].get("sub_questions", [])
        results = await self.researcher.research_all(sub_questions)

        papers_ctx = "\n\n---\n\n".join(
            p.to_context_string() for p in self.researcher.all_papers)
        return {"research_results": results, "all_papers_context": papers_ctx}

    async def _research_parallel(self, state: ResearchState) -> dict:
        """V0.5: Run sub-question research concurrently."""
        sub_questions = state["plan"].get("sub_questions", [])
        print_stage("Parallel Research", f"Running {len(sub_questions)} sub-questions concurrently")

        tasks = [self.researcher.research(sq) for sq in sub_questions]
        results = await asyncio.gather(*tasks)

        papers_ctx = "\n\n---\n\n".join(
            p.to_context_string() for p in self.researcher.all_papers)
        return {"research_results": list(results), "all_papers_context": papers_ctx}

    async def _write(self, state: ResearchState) -> dict:
        report = await self.writer.write(
            state["query"], state["plan"], state["research_results"])
        return {"report": report}

    async def _review(self, state: ResearchState) -> dict:
        round_num = state.get("review_round", 0) + 1
        feedback = await self.reviewer.review(
            state["query"], state["report"],
            state.get("all_papers_context", ""), round_num)
        return {"review_feedback": feedback, "review_round": round_num}

    async def _revise(self, state: ResearchState) -> dict:
        round_num = state.get("review_round", 1)
        revised = await self.reviser.revise(
            state["report"], state["review_feedback"], round_num)
        return {"report": revised}

    # ── Conditional edge: should we revise or accept? ──────────────────

    def _should_revise(self, state: ResearchState) -> str:
        feedback = state.get("review_feedback", {})
        round_num = state.get("review_round", 0)
        max_rounds = state.get("max_review_rounds", self.cfg.max_review_rounds)

        if round_num >= max_rounds:
            print(f"  Max review rounds ({max_rounds}) reached. Finalizing.")
            return "accept"
        if self.reviewer.is_acceptable(feedback):
            print(f"  Report accepted (score: {feedback.get('overall_score', '?')})")
            return "accept"
        print(f"  Report needs revision (score: {feedback.get('overall_score', '?')})")
        return "revise"

    # ── Build workflow for each version ────────────────────────────────

    def build_v03(self) -> StateGraph:
        """V0.3: Linear pipeline — Planner → Researcher → Writer."""
        wf = StateGraph(ResearchState)
        wf.add_node("planner", self._plan)
        wf.add_node("researcher", self._research)
        wf.add_node("writer", self._write)

        wf.set_entry_point("planner")
        wf.add_edge("planner", "researcher")
        wf.add_edge("researcher", "writer")
        wf.add_edge("writer", END)
        return wf

    def build_v04(self) -> StateGraph:
        """V0.4: Adds review loop — Writer → Reviewer ↔ Reviser."""
        wf = StateGraph(ResearchState)
        wf.add_node("planner", self._plan)
        wf.add_node("researcher", self._research)
        wf.add_node("writer", self._write)
        wf.add_node("reviewer", self._review)
        wf.add_node("reviser", self._revise)

        wf.set_entry_point("planner")
        wf.add_edge("planner", "researcher")
        wf.add_edge("researcher", "writer")
        wf.add_edge("writer", "reviewer")
        wf.add_conditional_edges(
            "reviewer",
            self._should_revise,
            {"accept": END, "revise": "reviser"},
        )
        wf.add_edge("reviser", "reviewer")
        return wf

    def build_v05(self) -> StateGraph:
        """V0.5: Parallel research + review loop + model routing."""
        wf = StateGraph(ResearchState)
        wf.add_node("planner", self._plan)
        wf.add_node("researcher", self._research_parallel)
        wf.add_node("writer", self._write)
        wf.add_node("reviewer", self._review)
        wf.add_node("reviser", self._revise)

        wf.set_entry_point("planner")
        wf.add_edge("planner", "researcher")
        wf.add_edge("researcher", "writer")
        wf.add_edge("writer", "reviewer")
        wf.add_conditional_edges(
            "reviewer",
            self._should_revise,
            {"accept": END, "revise": "reviser"},
        )
        wf.add_edge("reviser", "reviewer")
        return wf

    # ── Run helpers ────────────────────────────────────────────────────

    async def run(self, query: str, version: str = "v05") -> str:
        """Build and execute the workflow for a given version."""
        builder_map = {
            "v03": self.build_v03,
            "v04": self.build_v04,
            "v05": self.build_v05,
        }
        builder = builder_map.get(version)
        if not builder:
            raise ValueError(f"Unknown version: {version}. Use v03, v04, v05.")

        wf = builder()
        chain = wf.compile()

        initial_state: ResearchState = {
            "query": query,
            "version": version,
            "review_round": 0,
            "max_review_rounds": self.cfg.max_review_rounds,
        }

        result = await chain.ainvoke(initial_state)
        report = result.get("report", "")

        print(f"\n{'='*60}")
        print(f"  Research complete! ({version})")
        print(self.tracker.summary())
        return report
