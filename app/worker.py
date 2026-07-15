import asyncio, json, aio_pika

from app.config import settings
from app.db import init_db, SessionLocal
from app.models import EventDelivery
from app.cache import already_processed, mark_processed
from app.handlers import HANDLERS

CONSUMER = "analytics"

async def process(message: aio_pika.IncomingMessage):
    async with message.process(requeue=False):
        event = json.loads(message.body.decode())
        event_id = event["event_id"]

        if await already_processed(event_id, CONSUMER):
            return

        async with SessionLocal() as session:
            delivery = EventDelivery(
                event_id=event_id,
                consumer=CONSUMER,
                status="processing",
                attempts=1,
            )
            session.add(delivery)
            await session.commit()
            await session.refresh(delivery)

            try:
                await HANDLERS[CONSUMER](event)
                delivery.status = "completed"
                delivery.error = ""
                await mark_processed(event_id, CONSUMER)
            except Exception as exc:
                delivery.status = "failed"
                delivery.error = str(exc)
                raise
            finally:
                await session.commit()

async def main():
    await init_db()
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)

    exchange = await channel.declare_exchange("domain.events", aio_pika.ExchangeType.TOPIC, durable=True)
    dlx = await channel.declare_exchange("domain.dlx", aio_pika.ExchangeType.TOPIC, durable=True)

    queue = await channel.declare_queue(
        "analytics.events",
        durable=True,
        arguments={"x-dead-letter-exchange":"domain.dlx"},
    )
    await queue.bind(exchange, routing_key="#")
    await queue.consume(process)

    print("Event worker started")
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
