from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import IndiaState

router = APIRouter()

@router.get("/")
async def get_india_states(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IndiaState).order_by(IndiaState.risk_score.desc())
    )
    states = result.scalars().all()
    return [{"state": s.state_name, "risk_score": s.risk_score,
             "risk_level": s.risk_level, "sector": s.dominant_sector,
             "nse_impact": s.nse_impact_score, "bse_impact": s.bse_impact_score,
             "latest_event": s.latest_event} for s in states]

@router.get("/{state_name}")
async def get_state_detail(state_name: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IndiaState).where(IndiaState.state_name == state_name)
    )
    state = result.scalar_one_or_none()
    if not state:
        return {"error": "State not found"}
    return {"state": state.state_name, "risk_score": state.risk_score,
            "risk_level": state.risk_level, "sector": state.dominant_sector,
            "nse_impact": state.nse_impact_score, "bse_impact": state.bse_impact_score,
            "latest_event": state.latest_event}