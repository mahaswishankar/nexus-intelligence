from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import Flight

router = APIRouter()

@router.get("/")
async def get_flights(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Flight).limit(200))
    flights = result.scalars().all()
    return [{"callsign": f.callsign, "lat": f.latitude, "lng": f.longitude,
             "altitude": f.altitude, "category": f.category,
             "is_military": f.is_military, "country": f.country} for f in flights]

@router.get("/military")
async def get_military_flights(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Flight).where(Flight.is_military == True).limit(100)
    )
    flights = result.scalars().all()
    return [{"callsign": f.callsign, "lat": f.latitude, "lng": f.longitude,
             "category": f.category, "country": f.country} for f in flights]