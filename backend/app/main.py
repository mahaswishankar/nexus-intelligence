from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Nexus Intelligence...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables created")
    
    from app.workers.scheduler import start_scheduler
    await start_scheduler()
    logger.info("✅ Scheduler started")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Nexus Intelligence...")
    from app.workers.scheduler import stop_scheduler
    await stop_scheduler()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

from app.api import flights, signals, whales, india, markets, websocket
app.include_router(flights.router, prefix="/api/flights", tags=["flights"])
app.include_router(signals.router, prefix="/api/signals", tags=["signals"])
app.include_router(whales.router, prefix="/api/whales", tags=["whales"])
app.include_router(india.router, prefix="/api/india", tags=["india"])
app.include_router(markets.router, prefix="/api/markets", tags=["markets"])
app.include_router(websocket.router, tags=["websocket"])