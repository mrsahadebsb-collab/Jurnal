"""
Tag model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class Tag(Base):
    """Tag model for categorizing trades."""

    __tablename__ = "tags"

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
    
    # Tag details
    name = Column(String(100), nullable=False)  # e.g., "EMA Crossover", "High Risk"
    color = Column(String(7), nullable=False, default="#3B82F6")  # Hex color
    description = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)