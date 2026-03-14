import httpx
import logging
from app.core.database import AsyncSessionLocal
from app.models.models import IndiaState, Signal
from app.core.websocket_manager import manager
from sqlalchemy import select

logger = logging.getLogger(__name__)

INDIA_STATES = [
    {"name": "Maharashtra", "sector": "Finance/Banking", "cities": ["mumbai", "pune", "nagpur"]},
    {"name": "Delhi", "sector": "Politics/Services", "cities": ["delhi", "new delhi"]},
    {"name": "Karnataka", "sector": "Technology/IT", "cities": ["bangalore", "bengaluru", "mysore"]},
    {"name": "Gujarat", "sector": "Energy/Trade", "cities": ["ahmedabad", "surat", "vadodara"]},
    {"name": "Tamil Nadu", "sector": "Manufacturing", "cities": ["chennai", "coimbatore", "madurai"]},
    {"name": "Telangana", "sector": "Technology/Pharma", "cities": ["hyderabad", "secunderabad"]},
    {"name": "West Bengal", "sector": "Trade/Industry", "cities": ["kolkata", "howrah"]},
    {"name": "Rajasthan", "sector": "Tourism/Mining", "cities": ["jaipur", "jodhpur", "udaipur"]},
    {"name": "Uttar Pradesh", "sector": "Agriculture/Industry", "cities": ["lucknow", "kanpur", "agra", "varanasi"]},
    {"name": "Punjab", "sector": "Agriculture", "cities": ["chandigarh", "amritsar", "ludhiana"]},
    {"name": "Kerala", "sector": "Tourism/IT", "cities": ["kochi", "thiruvananthapuram", "kozhikode"]},
    {"name": "Madhya Pradesh", "sector": "Agriculture/Mining", "cities": ["bhopal", "indore", "gwalior"]},
    {"name": "Andhra Pradesh", "sector": "Agriculture/Tech", "cities": ["visakhapatnam", "vijayawada"]},
    {"name": "Bihar", "sector": "Agriculture", "cities": ["patna", "gaya"]},
    {"name": "Haryana", "sector": "Industry/Agriculture", "cities": ["gurugram", "faridabad", "gurgaon"]},
    {"name": "Odisha", "sector": "Mining/Steel", "cities": ["bhubaneswar", "cuttack"]},
    {"name": "Jharkhand", "sector": "Mining/Steel", "cities": ["ranchi", "jamshedpur"]},
    {"name": "Assam", "sector": "Tea/Oil", "cities": ["guwahati", "dibrugarh"]},
    {"name": "Himachal Pradesh", "sector": "Tourism/Hydro", "cities": ["shimla", "manali"]},
    {"name": "Uttarakhand", "sector": "Tourism/Hydro", "cities": ["dehradun", "haridwar"]},
    {"name": "Chhattisgarh", "sector": "Mining/Steel", "cities": ["raipur", "bhilai"]},
    {"name": "Goa", "sector": "Tourism/Mining", "cities": ["panaji", "goa"]},
    {"name": "Jammu & Kashmir", "sector": "Tourism/Defence", "cities": ["srinagar", "jammu"]},
    {"name": "Manipur", "sector": "Agriculture", "cities": ["imphal"]},
    {"name": "Meghalaya", "sector": "Tourism/Mining", "cities": ["shillong"]},
    {"name": "Tripura", "sector": "Agriculture", "cities": ["agartala"]},
    {"name": "Nagaland", "sector": "Agriculture", "cities": ["kohima"]},
    {"name": "Sikkim", "sector": "Tourism/Hydro", "cities": ["gangtok"]},
]

SECTOR_TO_NSE = {
    "Finance/Banking": ["HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK"],
    "Technology/IT": ["TCS", "INFY", "WIPRO", "HCLTECH"],
    "Energy/Trade": ["RELIANCE", "ONGC", "BPCL", "IOC"],
    "Manufacturing": ["TATAMOTORS", "MARUTI", "BAJAJ-AUTO"],
    "Technology/Pharma": ["SUNPHARMA", "DRREDDY", "CIPLA"],
    "Agriculture": ["UPL", "PIDILITIND", "CHAMBLFERT"],
    "Mining/Steel": ["TATASTEEL", "JSWSTEEL", "HINDALCO"],
    "Tourism/IT": ["INFY", "TCS", "MPHASIS"],
}

async def fetch_india_market_data():
    logger.info("🇮🇳 Fetching India market data...")
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            sensex = await client.get(
                "https://query1.finance.yahoo.com/v8/finance/chart/%5EBSESN",
                headers={"User-Agent": "Mozilla/5.0"}
            )
            nifty = await client.get(
                "https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI",
                headers={"User-Agent": "Mozilla/5.0"}
            )

        sensex_price = 0.0
        nifty_price = 0.0

        if sensex.status_code == 200:
            sensex_data = sensex.json()
            sensex_price = sensex_data["chart"]["result"][0]["meta"]["regularMarketPrice"]

        if nifty.status_code == 200:
            nifty_data = nifty.json()
            nifty_price = nifty_data["chart"]["result"][0]["meta"]["regularMarketPrice"]

        logger.info(f"📈 Sensex: {sensex_price} | Nifty: {nifty_price}")
        return sensex_price, nifty_price

    except Exception as e:
        logger.error(f"❌ India market fetch failed: {e}")
        return 0.0, 0.0

async def calculate_state_risk(state_info: dict, db) -> tuple[float, str, str]:
    state_name = state_info["name"]
    cities = state_info["cities"]

    result = await db.execute(
        select(Signal).where(
            Signal.country == "IN"
        ).order_by(Signal.detected_at.desc()).limit(100)
    )
    signals = result.scalars().all()

    risk_scores = []
    latest_event = None

    for signal in signals:
        title_lower = (signal.title or "").lower()
        if any(city in title_lower for city in cities) or state_name.lower() in title_lower:
            risk_scores.append(signal.risk_score or 0.0)
            if not latest_event:
                latest_event = signal.title

    if risk_scores:
        avg_risk = sum(risk_scores) / len(risk_scores)
    else:
        avg_risk = 10.0

    if avg_risk >= 70:
        risk_level = "critical"
    elif avg_risk >= 40:
        risk_level = "high"
    elif avg_risk >= 15:
        risk_level = "medium"
    else:
        risk_level = "low"

    return round(avg_risk, 2), risk_level, latest_event or "No recent events"

async def fetch_and_store_india_data():
    logger.info("🇮🇳 Processing India state intelligence...")
    try:
        sensex_price, nifty_price = await fetch_india_market_data()

        async with AsyncSessionLocal() as db:
            for state_info in INDIA_STATES:
                try:
                    risk_score, risk_level, latest_event = await calculate_state_risk(state_info, db)

                    nse_impact = round(risk_score * 0.6, 2)
                    bse_impact = round(risk_score * 0.5, 2)

                    result = await db.execute(
                        select(IndiaState).where(
                            IndiaState.state_name == state_info["name"]
                        )
                    )
                    existing = result.scalar_one_or_none()

                    if existing:
                        existing.risk_score = risk_score
                        existing.risk_level = risk_level
                        existing.nse_impact_score = nse_impact
                        existing.bse_impact_score = bse_impact
                        existing.latest_event = latest_event
                        existing.dominant_sector = state_info["sector"]
                    else:
                        state = IndiaState(
                            state_name=state_info["name"],
                            risk_score=risk_score,
                            risk_level=risk_level,
                            dominant_sector=state_info["sector"],
                            nse_impact_score=nse_impact,
                            bse_impact_score=bse_impact,
                            latest_event=latest_event
                        )
                        db.add(state)

                except Exception as e:
                    logger.error(f"Error processing {state_info['name']}: {e}")
                    continue

            await db.commit()
            logger.info(f"✅ All 28 India states updated")

            await manager.broadcast({
                "type": "india_update",
                "sensex": sensex_price,
                "nifty": nifty_price,
                "states_updated": len(INDIA_STATES)
            })

    except Exception as e:
        logger.error(f"❌ India service failed: {e}")