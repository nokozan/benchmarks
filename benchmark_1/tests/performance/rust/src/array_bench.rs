use bench_utils::{BenchmarkResult, save_report};
use rand::Rng;
// use std::collections::HashMap;
use indexmap::IndexMap;
use std::time::Instant;

struct ArrayBenchmark {
    size: usize,
}

impl ArrayBenchmark {
    fn run(&self) -> BenchmarkResult {
        let mut rng = rand::rng();
        let arr: Vec<f64> = (0..self.size).map(|_| rng.random_range(0.0..1.0)).collect();

        let start = Instant::now();

        let mut sum = 0.0;
        for v in arr {
            sum += v.sqrt() + v.sin() * (1.0 + v).ln();
        }

        let elapsed = start.elapsed().as_secs_f64();
        let mean = sum / self.size as f64;

        BenchmarkResult {
            size: self.size,
            time: elapsed,
            mean,
        }
    }
}

fn main() {
    let normal = ArrayBenchmark { size: 1_000_000 }.run();
    let extreme = ArrayBenchmark { size: 100_000_000 }.run();

    let mut results = IndexMap::new();
    results.insert("normal".to_string(), normal);
    results.insert("extreme".to_string(), extreme);

    save_report("rust", "array_bench", results);
}
