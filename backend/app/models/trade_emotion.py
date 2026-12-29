"""
Trade-Emotion junction model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, UUID
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class TradeEmotion(Base):
    """Junction table linking trades to emotions."""

    __tablename__ = "trade_emotions"

    trade_id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )
    emotion_id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )