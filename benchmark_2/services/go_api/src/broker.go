package src

import (
	"log"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

// Broker wraps RabbitMQ connection and channel.
type Broker struct {
	conn    *amqp.Connection
	channel *amqp.Channel
	queue   amqp.Queue
	url     string
	qName   string
}

func NewBroker(url, queue string) *Broker {
	return &Broker{url: url, qName: queue}
}

// Connect with retry
func (b *Broker) Connect(retries int, delay time.Duration) error {
	var err error
	for i := 0; i < retries; i++ {
		b.conn, err = amqp.Dial(b.url)
		if err == nil {
			break
		}
		log.Printf("⚠️ Broker connect retry %d/%d: %v", i+1, retries, err)
		time.Sleep(delay)
	}
	if err != nil {
		return err
	}
	b.channel, err = b.conn.Channel()
	if err != nil {
		return err
	}
	b.queue, err = b.channel.QueueDeclare(b.qName, true, false, false, false, nil)
	return err
}

func (b *Broker) Publish(body []byte) error {
	return b.channel.Publish(
		"", b.queue.Name, false, false,
		amqp.Publishing{
			DeliveryMode: amqp.Persistent,
			ContentType:  "application/json",
			Body:         body,
		})
}

func (b *Broker) Close() {
	if b.channel != nil {
		_ = b.channel.Close()
	}
	if b.conn != nil {
		_ = b.conn.Close()
	}
}
