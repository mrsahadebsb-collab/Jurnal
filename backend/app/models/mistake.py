"""
Mistake model for Barman Trading Journal.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.database import Base


class Mistake(Base):
    """Mistake model representing a trading mistake."""

    __tablename__ = "mistakes"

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
    
    # Mistake details
    code = Column(String(50), nullable=False)  # e.g., 'early_exit', 'stop_loss_violation'
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False, default="behavioral")  # behavioral, execution, risk
    severity = Column(String(20), nullable=False, default="medium")  # low, medium, high
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)