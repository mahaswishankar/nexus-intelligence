from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import WhaleTrade

router = APIRouter()

@router.get("/")
async def get_whales(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(WhaleTrade).order_by(WhaleTrade.traded_at.desc()).limit(50)
    )
    trades = result.scalars().all()
    return [{"wallet": w.wallet_address, "label": w.label,
             "pnl": w.pnl_all_time, "win_rate": w.win_rate,
             "type": w.trade_type, "amount": w.amount_usd,
             "asset": w.asset} for w in trades]