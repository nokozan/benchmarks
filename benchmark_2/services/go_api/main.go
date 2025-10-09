package main

import (
	"go_api/src"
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
	port := getenv("PORT", "8081")

	b := src.NewBroker(url, queue)
	if err := b.Connect(10, 2*time.Second); err != nil {
		log.Fatalf("Failed to connect broker: %v", err)
	}
	defer b.Close()

	api := src.NewAPI(b, port)
	if err := api.Start(); err != nil {
		log.Fatalf("API stopped: %v", err)
	}
}
