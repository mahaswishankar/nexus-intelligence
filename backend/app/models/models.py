from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.core.database import Base

class Signal(Base):
    __tablename__ = "signals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    source = Column(String)
    category = Column(String)
    severity = Column(String, default="low")
    sentiment_score = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)
    country = Column(String)
    state = Column(String)
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Flight(Base):
    __tablename__ = "flights"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    callsign = Column(String)
    aircraft_type = Column(String)
    category = Column(String, default="Transport")
    latitude = Column(Float)
    longitude = Column(Float)
    altitude = Column(Integer)
    country = Column(String)
    origin_country = Column(String)
    is_military = Column(Boolean, default=False)
    detected_at = Column(DateTime(timezone=True), server_default=func.now())


class WhaleTrade(Base):
    __tablename__ = "whale_trades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_address = Column(String, nullable=False)
    label = Column(String)
    pnl_all_time = Column(Float, default=0.0)
    win_rate = Column(Float, default=0.0)
    trade_type = Column(String)
    amount_usd = Column(Float)
    asset = Column(String)
    traded_at = Column(DateTime(timezone=True), server_default=func.now())


class IndiaState(Base):
    __tablename__ = "india_states"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    state_name = Column(String, nullable=False, unique=True)
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="low")
    dominant_sector = Column(String)
    nse_impact_score = Column(Float, default=0.0)
    bse_impact_score = Column(Float, default=0.0)
    latest_event = Column(Text)
    updated_at = Column(DateTime(timezone=True), server_default=func.now())


class MarketPrediction(Base):
    __tablename__ = "market_predictions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question = Column(String, nullable=False)
    source = Column(String)
    yes_probability = Column(Float, default=0.5)
    no_probability = Column(Float, default=0.5)
    volume_usd = Column(Float, default=0.0)
    detected_price = Column(Float)
    peak_price = Column(Float)
    current_price = Column(Float)
    seconds_to_move = Column(Integer)
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    plan = Column(String, default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    alert_type = Column(String)
    condition = Column(String)
    threshold = Column(String)
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())