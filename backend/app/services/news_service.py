import httpx
import logging
from textblob import TextBlob
from app.core.database import AsyncSessionLocal
from app.models.models import Signal
from app.core.config import settings
from app.core.websocket_manager import manager

logger = logging.getLogger(__name__)

NEWS_URL = "https://newsapi.org/v2/top-headlines"

HIGH_RISK_KEYWORDS = [
    "war", "attack", "missile", "nuclear", "bomb", "troops",
    "invasion", "conflict", "strike", "explosion", "coup",
    "sanctions", "crisis", "terror", "threat", "military"
]

INDIA_KEYWORDS = [
    "india", "modi", "delhi", "mumbai", "sensex", "nifty",
    "rbi", "sebi", "rupee", "bse", "nse", "maharashtra",
    "karnataka", "gujarat", "rajasthan", "punjab", "kerala"
]

CATEGORIES = {
    "geopolitics": ["war", "military", "nato", "sanctions", "conflict", "troops"],
    "finance": ["market", "stock", "economy", "gdp", "inflation", "fed", "rate"],
    "crypto": ["bitcoin", "crypto", "ethereum", "blockchain", "defi", "token"],
    "india": ["india", "sensex", "nifty", "rbi", "sebi", "rupee", "modi"],
    "energy": ["oil", "gas", "opec", "energy", "petroleum", "crude"],
}

def calculate_sentiment(text: str) -> float:
    try:
        blob = TextBlob(text)
        return round(blob.sentiment.polarity, 3)
    except:
        return 0.0

def calculate_risk(title: str, description: str) -> tuple[float, str]:
    text = f"{title} {description}".lower()
    
    risk_count = sum(1 for kw in HIGH_RISK_KEYWORDS if kw in text)
    risk_score = min(risk_count * 15.0, 100.0)
    
    if risk_score >= 70:
        severity = "critical"
    elif risk_score >= 40:
        severity = "high"
    elif risk_score >= 15:
        severity = "low"
    else:
        severity = "low"
    
    return risk_score, severity

def detect_category(text: str) -> str:
    text_lower = text.lower()
    for category, keywords in CATEGORIES.items():
        if any(kw in text_lower for kw in keywords):
            return category
    return "world"

def detect_country(text: str) -> str:
    countries = {
        "india": "IN", "china": "CN", "russia": "RU",
        "usa": "US", "america": "US", "iran": "IR",
        "pakistan": "PK", "israel": "IL", "ukraine": "UA",
        "france": "FR", "germany": "DE", "uk": "GB"
    }
    text_lower = text.lower()
    for country, code in countries.items():
        if country in text_lower:
            return code
    return "GLOBAL"

def detect_india_state(text: str) -> str:
    states = {
        "maharashtra": "Maharashtra", "mumbai": "Maharashtra",
        "delhi": "Delhi", "karnataka": "Karnataka",
        "bangalore": "Karnataka", "bengaluru": "Karnataka",
        "gujarat": "Gujarat", "rajasthan": "Rajasthan",
        "punjab": "Punjab", "kerala": "Kerala",
        "tamil nadu": "Tamil Nadu", "chennai": "Tamil Nadu",
        "telangana": "Telangana", "hyderabad": "Telangana",
        "west bengal": "West Bengal", "kolkata": "West Bengal",
        "uttar pradesh": "Uttar Pradesh", "bihar": "Bihar",
        "madhya pradesh": "Madhya Pradesh"
    }
    text_lower = text.lower()
    for keyword, state in states.items():
        if keyword in text_lower:
            return state
    return None

async def fetch_and_store_news():
    logger.info("📰 Fetching live news...")
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(NEWS_URL, params={
                "apiKey": settings.NEWS_API_KEY,
                "language": "en",
                "pageSize": 50,
                "category": "general"
            })

            if response.status_code != 200:
                logger.error(f"NewsAPI returned {response.status_code}")
                return

            articles = response.json().get("articles", [])

        async with AsyncSessionLocal() as db:
            signals_added = 0
            india_signals = 0

            for article in articles:
                try:
                    title = article.get("title", "") or ""
                    description = article.get("description", "") or ""
                    source = article.get("source", {}).get("name", "Unknown")

                    if not title or title == "[Removed]":
                        continue

                    full_text = f"{title} {description}"
                    sentiment = calculate_sentiment(full_text)
                    risk_score, severity = calculate_risk(title, description)
                    category = detect_category(full_text)
                    country = detect_country(full_text)
                    state = detect_india_state(full_text)

                    signal = Signal(
                        title=title,
                        source=source,
                        category=category,
                        severity=severity,
                        sentiment_score=sentiment,
                        risk_score=risk_score,
                        country=country,
                        state=state
                    )
                    db.add(signal)
                    signals_added += 1

                    if country == "IN" or state:
                        india_signals += 1

                except Exception as e:
                    continue

            await db.commit()
            logger.info(f"✅ {signals_added} signals stored ({india_signals} India)")

            await manager.broadcast({
                "type": "signals_update",
                "count": signals_added,
                "india_count": india_signals
            })

    except Exception as e:
        logger.error(f"❌ News fetch failed: {e}")