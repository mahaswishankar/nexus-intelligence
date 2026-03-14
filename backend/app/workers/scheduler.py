from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

async def start_scheduler():
    from app.services.flight_service import fetch_and_store_flights
    from app.services.news_service import fetch_and_store_news
    from app.services.whale_service import fetch_and_store_whales
    from app.services.india_service import fetch_and_store_india_data
    from app.services.market_service import fetch_and_store_markets

    scheduler.add_job(
        fetch_and_store_flights,
        IntervalTrigger(seconds=settings.FETCH_INTERVAL_SECONDS),
        id="fetch_flights",
        name="Fetch Military Flights",
        replace_existing=True
    )

    scheduler.add_job(
        fetch_and_store_news,
        IntervalTrigger(seconds=settings.FETCH_INTERVAL_SECONDS),
        id="fetch_news",
        name="Fetch Live News",
        replace_existing=True
    )

    scheduler.add_job(
        fetch_and_store_whales,
        IntervalTrigger(seconds=settings.FETCH_INTERVAL_SECONDS * 2),
        id="fetch_whales",
        name="Fetch Whale Trades",
        replace_existing=True
    )

    scheduler.add_job(
        fetch_and_store_india_data,
        IntervalTrigger(seconds=settings.FETCH_INTERVAL_SECONDS),
        id="fetch_india",
        name="Fetch India Market Data",
        replace_existing=True
    )

    scheduler.add_job(
        fetch_and_store_markets,
        IntervalTrigger(seconds=settings.FETCH_INTERVAL_SECONDS * 2),
        id="fetch_markets",
        name="Fetch Market Predictions",
        replace_existing=True
    )

    scheduler.start()
    logger.info("✅ All cron jobs scheduled")
    logger.info(f"📡 Fetching data every {settings.FETCH_INTERVAL_SECONDS}s")

async def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("🛑 Scheduler stopped")