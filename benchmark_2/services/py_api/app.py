import os
import json
import time
import asyncio
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import aio_pika
from aio_pika import Message, DeliveryMode
from aio_pika.abc import AbstractRobustConnection, AbstractChannel, AbstractQueue
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
from starlette.responses import Response

# ────────────────────────────────────────────────────────────────────────────────
# Environment
# ────────────────────────────────────────────────────────────────────────────────
RABBIT_URL = os.getenv("RABBIT_URL", "amqp://guest:guest@rabbitmq:5672/")
QUEUE_NAME = os.getenv("QUEUE_NAME", "events")

# ────────────────────────────────────────────────────────────────────────────────
# Metrics
# ────────────────────────────────────────────────────────────────────────────────
REQS = Counter("api_requests_total", "Total API requests", ["path"])
PUBS = Counter("api_published_total", "Messages published")
P_LAT = Histogram("api_publish_latency_seconds", "Publish latency in seconds")
INFLIGHT = Gauge("api_inflight_requests", "Number of in-flight requests")


# ────────────────────────────────────────────────────────────────────────────────
# Pydantic request model
# ────────────────────────────────────────────────────────────────────────────────
class IngestReq(BaseModel):
    n: int = Field(1, ge=1, le=100000)
    payload: Optional[str] = Field(None, description="opaque data")


# ────────────────────────────────────────────────────────────────────────────────
# Broker abstraction
# ────────────────────────────────────────────────────────────────────────────────
class Broker:
    def __init__(self):
        self.conn: Optional[AbstractRobustConnection] = None
        self.chan: Optional[AbstractChannel] = None
        self.queue: Optional[AbstractQueue] = None

    async def start(self):
        """Initialize RabbitMQ connection and queue."""
        self.conn = await aio_pika.connect_robust(RABBIT_URL)
        self.chan = await self.conn.channel(publisher_confirms=True)
        await self.chan.set_qos(prefetch_count=256)
        self.queue = await self.chan.declare_queue(QUEUE_NAME, durable=True)

    async def publish(self, body: bytes):
        """Publish a single message."""
        if not self.chan or not self.queue:
            raise RuntimeError("Broker not initialized")
        async with self.chan.transaction():
            await self.chan.default_exchange.publish(
                Message(body=body, delivery_mode=DeliveryMode.PERSISTENT),
                routing_key=self.queue.name,
            )

    async def close(self):
        if self.conn:
            await self.conn.close()


# ────────────────────────────────────────────────────────────────────────────────
# App lifespan (startup/shutdown)
# ────────────────────────────────────────────────────────────────────────────────
broker = Broker()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup with exponential backoff until RabbitMQ is ready
    delay = 2
    max_attempts = 8
    for i in range(max_attempts):
        try:
            await broker.start()
            print("✅ Broker connected.")
            break
        except Exception as e:
            print(f"⚠️  RabbitMQ not ready ({i+1}/{max_attempts}): {e}")
            await asyncio.sleep(delay)
            delay = min(delay * 2, 15)  # cap at 15s
    else:
        print("❌ Failed to connect to RabbitMQ after retries.")
        raise RuntimeError("RabbitMQ connection failed.")

    yield  # app runs

    # Graceful shutdown
    await broker.close()
    print("🔻 Broker connection closed.")


# ────────────────────────────────────────────────────────────────────────────────
# FastAPI Application
# ────────────────────────────────────────────────────────────────────────────────
app = FastAPI(title="Step2C API Producer", lifespan=lifespan)


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/ingest")
async def ingest(req: IngestReq):
    REQS.labels("/ingest").inc()
    INFLIGHT.inc()
    try:
        payload = {
            "ts": time.time_ns(),
            "payload": req.payload,
        }
        body = json.dumps(payload).encode()

        # Publish messages concurrently
        with P_LAT.time():
            await asyncio.gather(*(broker.publish(body) for _ in range(req.n)))

        PUBS.inc(req.n)
        return {"accepted": req.n}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))
    finally:
        INFLIGHT.dec()


# ────────────────────────────────────────────────────────────────────────────────
# Entry point (for local dev or Docker CMD)
# ────────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8080,
        workers=int(os.getenv("UVICORN_WORKERS", "2")),
    )
