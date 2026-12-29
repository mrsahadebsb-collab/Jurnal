"""
Barman Trading Journal - FastAPI Backend Application
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn

from app.core.database import get_db, engine
from app.core.security import authenticate_user, create_access_token, decode_token
from app.core.config import settings
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.services.auth import AuthService
from app.schemas.trade import TradeCreate, TradeUpdate, TradeResponse
from app.services.trade import TradeService
from app.schemas.strategy import StrategyCreate, StrategyResponse
from app.services.strategy import StrategyService

# Create database tables
from app.models import user as user_model
from app.models import trade as trade_model
from app.models import strategy as strategy_model

user_model.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Barman Trading Journal API",
    description="A professional trading journal and analytics platform",
    version="1.0.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency instances
auth_service = AuthService()
trade_service = TradeService()
strategy_service = StrategyService()

@app.get("/")
async def root():
    return {"message": "Barman Trading Journal API", "version": "1.0.0"}

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "service": "barman-trading-journal-api"}

# Authentication Endpoints
@app.post("/api/v1/auth/register", response_model=Token)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """Register a new user."""
    return await auth_service.register(user_data, db)

@app.post("/api/v1/auth/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Login user and return access token."""
    return await auth_service.login(form_data.username, form_data.password, db)

@app.post("/api/v1/auth/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db),
):
    """Refresh access token using refresh token."""
    return await auth_service.refresh_token(refresh_token, db)

@app.post("/api/v1/auth/logout")
async def logout(
    refresh_token: str,
    db: Session = Depends(get_db),
):
    """Logout user and invalidate refresh token."""
    await auth_service.logout(refresh_token, db)
    return {"message": "Successfully logged out"}

@app.post("/api/v1/auth/forgot-password")
async def forgot_password(
    email: str,
    db: Session = Depends(get_db),
):
    """Initiate password reset."""
    await auth_service.forgot_password(email, db)
    return {"message": "Password reset link sent to email"}

# Trade Endpoints
@app.get("/api/v1/trades", response_model=List[TradeResponse])
async def list_trades(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
    instrument: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
):
    """List trades with filtering."""
    return await trade_service.list_trades(
        db, current_user, instrument, status, date_from, date_to
    )

@app.post("/api/v1/trades", response_model=TradeResponse, status_code=201)
async def create_trade(
    trade_data: TradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Create a new trade."""
    return await trade_service.create_trade(db, current_user, trade_data)

@app.get("/api/v1/trades/{trade_id}", response_model=TradeResponse)
async def get_trade(
    trade_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get a single trade by ID."""
    return await trade_service.get_trade(db, current_user, trade_id)

@app.patch("/api/v1/trades/{trade_id}", response_model=TradeResponse)
async def update_trade(
    trade_id: str,
    trade_data: TradeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Update a trade."""
    return await trade_service.update_trade(db, current_user, trade_id, trade_data)

@app.delete("/api/v1/trades/{trade_id}", status_code=204)
async def delete_trade(
    trade_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Delete/soft-delete a trade."""
    await trade_service.delete_trade(db, current_user, trade_id)
    return None

# Analytics Endpoints
@app.get("/api/v1/analytics/summary", response_model=dict)
async def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
):
    """Get analytics summary."""
    return await trade_service.get_analytics_summary(
        db, current_user, date_from, date_to
    )

@app.get("/api/v1/analytics/equity-curve", response_model=dict)
async def get_equity_curve(
    interval: str = "daily",
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get equity curve data."""
    return await trade_service.get_equity_curve(
        db, current_user, interval
    )

@app.get("/api/v1/analytics/calendar", response_model=dict)
async def get_calendar_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get trading calendar data."""
    return await trade_service.get_calendar_data(db, current_user)

@app.get("/api/v1/analytics/strategies", response_model=dict)
async def get_strategies_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get strategy performance analytics."""
    return await trade_service.get_strategies_analytics(db, current_user)

@app.get("/api/v1/analytics/instruments", response_model=dict)
async def get_instruments_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get instrument performance analytics."""
    return await trade_service.get_instruments_analytics(db, current_user)

@app.get("/api/v1/analytics/psychology", response_model=dict)
async def get_psychology_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get psychology and mistake analytics."""
    return await trade_service.get_psychology_analytics(db, current_user)

@app.get("/api/v1/analytics/drawdown", response_model=dict)
async def get_drawdown_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get drawdown analytics."""
    return await trade_service.get_drawdown_analytics(db, current_user)

# Strategy Endpoints
@app.get("/api/v1/strategies", response_model=List[StrategyResponse])
async def list_strategies(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """List user's strategies."""
    return await strategy_service.list_strategies(db, current_user)

@app.post("/api/v1/strategies", response_model=StrategyResponse, status_code=201)
async def create_strategy(
    strategy_data: StrategyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Create a new strategy."""
    return await strategy_service.create_strategy(db, current_user, strategy_data)

@app.get("/api/v1/strategies/{strategy_id}", response_model=StrategyResponse)
async def get_strategy(
    strategy_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get a single strategy."""
    return await strategy_service.get_strategy(db, current_user, strategy_id)

@app.patch("/api/v1/strategies/{strategy_id}")
async def update_strategy(
    strategy_id: str,
    strategy_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Update a strategy."""
    await strategy_service.update_strategy(db, current_user, strategy_id, strategy_data)
    return {"message": "Strategy updated successfully"}

@app.post("/api/v1/strategies/{strategy_id}/versions", response_model=dict)
async def create_strategy_version(
    strategy_id: str,
    version_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Create a new strategy version."""
    await strategy_service.create_version(db, current_user, strategy_id, version_data)
    return {"message": "Strategy version created successfully"}

# Risk Settings Endpoints
@app.get("/api/v1/risk-settings", response_model=dict)
async def get_risk_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get user's risk settings."""
    return await strategy_service.get_risk_settings(db, current_user)

@app.patch("/api/v1/risk-settings")
async def update_risk_settings(
    risk_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Update risk settings."""
    await strategy_service.update_risk_settings(db, current_user, risk_data)
    return {"message": "Risk settings updated successfully"}

# Import Endpoints
@app.post("/api/v1/imports", response_model=dict, status_code=202)
async def create_import_batch(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Create an import batch."""
    return await trade_service.create_import_batch(db, current_user, filename)

@app.get("/api/v1/imports/{batch_id}", response_model=dict)
async def get_import_status(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get import batch status."""
    return await trade_service.get_import_status(db, current_user, batch_id)

@app.post("/api/v1/imports/{batch_id}/rollback", response_model=dict)
async def rollback_import(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Rollback an import batch."""
    await trade_service.rollback_import(db, current_user, batch_id)
    return {"message": "Import rollback initiated successfully"}

# Report Endpoints
@app.get("/api/v1/reports/daily", response_model=dict)
async def get_daily_report(
    date: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get daily trading report."""
    return await trade_service.get_daily_report(db, current_user, date)

@app.get("/api/v1/reports/weekly", response_model=dict)
async def get_weekly_report(
    db_from: Optional[str] = None,
    db_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get weekly performance report."""
    return await trade_service.get_weekly_report(db, current_user, db_from, db_to)

@app.get("/api/v1/reports/monthly", response_model=dict)
async def get_monthly_report(
    db_from: Optional[str] = None,
    db_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get monthly performance report."""
    return await trade_service.get_monthly_report(db, current_user, db_from, db_to)

@app.get("/api/v1/reports/yearly", response_model=dict)
async def get_yearly_report(
    year: int = 2024,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get yearly summary report."""
    return await trade_service.get_yearly_report(db, current_user, year)

@app.get("/api/v1/reports/strategy/{strategy_id}", response_model=dict)
async def get_strategy_report(
    strategy_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get strategy report."""
    return await trade_service.get_strategy_report(db, current_user, strategy_id)

@app.get("/api/v1/reports/psychology", response_model=dict)
async def get_psychology_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get psychology report."""
    return await trade_service.get_psychology_report(db, current_user)

@app.get("/api/v1/reports/mistake", response_model=dict)
async def get_mistake_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get mistake analysis report."""
    return await trade_service.get_mistake_report(db, current_user)

@app.get("/api/v1/reports/risk", response_model=dict)
async def get_risk_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get risk management report."""
    return await trade_service.get_risk_report(db, current_user)

# Sync Endpoints
@app.get("/api/v1/sync/status", response_model=dict)
async def get_sync_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Get sync status."""
    return await trade_service.get_sync_status(db, current_user)

@app.post("/api/v1/sync/trades", response_model=dict)
async def sync_trades(
    sync_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user),
):
    """Sync trades from client."""
    return await trade_service.sync_trades(db, current_user, sync_data)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )