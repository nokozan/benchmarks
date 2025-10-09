import os
import time
import asyncio
import aio_pika
from prometheus_client import Counter, Histogram, Gauge, start_http_server


RABBIT_URL = os.getenv("RABBIT_URL", "amqp://guest:guest@rabbitmq:5672/")
QUEUE_NAME = os.getenv("QUEUE_NAME", "events")
CONCURRENCY = int(os.getenv("CONSUMER_CONCURRENCY", "1"))
PROC_MS = int(os.getenv("PROCESSING_MS", "0"))
METRICS_PORT = int(os.getenv("METRICS_PORT", "9101"))


CONSUMED = Counter("consumer_messages_total", "Messages consumed")
LAT = Histogram("consumer_end_to_end_seconds", "End-to-end latency (now - ts)")
INPROC = Gauge("consumer_inflight", "Messages being processed")


async def handle(msg: aio_pika.abc.AbstractIncomingMessage):
    global PROC_MS
    async with msg.process(requeue=False):
        INPROC.inc()
        try:
            ts_ns = 0
            try:
                import json

                body = json.loads(msg.body)
                ts_ns = int(body.get("ts", 0))
            except Exception:
                pass
                if ts_ns:
                    LAT.observe((time.time_ns() - ts_ns) / 1e9)
                if PROC_MS > 0:
                    await asyncio.sleep(PROC_MS / 1000)
                CONSUMED.inc()
        finally:
            INPROC.dec()


async def main():
    start_http_server(METRICS_PORT)
    conn = await aio_pika.connect_robust(RABBIT_URL)
    chan = await conn.channel()
    await chan.set_qos(prefetch_count=CONCURRENCY * 256)
    queue = await chan.declare_queue(QUEUE_NAME, durable=True)
    await queue.consume(handle, no_ack=False)
    await asyncio.Future()  # run forever


if __name__ == "__main__":
    asyncio.run(main())
