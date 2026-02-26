"""Output formatting and file export utilities."""

import os
import json
from datetime import datetime


def save_report(report: str, query: str, output_dir: str = "outputs") -> str:
    """Save a research report to markdown file and return the file path."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c if c.isalnum() or c in "_ -" else "_" for c in query[:50])
    filename = f"{timestamp}_{safe_name}.md"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report)
    return filepath


def print_stage(stage: str, message: str):
    """Print a formatted stage message to console."""
    print(f"\n{'='*60}")
    print(f"  [{stage}] {message}")
    print(f"{'='*60}\n")
