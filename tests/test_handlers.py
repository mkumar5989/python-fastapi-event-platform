import pytest
from app.handlers import HANDLERS

@pytest.mark.asyncio
async def test_analytics_handler():
    result = await HANDLERS["analytics"]({
        "event_type":"order.created",
        "aggregate_id":"order-1"
    })
    assert result["processed"] is True
