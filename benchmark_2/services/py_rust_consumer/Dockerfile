# --- Stage 1: build the Rust extension ---
FROM python:3.11-slim AS builder

WORKDIR /app

# Install Rust and maturin
RUN apt-get update && apt-get install -y curl gcc pkg-config libssl-dev && \
    curl https://sh.rustup.rs -sSf | bash -s -- -y && \
    . "$HOME/.cargo/env" && \
    pip install maturin==1.6.0

# Copy project files
COPY rust_core ./rust_core

# Build Rust → Python wheel
RUN . "$HOME/.cargo/env" && maturin build --release -m rust_core/Cargo.toml

# --- Stage 2: minimal runtime image ---
FROM python:3.11-slim

WORKDIR /app

# Copy wheel from builder
COPY --from=builder /app/rust_core/target/wheels/*.whl .

# Install the built wheel and Python deps
RUN pip install *.whl && rm *.whl
COPY app.py requirements.txt ./
RUN pip install -r requirements.txt

EXPOSE 9103
CMD ["python", "app.py"]
