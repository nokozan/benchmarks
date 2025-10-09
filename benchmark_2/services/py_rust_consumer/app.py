import asyncio
import time
import rust_core
from aio_pika import connect_robust, Message, IncomingMessage
from aio_pika.abc import AbstractIncomingMessage

from prometheus_client import Counter, Histogram, Gauge, start_http_server

MSG_TOTAL = Counter("consumer_messages_total", "Total messages consumed")
LATENCY = Histogram("consumer_end_to_end_seconds", "End-to-end latency (s)")
INFLIGHT = Gauge("consumer_inflight", "Messages currently being processed")

RABBIT_URL = "amqp://guest:guest@rabbitmq:5672/"
QUEUE = "events"


async def handle_message(message: AbstractIncomingMessage) -> None:
    async with message.process():
        INFLIGHT.inc()
        start = time.perf_counter()

        # Simulate CPU-heavy work in Rust
        payload = message.body.decode()
        processed = rust_core.process(payload)

        LATENCY.observe(time.perf_counter() - start)
        INFLIGHT.dec()
        MSG_TOTAL.inc()

        print(f"[py_rust] processed: {processed}")


async def main():
    conn = await connect_robust(RABBIT_URL)
    channel = await conn.channel()
    queue = await channel.declare_queue(QUEUE, durable=True)
    print("[py_rust] waiting for messages...")
    await queue.consume(handle_message)
    await asyncio.Future()  # Run forever


if __name__ == "__main__":
    start_http_server(9103)  # Prometheus metrics
    asyncio.run(main())
