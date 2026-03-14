from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.websocket_manager import manager
from app.core.database import AsyncSessionLocal
from app.models.models import Flight, Signal, IndiaState
from sqlalchemy import select
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial data snapshot on connect
        async with AsyncSessionLocal() as db:
            flights = await db.execute(
                select(Flight).limit(100)
            )
            signals = await db.execute(
                select(Signal).order_by(Signal.detected_at.desc()).limit(50)
            )
            india_states = await db.execute(
                select(IndiaState).order_by(IndiaState.risk_score.desc())
            )

            await manager.send_personal({
                "type": "initial_data",
                "flights": [
                    {
                        "callsign": f.callsign,
                        "lat": f.latitude,
                        "lng": f.longitude,
                        "altitude": f.altitude,
                        "category": f.category,
                        "is_military": f.is_military,
                        "country": f.country
                    }
                    for f in flights.scalars().all()
                ],
                "signals": [
                    {
                        "title": s.title,
                        "source": s.source,
                        "category": s.category,
                        "severity": s.severity,
                        "risk_score": s.risk_score,
                        "country": s.country,
                        "state": s.state
                    }
                    for s in signals.scalars().all()
                ],
                "india_states": [
                    {
                        "state": i.state_name,
                        "risk_score": i.risk_score,
                        "risk_level": i.risk_level,
                        "sector": i.dominant_sector,
                        "nse_impact": i.nse_impact_score,
                        "latest_event": i.latest_event
                    }
                    for i in india_states.scalars().all()
                ]
            }, websocket)

        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            logger.info(f"📨 Received from client: {message}")

    except WebSocketDisconnect:
        manager.disconnect(websocket)