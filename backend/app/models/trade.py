"""
Trade model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Numeric, Text, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class Trade(Base):
    """Trade model representing a single trading transaction."""

    __tablename__ = "trades"

    uuid = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
    )
    user_id = Column(
        PG_UUID(as_uuid=True),
        nullable=False,
    )
    strategy_id = Column(
        PG_UUID(as_uuid=True),
        nullable=True,
    )
    
    # Human-readable trade ID
    trade_id = Column(String(50), unique=True, nullable=False)
    
    # Basic trade information
    instrument = Column(String(50), nullable=False)
    underlying_symbol = Column(String(50), nullable=True)
    segment = Column(String(50), nullable=True)  # NSE, BSE, NFO, BFO, etc.
    strategy_name = Column(String(100), nullable=True)
    direction = Column(String(10), nullable=False)  # LONG or SHORT
    entry_time = Column(DateTime(timezone=True), nullable=False)
    exit_time = Column(DateTime(timezone=True), nullable=True)
    
    # Pricing
    entry_price = Column(Numeric(19, 4), nullable=False)
    exit_price = Column(Numeric(19, 4), nullable=True)
    
    # Quantity and size
    quantity = Column(Numeric(19, 4), nullable=False)
    lot_size = Column(Numeric(19, 4), nullable=True)
    expiry_date = Column(String(20), nullable=True)  # For options
    strike_price = Column(Numeric(19, 4), nullable=True)
    option_type = Column(String(10), nullable=True)  # CE, PE, or NONE
    
    # P&L Calculations (stored for performance)
    gross_pl = Column(Numeric(19, 4), nullable=True)
    net_pl = Column(Numeric(19, 4), nullable=True)
    
    # Risk Management
    planned_risk = Column(Numeric(19, 4), nullable=True)
    stop_loss_price = Column(Numeric(19, 4), nullable=True)
    target_price = Column(Numeric(19, 4), nullable=True)
    planned_risk_reward_ratio = Column(Numeric(10, 2), nullable=True)
    actual_r_multiple = Column(Numeric(19, 4), nullable=True)
    max_adverse_excursion = Column(Numeric(19, 4), nullable=True)
    max_favorable_excursion = Column(Numeric(19, 4), nullable=True)
    
    # Trading costs
    brokerage = Column(Numeric(19, 4), nullable=False, default=0)
    stt = Column(Numeric(19, 4), nullable=False, default=0)
    exchange_transaction_charge = Column(Numeric(19, 4), nullable=False, default=0)
    gst = Column(Numeric(19, 4), nullable=False, default=0)
    sebi_charge = Column(Numeric(19, 4), nullable=False, default=0)
    stamp_duty = Column(Numeric(19, 4), nullable=False, default=0)
    other_charges = Column(Numeric(19, 4), nullable=False, default=0)
    total_charges = Column(Numeric(19, 4), nullable=False, default=0)
    
    # Status
    status = Column(String(20), nullable=False, default="OPEN")  # OPEN, CLOSED, SETTLED
    is_partial_exit = Column(Boolean, nullable=False, default=False)
    
    # Journal fields
    entry_reason = Column(Text, nullable=True)
    exit_reason = Column(Text, nullable=True)
    market_trend = Column(Text, nullable=True)
    support_resistance = Column(Text, nullable=True)
    market_conditions = Column(Text, nullable=True)
    confidence_level = Column(String(20), nullable=True)  # VERY_LOW, LOW, MODERATE, HIGH, VERY_HIGH
    lessons_learned = Column(Text, nullable=True)
    
    # Psychology - stored as JSON
    emotions = Column(JSON, nullable=True)  # List of emotion codes
    mistakes = Column(JSON, nullable=True)  # List of mistake codes
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )