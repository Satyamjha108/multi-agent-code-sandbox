"""Reproducible benchmark runner for Multi-Agent Code Sandbox."""

from __future__ import annotations

import json
import sys
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.eval_humaneval_subset import run_eval


def main() -> None:
    tracemalloc.start()
    run_eval()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    results_path = ROOT / "benchmarks" / "results.json"
    data = json.loads(results_path.read_text(encoding="utf-8"))
    data["peak_memory_mb"] = round(peak_bytes / (1024 * 1024), 3)
    results_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k != "details"}, indent=2))


if __name__ == "__main__":
    main()
