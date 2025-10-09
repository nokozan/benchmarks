package src

import (
	"log"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

// Broker abstracts RabbitMQ connection and consumption.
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

// Connect with retry logic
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
	if err != nil {
		return err
	}
	return b.channel.Qos(256, 0, false)
}

// Consume returns a channel of deliveries
func (b *Broker) Consume() (<-chan amqp.Delivery, error) {
	return b.channel.Consume(b.queue.Name, "", false, false, false, false, nil)
}

func (b *Broker) Ack(d amqp.Delivery) { _ = d.Ack(false) }

func (b *Broker) Close() {
	if b.channel != nil {
		_ = b.channel.Close()
	}
	if b.conn != nil {
		_ = b.conn.Close()
	}
}
