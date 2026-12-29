"""
Pydantic schemas for Strategy model.
"""

from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, validator


class StrategyCreate(BaseModel):
    """Schema for creating a new strategy."""
    
    name: str = Field(..., min_length=1, max_length=200, description="Strategy name")
    description: Optional[str] = Field(None, description="Strategy description")
    entry_conditions: Optional[str] = Field(None, description="Entry conditions")
    exit_conditions: Optional[str] = Field(None, description="Exit conditions")
    stop_loss_rules: Optional[str] = Field(None, description="Stop-loss rules")
    target_rules: Optional[str] = Field(None, description="Target rules")
    time_filters: Optional[str] = Field(None, description="Time filters (e.g., trading hours)")
    applicable_instruments: Optional[List[str]] = Field(
        None, 
        description="Applicable instruments (CE/PE, NIFTY, BANKNIFTY, etc.)"
    )
    risk_parameters: Optional[dict] = Field(
        None, 
        description="Risk parameters (max risk, max quantity, etc.)"
    )


class StrategyUpdate(BaseModel):
    """Schema for updating a strategy."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    entry_conditions: Optional[str] = None
    exit_conditions: Optional[str] = None
    stop_loss_rules: Optional[str] = None
    target_rules: Optional[str] = None
    time_filters: Optional[str] = None
    applicable_instruments: Optional[List[str]] = Field(None, description="Applicable instruments")
    risk_parameters: Optional[dict] = Field(None, description="Risk parameters")
    performance_metrics: Optional[dict] = Field(None, description="Performance metrics")


class StrategyResponse(BaseModel):
    """Schema for strategy response."""
    
    uuid: str
    user_id: str
    name: str
    description: Optional[str]
    is_active: bool
    is_default: bool
    version: str
    entry_conditions: Optional[str]
    exit_conditions: Optional[str]
    stop_loss_rules: Optional[str]
    target_rules: Optional[str]
    time_filters: Optional[str]
    applicable_instruments: List[str]
    risk_parameters: dict
    performance_metrics: dict
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StrategyVersionCreate(BaseModel):
    """Schema for creating a strategy version."""
    
    version_number: str = Field(..., min_length=1, description="Version number (e.g., '1.0', '2.0')")
    entry_conditions: Optional[str] = Field(None, description="Entry conditions for this version")
    exit_conditions: Optional[str] = Field(None, description="Exit conditions for this version")
    stop_loss_rules: Optional[str] = Field(None, description="Stop-loss rules for this version")
    target_rules: Optional[str] = Field(None, description="Target rules for this version")
    risk_parameters: Optional[dict] = Field(None, description="Risk parameters for this version")


class StrategyVersionResponse(BaseModel):
    """Schema for strategy version response."""
    
    uuid: str
    strategy_id: str
    version_number: str
    entry_conditions: Optional[str]
    exit_conditions: Optional[str]
    stop_loss_rules: Optional[str]
    target_rules: Optional[str]
    risk_parameters: Optional[dict]
    performance_statistics: Optional[dict]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class StrategySummary(BaseModel):
    """Schema for strategy summary in listings."""
    
    uuid: str
    name: str
    is_active: bool
    version: str
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    net_pl: Decimal = Field(0, ge=0)
    
    class Config:
        from_attributes = True