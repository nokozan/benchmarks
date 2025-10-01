FROM rust:1.81

WORKDIR /app
COPY . /app

CMD ["rustc", "--version"]
