"""Evaluation script — runs all test queries across all versions and compares.

Usage:
    python -m evaluation.evaluate --versions v01 v02 v03 v04 v05

Metrics:
- Paper mention rate: how many expected papers are mentioned in the report
- Report length: word count
- Has methodology table: boolean
- Has timeline section: boolean
- Cost: total API cost
"""

import argparse
import asyncio
import json
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_test_queries() -> list[dict]:
    path = os.path.join(os.path.dirname(__file__), "test_queries.json")
    with open(path) as f:
        return json.load(f)


def evaluate_report(report: str, expected_papers: list[str]) -> dict:
    """Compute evaluation metrics for a single report."""
    report_lower = report.lower()

    mentioned = [p for p in expected_papers if p.lower() in report_lower]
    mention_rate = len(mentioned) / len(expected_papers) if expected_papers else 0

    word_count = len(report.split())
    has_table = "|" in report and "---" in report
    has_timeline = any(kw in report_lower for kw in ["timeline", "chronolog", "evolution", "history"])

    return {
        "mention_rate": round(mention_rate, 2),
        "mentioned_papers": mentioned,
        "missing_papers": [p for p in expected_papers if p not in mentioned],
        "word_count": word_count,
        "has_methodology_table": has_table,
        "has_timeline": has_timeline,
    }


async def run_evaluation(versions: list[str], query_ids: list[str] | None = None):
    queries = load_test_queries()
    if query_ids:
        queries = [q for q in queries if q["id"] in query_ids]

    results = {}

    for v in versions:
        print(f"\n{'='*60}")
        print(f"  Evaluating version: {v}")
        print(f"{'='*60}")

        results[v] = []

        for tq in queries:
            print(f"\n  Running: {tq['id']} — {tq['query'][:60]}...")

            try:
                if v == "v01":
                    from paperpilot.v01_baseline import run
                elif v == "v02":
                    from paperpilot.v02_rag import run
                elif v == "v03":
                    from paperpilot.v03_multi_agent import run
                elif v == "v04":
                    from paperpilot.v04_review import run
                elif v == "v05":
                    from paperpilot.v05_optimized import run

                report = await run(tq["query"])
                metrics = evaluate_report(report, tq["expected_papers"])
                metrics["query_id"] = tq["id"]
                metrics["version"] = v
                results[v].append(metrics)

                print(f"    Mention rate: {metrics['mention_rate']}")
                print(f"    Word count: {metrics['word_count']}")
            except Exception as e:
                print(f"    ERROR: {e}")
                results[v].append({"query_id": tq["id"], "version": v, "error": str(e)})

    # Print comparison table
    print(f"\n\n{'='*80}")
    print("  EVALUATION SUMMARY")
    print(f"{'='*80}")
    header = f"{'Version':<8} {'Query':<6} {'Mention%':<10} {'Words':<8} {'Table':<7} {'Timeline':<9}"
    print(header)
    print("-" * len(header))

    for v in versions:
        for m in results[v]:
            if "error" in m:
                print(f"{v:<8} {m['query_id']:<6} ERROR: {m['error']}")
            else:
                print(f"{v:<8} {m['query_id']:<6} {m['mention_rate']:<10.0%} "
                      f"{m['word_count']:<8} {'Yes' if m['has_methodology_table'] else 'No':<7} "
                      f"{'Yes' if m['has_timeline'] else 'No':<9}")

    # Save results
    out_path = os.path.join(os.path.dirname(__file__), "results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n  Results saved to: {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--versions", nargs="+", default=["v01", "v05"])
    parser.add_argument("--queries", nargs="+", default=None)
    args = parser.parse_args()
    asyncio.run(run_evaluation(args.versions, args.queries))


if __name__ == "__main__":
    main()
