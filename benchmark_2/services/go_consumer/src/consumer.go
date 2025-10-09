package src

import (
	"encoding/json"
	"log"
	"net/http"
	"sync"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"
	amqp "github.com/rabbitmq/amqp091-go"
)

type Consumer struct {
	broker      *Broker
	concurrency int
	delayMs     int
	port        string

	msgCounter prometheus.Counter
	latency    prometheus.Histogram
	inflight   prometheus.Gauge
}

func NewConsumer(b *Broker, c, delay int, port string) *Consumer {
	msgCounter := prometheus.NewCounter(prometheus.CounterOpts{
		Name: "consumer_messages_total",
		Help: "Total messages consumed.",
	})
	latency := prometheus.NewHistogram(prometheus.HistogramOpts{
		Name:    "consumer_end_to_end_seconds",
		Help:    "Latency from publish to consume.",
		Buckets: prometheus.DefBuckets,
	})
	inflight := prometheus.NewGauge(prometheus.GaugeOpts{
		Name: "consumer_inflight",
		Help: "Messages currently being processed.",
	})
	prometheus.MustRegister(msgCounter, latency, inflight)

	return &Consumer{b, c, delay, port, msgCounter, latency, inflight}
}

func (c *Consumer) Start() error {
	http.Handle("/metrics", promhttp.Handler())
	go func() {
		log.Printf("📊 Metrics server on :%s", c.port)
		log.Fatal(http.ListenAndServe(":"+c.port, nil))
	}()

	msgs, err := c.broker.Consume()
	if err != nil {
		return err
	}

	log.Printf("🐹 Go Consumer started: concurrency=%d, delay=%dms", c.concurrency, c.delayMs)
	wg := &sync.WaitGroup{}
	for i := 0; i < c.concurrency; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for m := range msgs {
				c.process(m)
			}
		}()
	}
	wg.Wait()
	return nil
}

func (c *Consumer) process(m amqp.Delivery) {
	c.inflight.Inc()
	defer c.inflight.Dec()
	defer c.broker.Ack(m)

	var msg struct {
		Ts int64 `json:"ts"`
	}
	if err := json.Unmarshal(m.Body, &msg); err == nil && msg.Ts > 0 {
		lat := float64(time.Now().UnixNano()-msg.Ts) / 1e9
		c.latency.Observe(lat)
	}
	if c.delayMs > 0 {
		time.Sleep(time.Duration(c.delayMs) * time.Millisecond)
	}
	c.msgCounter.Inc()
}
