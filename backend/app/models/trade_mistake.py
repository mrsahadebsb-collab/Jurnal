"""
Trade-Mistake junction model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, UUID
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class TradeMistake(Base):
    """Junction table linking trades to mistakes."""

    __tablename__ = "trade_mistakes"

    trade_id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )
    mistake_id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )