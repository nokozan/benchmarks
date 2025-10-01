package report

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

// BenchmarkResult holds results for one run
type BenchmarkResult struct {
	Size int     `json:"size"`
	Time float64 `json:"time"`
	Mean float64 `json:"mean"`
}

// Report holds the full schema
type Report struct {
	Language  string `json:"language"`
	Benchmark string `json:"benchmark"`
	// Results   map[string]BenchmarkResult `json:"results"`
	Results Results `json:"results"`
}

type Results struct {
	Normal  BenchmarkResult `json:"normal"`
	Extreme BenchmarkResult `json:"extreme"`
}

// Save writes the report into a JSON file
func Save(language, benchmark string, results map[string]BenchmarkResult) {
	report := Report{
		Language:  language,
		Benchmark: benchmark,
		Results: Results{
			Normal:  results["normal"],
			Extreme: results["extreme"],
		},
	}

	outDir := filepath.Join("benchmarks", "reports")
	_ = os.MkdirAll(outDir, os.ModePerm)

	reportPath := filepath.Join(outDir, fmt.Sprintf("%s_%s.json", language, benchmark))

	file, err := os.Create(reportPath)
	if err != nil {
		panic(err)
	}
	defer file.Close()

	encoder := json.NewEncoder(file)
	encoder.SetIndent("", "    ")
	if err := encoder.Encode(report); err != nil {
		panic(err)
	}

	fmt.Printf(" Report saved to %s\n", reportPath)
}
