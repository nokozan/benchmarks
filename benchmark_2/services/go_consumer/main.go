package main

import (
	"go_consumer/src"
	"log"
	"os"
	"strconv"
	"time"
)

func getenv(key, def string) string {
	v := os.Getenv(key)
	if v == "" {
		return def
	}
	return v
}

func getenvInt(key string, def int) int {
	v := os.Getenv(key)
	if v == "" {
		return def
	}
	n, err := strconv.Atoi(v)
	if err != nil {
		return def
	}
	return n
}

func main() {
	url := getenv("RABBIT_URL", "amqp://guest:guest@rabbitmq:5672/")
	queue := getenv("QUEUE_NAME", "events")
	port := getenv("METRICS_PORT", "9102")
	concurrency := getenvInt("CONSUMER_CONCURRENCY", 4)
	delay := getenvInt("PROCESSING_MS", 0)

	b := src.NewBroker(url, queue)
	if err := b.Connect(10, 2*time.Second); err != nil {
		log.Fatalf("Broker connect failed: %v", err)
	}
	defer b.Close()

	c := src.NewConsumer(b, concurrency, delay, port)
	if err := c.Start(); err != nil {
		log.Fatalf("Consumer stopped: %v", err)
	}
}
