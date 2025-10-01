use indexmap::IndexMap;
use serde::Serialize;
use std::fs;
use std::io::Write;
use std::path::Path;

#[derive(Serialize)]
pub struct BenchmarkResult {
    pub size: usize,
    pub time: f64,
    pub mean: f64,
}

#[derive(Serialize)]
pub struct Report {
    pub language: String,
    pub benchmark: String,
    pub results: IndexMap<String, BenchmarkResult>,
}

pub fn save_report(language: &str, benchmark: &str, results: IndexMap<String, BenchmarkResult>) {
    let report = Report {
        language: language.to_string(),
        benchmark: benchmark.to_string(),
        results,
    };

    let out_dir = Path::new("benchmarks/reports");
    fs::create_dir_all(out_dir).unwrap();

    let file_path = out_dir.join(format!("{}_{}.json", language, benchmark));
    let mut file = fs::File::create(file_path).unwrap();

    let json = serde_json::to_string_pretty(&report).unwrap();
    file.write_all(json.as_bytes()).unwrap();

    println!("Report saved.");
}
