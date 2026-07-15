import asyncio

async def analytics_handler(event: dict) -> dict:
    await asyncio.sleep(0.05)
    return {"consumer":"analytics","processed":True,"event_type":event["event_type"]}

async def audit_handler(event: dict) -> dict:
    await asyncio.sleep(0.05)
    return {"consumer":"audit","processed":True,"aggregate_id":event["aggregate_id"]}

HANDLERS = {
    "analytics": analytics_handler,
    "audit": audit_handler,
}
