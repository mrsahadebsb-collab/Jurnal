"""
Strategy service for Barman Trading Journal Backend.
Handles strategy CRUD operations.
"""

from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.strategy import Strategy
from app.schemas.strategy import StrategyCreate, StrategyUpdate, StrategyResponse, StrategyVersionResponse, StrategySummary


class StrategyService:
    """Service class for strategy operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def list_strategies(
        self,
        user: object,  # User object
        active: bool = True,
    ) -> List[Strategy]:
        """List user's strategies."""
        query = self.db.query(Strategy).filter(Strategy.user_id == user.uuid)
        
        if active:
            query = query.filter(Strategy.is_active == True)
        
        return query.all()
    
    def create_strategy(
        self,
        db: Session,
        user: object,  # User object
        strategy_data: StrategyCreate,
    ) -> Strategy:
        """Create a new strategy."""
        db_strategy = Strategy(
            uuid=uuid.uuid4(),
            user_id=user.uuid,
            name=strategy_data.name,
            description=strategy_data.description,
            is_active=True,
            is_default=False,
            version="1.0",
            entry_conditions=strategy_data.entry_conditions,
            exit_conditions=strategy_data.exit_conditions,
            stop_loss_rules=strategy_data.stop_loss_rules,
            target_rules=strategy_data.target_rules,
            time_filters=strategy_data.time_filters,
            applicable_instruments=strategy_data.applicable_instruments or ["NIFTY", "BANKNIFTY", "STOCK", "OPTION"],
            risk_parameters=strategy_data.risk_parameters or {},
            performance_metrics=strategy_data.performance_metrics or {},
        )
        
        self.db.add(db_strategy)
        self.db.commit()
        self.db.refresh(db_strategy)
        
        return db_strategy
    
    def get_strategy(
        self,
        db: Session,
        user: object,  # User object
        strategy_id: str,
    ) -> Optional[Strategy]:
        """Get a single strategy by UUID."""
        return (
            self.db.query(Strategy)
            .filter(
                and_(
                    Strategy.uuid == strategy_id,
                    Strategy.user_id == user.uuid,
                )
            )
            .first()
        )
    
    def update_strategy(
        self,
        db: Session,
        user: object,  # User object
        strategy_id: str,
        strategy_data: StrategyUpdate,
    ) -> Optional[Strategy]:
        """Update a strategy."""
        db_strategy = self.get_strategy(db, user, strategy_id)
        if not db_strategy:
            return None
        
        if strategy_data.name is not None:
            db_strategy.name = strategy_data.name
        if strategy_data.description is not None:
            db_strategy.description = strategy_data.description
        if strategy_data.is_active is not None:
            db_strategy.is_active = strategy_data.is_active
        if strategy_data.entry_conditions is not None:
            db_strategy.entry_conditions = strategy_data.entry_conditions
        if strategy_data.exit_conditions is not None:
            db_strategy.exit_conditions = strategy_data.exit_conditions
        if strategy_data.stop_loss_rules is not None:
            db_strategy.stop_loss_rules = strategy_data.stop_loss_rules
        if strategy_data.target_rules is not None:
            db_strategy.target_rules = strategy_data.target_rules
        if strategy_data.time_filters is not None:
            db_strategy.time_filters = strategy_data.time_filters
        if strategy_data.applicable_instruments is not None:
            db_strategy.applicable_instruments = strategy_data.applicable_instruments
        if strategy_data.risk_parameters is not None:
            db_strategy.risk_parameters = strategy_data.risk_parameters
        if strategy_data.performance_metrics is not None:
            db_strategy.performance_metrics = strategy_data.performance_metrics
        
        self.db.commit()
        self.db.refresh(db_strategy)
        
        return db_strategy
    
    def create_version(
        self,
        db: Session,
        user: object,  # User object
        strategy_id: str,
        version_data: dict,
    ) -> dict:
        """Create a new strategy version."""
        # Get the strategy
        from app.models.strategy import Strategy
        strategy = self.db.query(Strategy).filter(Strategy.uuid == strategy_id).first()
        if not strategy:
            return {"error": "Strategy not found"}
        
        # Create new version
        import uuid
        new_version = Strategy.Version(
            uuid=uuid.uuid4(),
            strategy_id=strategy_id,
            version_number=version_data.get("version_number", "1.1"),
            entry_conditions=version_data.get("entry_conditions"),
            exit_conditions=version_data.get("exit_conditions"),
            stop_loss_rules=version_data.get("stop_loss_rules"),
            target_rules=version_data.get("target_rules"),
            risk_parameters=version_data.get("risk_parameters"),
            performance_statistics=version_data.get("performance_statistics"),
            is_active=False,
        )
        
        # Deactivate current active version
        # strategy.versions = [v for v in strategy.versions if not v.is_active]
        
        self.db.add(new_version)
        self.db.commit()
        self.db.refresh(new_version)
        
        return {"message": "Strategy version created successfully", "version_uuid": str(new_version.uuid)}