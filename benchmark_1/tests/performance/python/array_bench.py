import numpy as np
import time
from typing import Any, Dict
import sys
from pathlib import Path
from benchmarks.utils.python.report import save_report
import random
import math


class ArrayBenchmark:
    def __init__(self, size: int):
        self.size = size
        self.results: Dict[str, Any] = {}

    def run(self) -> Dict[str, Any]:
        arr = np.random.rand(self.size)
        start = time.perf_counter()
        result = np.sqrt(arr) + np.sin(arr) * np.log1p(arr)
        elapsed = time.perf_counter() - start

        self.results = {
            "size": self.size,
            "time": round(elapsed, 6),
            "mean": float(result.mean()),
        }

        return self.results

    def run2(self) -> Dict[str, Any]:
        # generate random floats in [0,1)
        arr = [random.random() for _ in range(self.size)]

        start = time.perf_counter()
        result = [math.sqrt(x) + math.sin(x) * math.log1p(x) for x in arr]
        elapsed = time.perf_counter() - start

        mean_val = sum(result) / len(result)

        self.results = {
            "size": self.size,
            "time": round(elapsed, 6),
            "mean": float(mean_val),
        }

        return self.results


def run_benchmark() -> None:
    benchmark = ArrayBenchmark

    normal = benchmark(1_000_000).run2()
    extreme = benchmark(100_000_000).run2()

    results = {
        "normal": normal,
        "extreme": extreme,
    }

    save_report("python", "array_bench", results)


if __name__ == "__main__":
    run_benchmark()
