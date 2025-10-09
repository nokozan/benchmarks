from setuptools import setup
from setuptools_rust import RustExtension, Binding

setup(
    name="rust_core",
    version="0.1.0",
    rust_extensions=[
        RustExtension(
            "rust_core",
            "rust_core/Cargo.toml",
            binding=Binding.PyO3,
        )
    ],
    packages=["rust_core"],
    zip_safe=False,
)
