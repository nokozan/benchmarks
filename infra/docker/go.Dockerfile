FROM golang:1.23

WORKDIR /app
COPY . /app

RUN go mod init benchmark || true

CMD ["go", "version"]