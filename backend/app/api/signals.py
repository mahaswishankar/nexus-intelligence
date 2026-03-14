from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import Signal

router = APIRouter()

@router.get("/")
async def get_signals(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Signal).order_by(Signal.detected_at.desc()).limit(50)
    )
    signals = result.scalars().all()
    return [{"title": s.title, "source": s.source, "category": s.category,
             "severity": s.severity, "risk_score": s.risk_score,
             "country": s.country, "state": s.state} for s in signals]

@router.get("/india")
async def get_india_signals(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Signal).where(Signal.country == "IN")
        .order_by(Signal.detected_at.desc()).limit(50)
    )
    signals = result.scalars().all()
    return [{"title": s.title, "source": s.source, "severity": s.severity,
             "risk_score": s.risk_score, "state": s.state} for s in signals]