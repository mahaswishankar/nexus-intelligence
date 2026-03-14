from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import MarketPrediction

router = APIRouter()

@router.get("/")
async def get_markets(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(MarketPrediction).order_by(
            MarketPrediction.detected_at.desc()
        ).limit(50)
    )
    markets = result.scalars().all()
    return [{"question": m.question, "source": m.source,
             "yes_prob": m.yes_probability, "no_prob": m.no_probability,
             "volume": m.volume_usd, "peak_price": m.peak_price,
             "current_price": m.current_price} for m in markets]