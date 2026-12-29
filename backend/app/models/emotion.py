"""
Emotion model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class Emotion(Base):
    """Emotion model representing a trading emotion."""

    __tablename__ = "emotions"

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
    
    # Emotion details
    name = Column(String(50), nullable=False)  # fear, greed, fomo, etc.
    category = Column(String(50), nullable=False, default="primary")  # primary, secondary, background
    color = Column(String(7), nullable=False, default="#3B82F6")  # Hex color
    description = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)