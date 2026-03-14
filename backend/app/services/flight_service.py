import httpx
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.models.models import Flight
from app.core.websocket_manager import manager

logger = logging.getLogger(__name__)

OPENSKY_URL = "https://opensky-network.org/api/states/all"

MILITARY_KEYWORDS = [
    "USAF", "USMC", "USN", "RAF", "IAF", "PAF", "RCH",
    "CASA", "NATO", "RJTT", "AERO", "DUKE", "DRAG",
    "BOMB", "HUNT", "VIPER", "EAGLE", "COBRA"
]

AIRCRAFT_CATEGORIES = {
    "ISR": ["RC135", "E8", "P8", "E3", "EP3", "U2"],
    "Bomber": ["B52", "B1", "B2", "TU95", "TU160"],
    "Fighter": ["F16", "F18", "F22", "F35", "SU27", "SU35"],
    "Tanker": ["KC135", "KC10", "IL78"],
    "Command": ["E4", "E6", "C32", "C40"],
    "VIP": ["C37", "C40", "VC25"],
}

def classify_aircraft(callsign: str, icao: str) -> tuple[str, bool]:
    if not callsign:
        return "Transport", False
    
    callsign_upper = callsign.upper().strip()
    
    is_military = any(kw in callsign_upper for kw in MILITARY_KEYWORDS)
    
    for category, codes in AIRCRAFT_CATEGORIES.items():
        if any(code in callsign_upper for code in codes):
            return category, True
    
    return "Transport", is_military

async def fetch_and_store_flights():
    logger.info("✈️ Fetching flights from OpenSky...")
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(OPENSKY_URL)
            
            if response.status_code != 200:
                logger.error(f"OpenSky returned {response.status_code}")
                return
            
            data = response.json()
            states = data.get("states", [])
            
            if not states:
                logger.warning("No flight states returned")
                return

        async with AsyncSessionLocal() as db:
            # Clear old flights
            await db.execute(text("DELETE FROM flights"))
            
            flights_added = 0
            military_count = 0

            for state in states[:500]:
                try:
                    callsign = state[1].strip() if state[1] else "UNKNOWN"
                    origin_country = state[2] or "Unknown"
                    longitude = state[5]
                    latitude = state[6]
                    altitude = int(state[7]) if state[7] else 0

                    if not latitude or not longitude:
                        continue

                    category, is_military = classify_aircraft(callsign, state[0])

                    flight = Flight(
                        callsign=callsign,
                        aircraft_type=callsign[:4] if callsign else "N/A",
                        category=category,
                        latitude=latitude,
                        longitude=longitude,
                        altitude=altitude,
                        origin_country=origin_country,
                        country=origin_country,
                        is_military=is_military
                    )
                    db.add(flight)
                    flights_added += 1
                    if is_military:
                        military_count += 1

                except Exception as e:
                    continue

            await db.commit()
            logger.info(f"✅ {flights_added} flights stored ({military_count} military)")

            # Push to frontend via WebSocket
            await manager.broadcast({
                "type": "flights_update",
                "count": flights_added,
                "military_count": military_count
            })

    except Exception as e:
        logger.error(f"❌ Flight fetch failed: {e}")