"""PaperPilot CLI — Run any version of the research pipeline.

Usage:
    python main.py "your research topic" --version v01
    python main.py "your research topic" --version v02
    python main.py "your research topic" --version v03
    python main.py "your research topic" --version v04
    python main.py "your research topic" --version v05

Versions:
    v01  Naive baseline (single LLM call, no tools)
    v02  RAG with arXiv search
    v03  Multi-agent (Planner + Researcher + Writer)
    v04  Review loop (+ Reviewer + Reviser)
    v05  Optimized (parallel research, model routing, cost tracking)
"""

import argparse
import asyncio
import sys


def parse_args():
    parser = argparse.ArgumentParser(description="PaperPilot — Academic Paper Research Agent")
    parser.add_argument("query", help="Research topic or question")
    parser.add_argument(
        "--version", "-v",
        choices=["v01", "v02", "v03", "v04", "v05"],
        default="v05",
        help="Pipeline version to run (default: v05)",
    )
    return parser.parse_args()


async def run(query: str, version: str):
    if version == "v01":
        from paperpilot.v01_baseline import run as run_v01
        return await run_v01(query)
    elif version == "v02":
        from paperpilot.v02_rag import run as run_v02
        return await run_v02(query)
    elif version == "v03":
        from paperpilot.v03_multi_agent import run as run_v03
        return await run_v03(query)
    elif version == "v04":
        from paperpilot.v04_review import run as run_v04
        return await run_v04(query)
    elif version == "v05":
        from paperpilot.v05_optimized import run as run_v05
        return await run_v05(query)


def main():
    args = parse_args()
    print(f"\n  PaperPilot {args.version}")
    print(f"  Query: {args.query}\n")
    asyncio.run(run(args.query, args.version))


if __name__ == "__main__":
    main()
