"""
Strategy model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class Strategy(Base):
    """Strategy model representing a trading strategy."""

    __tablename__ = "strategies"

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
    
    # Strategy basics
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    is_default = Column(Boolean, nullable=False, default=False)
    version = Column(String(20), nullable=False, default="1.0")
    
    # Strategy conditions
    entry_conditions = Column(Text, nullable=True)
    exit_conditions = Column(Text, nullable=True)
    stop_loss_rules = Column(Text, nullable=True)
    target_rules = Column(Text, nullable=True)
    time_filters = Column(Text, nullable=True)  # e.g., "9:15 AM to 3:30 PM only"
    
    # Applicable instruments (JSON array)
    applicable_instruments = Column(JSON, nullable=False, default=lambda: ["NIFTY", "BANKNIFTY", "STOCK", "OPTION"])
    
    # Risk parameters (JSON)
    risk_parameters = Column(JSON, nullable=False, default=lambda: {})
    
    # Performance metrics (JSON)
    performance_metrics = Column(JSON, nullable=False, default=lambda: {})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


class StrategyVersion(Base):
    """Strategy version model for tracking strategy changes."""

    __tablename__ = "strategy_versions"

    uuid = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
    )
    strategy_id = Column(
        PG_UUID(as_uuid=True),
        nullable=False,
    )
    version_number = Column(String(20), nullable=False)
    entry_conditions = Column(Text, nullable=True)
    exit_conditions = Column(Text, nullable=True)
    stop_loss_rules = Column(Text, nullable=True)
    target_rules = Column(Text, nullable=True)
    risk_parameters = Column(JSON, nullable=True)
    performance_statistics = Column(JSON, nullable=True)
    is_active = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        {"sqlite_autoincrement": True},
    )