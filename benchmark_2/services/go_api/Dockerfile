# --- Stage 1: build ---
FROM golang:1.24-alpine AS builder
WORKDIR /app
COPY . .
RUN go mod tidy

RUN go build -o go_api main.go

# --- Stage 2: runtime ---
FROM alpine:3.19
WORKDIR /app
COPY --from=builder /app/go_api .
EXPOSE 8081
CMD ["./go_api"]
