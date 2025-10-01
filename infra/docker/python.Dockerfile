FROM python:3.12-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir pytest pytest-benchmark flake8 mypy black numpy pandas

CMD ["pytest", "--version"]