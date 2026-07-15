from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import init_db, get_session
from app.models import EventRecord, EventDelivery
from app.schemas import EventCreate
from app.broker import publish_event

@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield

app = FastAPI(title="Python FastAPI Event Platform", version="1.0.0", lifespan=lifespan)

@app.get("/api/v1/health")
async def health():
    return {"status":"ok"}

@app.post("/api/v1/events", status_code=201)
async def create_event(
    payload: EventCreate,
    session: AsyncSession = Depends(get_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    if idempotency_key:
        existing = await session.scalar(
            select(EventRecord).where(EventRecord.idempotency_key == idempotency_key)
        )
        if existing:
            return {"id":str(existing.id),"status":existing.status}

    event = EventRecord(
        event_type=payload.event_type,
        version=payload.version,
        aggregate_id=payload.aggregate_id,
        payload=payload.payload,
        idempotency_key=idempotency_key,
    )
    session.add(event)
    await session.commit()
    await session.refresh(event)

    await publish_event(
        payload.event_type,
        {
            "event_id": str(event.id),
            "event_type": event.event_type,
            "version": event.version,
            "aggregate_id": event.aggregate_id,
            "payload": event.payload,
        },
    )

    return {"id":str(event.id),"status":event.status}

@app.get("/api/v1/events")
async def list_events(session: AsyncSession = Depends(get_session)):
    items = (await session.execute(select(EventRecord))).scalars().all()
    return [
        {
            "id":str(item.id),
            "event_type":item.event_type,
            "version":item.version,
            "aggregate_id":item.aggregate_id,
            "status":item.status,
        }
        for item in items
    ]

@app.get("/api/v1/events/{event_id}")
async def get_event(event_id: str, session: AsyncSession = Depends(get_session)):
    event = await session.get(EventRecord, event_id)
    if not event:
        raise HTTPException(404,"Event not found")
    deliveries = (
        await session.execute(
            select(EventDelivery).where(EventDelivery.event_id == event.id)
        )
    ).scalars().all()
    return {
        "id":str(event.id),
        "event_type":event.event_type,
        "version":event.version,
        "aggregate_id":event.aggregate_id,
        "payload":event.payload,
        "deliveries":[
            {
                "consumer":d.consumer,
                "status":d.status,
                "attempts":d.attempts,
                "error":d.error,
            }
            for d in deliveries
        ],
    }

@app.post("/api/v1/events/{event_id}/replay")
async def replay_event(event_id: str, session: AsyncSession = Depends(get_session)):
    event = await session.get(EventRecord, event_id)
    if not event:
        raise HTTPException(404,"Event not found")
    await publish_event(
        event.event_type,
        {
            "event_id":str(event.id),
            "event_type":event.event_type,
            "version":event.version,
            "aggregate_id":event.aggregate_id,
            "payload":event.payload,
            "replay":True,
        },
    )
    return {"replayed":True,"event_id":str(event.id)}
