use pyo3::prelude::*;

#[pyfunction]
fn process(data: String) -> PyResult<String> {
    let transformed: String = data
        .chars()
        .map(|c| (c as u8 ^ 0b10101010) as char)
        .collect();
    Ok(transformed)
}

#[pymodule]
fn rust_core(py: Python, m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(process, m)?)?;
    Ok(())
}
