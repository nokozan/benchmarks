import json
from pathlib import Path
from typing import Dict, Any


def save_report(
    language: str, benchmark: str, results: Dict[str, Dict[str, Any]]
) -> str:
    """Save benchmark results into a structured JSON file."""
    out_dir = Path("benchmarks/reports")
    out_dir.mkdir(parents=True, exist_ok=True)

    report_path = out_dir / f"{language}_{benchmark}.json"

    payload: Dict[str, Any] = {
        "language": language,
        "benchmark": benchmark,
        "results": results,
    }

    with open(report_path, "w") as f:
        json.dump(payload, f, indent=4)

    print(f"✅ Report saved to {report_path}")
    return str(report_path)
