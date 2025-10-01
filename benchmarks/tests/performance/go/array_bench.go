package main

import (
	report "benchmarks/benchmarks/utils/go"
	"math"
	"math/rand/v2"
	"time"
)

type ArrayBenchmark struct {
	Size int
}

func (b ArrayBenchmark) Run() report.BenchmarkResult {
	arr := make([]float64, b.Size)
	for i := range arr {
		arr[i] = rand.Float64()
	}

	start := time.Now()

	sum := 0.0
	for _, v := range arr {
		sum += math.Sqrt(v) + math.Sin(v)*math.Log1p(v)
	}

	elapsed := time.Since(start).Seconds()
	mean := sum / float64(len(arr))

	return report.BenchmarkResult{
		Size: b.Size,
		Time: elapsed,
		Mean: mean,
	}

}

func main() {

	normal := ArrayBenchmark{Size: 1_000_000}.Run()
	extreme := ArrayBenchmark{Size: 100_000_000}.Run()

	results := map[string]report.BenchmarkResult{
		"normal":  normal,
		"extreme": extreme,
	}

	report.Save("go", "array_bench", results)
}
