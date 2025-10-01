"""
Report Aggregator & Visualizer
------------------------------
- Loads JSON reports from all languages
- Combines results into a unified structure
- Generates bar charts for Normal vs Extreme performance
"""

import json
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, Any


REPORTS_DIR = Path("benchmarks/reports")
OUTPUT_DIR = Path("benchmarks/reports/combined")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_reports(benchmark: str) -> Dict[str, Any]:
    """Load all reports for a given benchmark (Python, Go, Rust)."""
    results = {}
    for file in REPORTS_DIR.glob(f"*_{benchmark}.json"):
        with open(file, "r") as f:
            data = json.load(f)
            lang = data["language"]
            results[lang] = data["results"]
    return results


def make_chart(benchmark: str, results: Dict[str, Any]) -> None:
    """Generate comparison chart for Normal vs Extreme."""
    languages = list(results.keys())

    normal_times = [results[lang]["normal"]["time"] for lang in languages]
    extreme_times = [results[lang]["extreme"]["time"] for lang in languages]

    x = range(len(languages))
    width = 0.35

    plt.figure(figsize=(8, 5))
    plt.bar([i - width / 2 for i in x], normal_times, width, label="Normal")
    plt.bar([i + width / 2 for i in x], extreme_times, width, label="Extreme")

    plt.xticks(x, languages)
    plt.ylabel("Time (seconds)")
    plt.title(f"{benchmark.capitalize()} Benchmark - Normal vs Extreme")
    plt.legend()

    output_path = OUTPUT_DIR / f"{benchmark}_comparison.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f" Chart saved to {output_path}")


def save_combined(benchmark: str, results: Dict[str, Any]) -> None:
    """Save combined results into one JSON file."""
    output_path = OUTPUT_DIR / f"{benchmark}_combined.json"
    with open(output_path, "w") as f:
        json.dump({"benchmark": benchmark, "languages": results}, f, indent=4)
    print(f" Combined JSON saved to {output_path}")


def aggregate(benchmark: str) -> None:
    """Main aggregation workflow."""
    results = load_reports(benchmark)
    if not results:
        print(f" No reports found for {benchmark}")
        return

    save_combined(benchmark, results)
    make_chart(benchmark, results)


if __name__ == "__main__":
    aggregate("array_bench")
