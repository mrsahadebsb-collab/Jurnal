"""
Trade service for Barman Trading Journal Backend.
Handles trade CRUD operations and P&L calculations.
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional, Dict, Any
import uuid

from app.models.trade import Trade
from app.models.user import User
from app.models.strategy import Strategy
from app.schemas.trade import TradeCreate, TradeUpdate, TradeResponse, TradeSummary


class TradeService:
    """Service class for trade operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def list_trades(
        self,
        user: User,
        instrument: Optional[str] = None,
        status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> List[Trade]:
        """List trades with filtering."""
        query = self.db.query(Trade).filter(Trade.user_id == user.uuid)
        
        if instrument:
            query = query.filter(Trade.instrument.ilike(f"%{instrument}%"))
        
        if status:
            query = query.filter(Trade.status == status)
        
        if date_from:
            query = query.filter(Trade.entry_time >= date_from)
        
        if date_to:
            query = query.filter(Trade.entry_time <= date_to)
        
        # Order by most recent first
        query = query.order(Trade.entry_time.desc())
        
        return query.all()
    
    def create_trade(
        self,
        db: Session,
        user: User,
        trade_data: TradeCreate,
    ) -> Trade:
        """Create a new trade with P&L calculation."""
        
        # Calculate gross P&L
        gross_pl = self._calculate_gross_pl(trade_data)
        
        # Calculate total charges
        costs_dict = {
            "brokerage": trade_data.brokerage,
            "stt": trade_data.stt,
            "exchange_transaction_charge": trade_data.exchange_transaction_charge,
            "gst": trade_data.gst,
            "sebi_charge": trade_data.sebi_charge,
            "stamp_duty": trade_data.stamp_duty,
            "other_charges": trade_data.other_charges,
        }
        total_charges = sum(costs_dict.values())
        
        # Calculate net P&L
        net_pl = gross_pl - total_charges
        
        # Calculate R-multiple if planned risk is provided
        r_multiple = None
        if trade_data.planned_risk and trade_data.planned_risk > 0:
            r_multiple = net_pl / trade_data.planned_risk
        
        # Create the trade
        db_trade = Trade(
            uuid=uuid.uuid4(),
            user_id=user.uuid,
            trade_id=trade_data.trade_id or f"TR-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}",
            instrument=trade_data.instrument,
            segment=trade_data.segment,
            strategy_name=trade_data.strategy,
            direction=trade_data.direction,
            entry_time=trade_data.entry_time,
            exit_time=trade_data.exit_time,
            entry_price=trade_data.entry_price,
            exit_price=trade_data.exit_price,
            quantity=trade_data.quantity,
            lot_size=trade_data.lot_size,
            expiry_date=trade_data.expiry_date,
            strike_price=trade_data.strike_price,
            option_type=trade_data.option_type,
            status="OPEN" if trade_data.exit_time is None else "CLOSED",
            is_partial_exit=trade_data.is_partial_exit or False,
            
            # P&L values
            gross_pl=gross_pl,
            net_pl=net_pl,
            
            # Risk management
            planned_risk=trade_data.planned_risk,
            stop_loss_price=trade_data.stop_loss_price,
            target_price=trade_data.target_price,
            planned_risk_reward_ratio=trade_data.planned_risk_reward_ratio,
            actual_r_multiple=r_multiple,
            max_adverse_excursion=trade_data.max_adverse_excursion,
            max_favorable_excursion=trade_data.max_favorable_excursion,
            
            # Trading costs
            brokerage=trade_data.brokerage,
            stt=trade_data.stt,
            exchange_transaction_charge=trade_data.exchange_transaction_charge,
            gst=trade_data.gst,
            sebi_charge=trade_data.sebi_charge,
            stamp_duty=trade_data.stamp_duty,
            other_charges=trade_data.other_charges,
            total_charges=total_charges,
            
            # Journal fields
            entry_reason=trade_data.entry_reason,
            exit_reason=trade_data.exit_reason,
            market_trend=trade_data.market_trend,
            support_resistance=trade_data.support_resistance,
            market_conditions=trade_data.market_conditions,
            confidence_level=trade_data.confidence_level,
            lessons_learned=trade_data.lessons_learned,
            
            # Psychology
            emotions=trade_data.emotions,
            mistakes=trade_data.mistakes,
        )
        
        db.add(db_trade)
        db.commit()
        db.refresh(db_trade)
        
        return db_trade
    
    def _calculate_gross_pl(self, trade_data: TradeCreate) -> Decimal:
        """Calculate gross P&L based on trade direction."""
        
        entry = trade_data.entry_price
        exit_price = trade_data.exit_price
        quantity = trade_data.quantity
        
        if trade_data.direction == "LONG":
            # Long: (Exit Price - Entry Price) * Quantity
            if exit_price is None:
                return Decimal("0")
            gross_pl = (exit_price - entry) * quantity
        elif trade_data.direction == "SHORT":
            # Short: (Entry Price - Exit Price) * Quantity
            if exit_price is None:
                return Decimal("0")
            gross_pl = (entry - exit_price) * quantity
        else:
            return Decimal("0")
        
        # Round to 2 decimal places for currency
        return gross_pl.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    def get_trade(self, db: Session, user: User, trade_id: str) -> Optional[Trade]:
        """Get a single trade by UUID."""
        return (
            self.db.query(Trade)
            .filter(
                and_(
                    Trade.uuid == trade_id,
                    Trade.user_id == user.uuid,
                )
            )
            .first()
        )
    
    def update_trade(
        self,
        db: Session,
        user: User,
        trade_id: str,
        trade_data: TradeUpdate,
    ) -> Optional[Trade]:
        """Update a trade."""
        db_trade = self.get_trade(db, user, trade_id)
        if not db_trade:
            return None
        
        # Update fields if provided
        if trade_data.exit_time is not None:
            db_trade.exit_time = trade_data.exit_time
        
        if trade_data.exit_price is not None:
            db_trade.exit_price = trade_data.exit_price
        
        if trade_data.gross_pl is not None:
            db_trade.gross_pl = trade_data.gross_pl
        
        if trade_data.net_pl is not None:
            db_trade.net_pl = trade_data.net_pl
        
        if trade_data.status is not None:
            db_trade.status = trade_data.status
        
        if trade_data.is_partial_exit is not None:
            db_trade.is_partial_exit = trade_data.is_partial_exit
        
        if trade_data.exit_reason is not None:
            db_trade.exit_reason = trade_data.exit_reason
        
        if trade_data.lessons_learned is not None:
            db_trade.lessons_learned = trade_data.lessons_learned
        
        if trade_data.stop_loss_price is not None:
            db_trade.stop_loss_price = trade_data.stop_loss_price
        
        if trade_data.target_price is not None:
            db_trade.target_price = trade_data.target_price
        
        if trade_data.planned_risk_reward_ratio is not None:
            db_trade.planned_risk_reward_ratio = trade_data.planned_risk_reward_ratio
        
        if trade_data.actual_r_multiple is not None:
            db_trade.actual_r_multiple = trade_data.actual_r_multiple
        
        # Recalculate P&L if exit price changed
        if trade_data.exit_price is not None and trade_data.entry_price:
            gross_pl = self._calculate_gross_pl_from_entry_exit(
                trade_data.entry_price, 
                trade_data.exit_price, 
                db_trade.quantity,
                db_trade.direction
            )
            net_pl = gross_pl - Decimal(str(trade_data.total_charges)) if hasattr(trade_data, 'total_charges') else gross_pl - db_trade.total_charges
            db_trade.gross_pl = gross_pl
            db_trade.net_pl = net_pl
            
            # Recalculate R-multiple
            if db_trade.planned_risk and db_trade.planned_risk > 0:
                db_trade.actual_r_multiple = net_pl / db_trade.planned_risk
        
        db.commit()
        db.refresh(db_trade)
        
        return db_trade
    
    def _calculate_gross_pl_from_entry_exit(
        self, 
        entry: Decimal, 
        exit: Decimal, 
        quantity: Decimal,
        direction: str
    ) -> Decimal:
        """Calculate gross P&L from entry, exit, and quantity."""
        
        if direction == "LONG":
            return (exit - entry) * quantity
        elif direction == "SHORT":
            return (entry - exit) * quantity
        return Decimal("0")
    
    def delete_trade(self, db: Session, user: User, trade_id: str) -> bool:
        """Soft-delete a trade (set status to CLOSED or remove)."""
        db_trade = self.get_trade(db, user, trade_id)
        if not db_trade:
            return False
        
        # Soft delete - mark as closed rather than removing
        db_trade.status = "SETTLED"
        db.commit()
        
        return True
    
    def get_analytics_summary(
        self,
        db: Session,
        user: User,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get analytics summary for a user."""
        
        query = self.db.query(Trade).filter(Trade.user_id == user.uuid)
        
        if date_from:
            query = query.filter(Trade.entry_time >= date_from)
        
        if date_to:
            query = query.filter(Trade.entry_time <= date_to)
        
        trades = query.all()
        
        if not trades:
            return {
                "total_trades": 0,
                "winning_trades": 0,
                "losing_trades": 0,
                "win_rate": 0.0,
                "total_net_pl": Decimal("0.00"),
                "total_gross_pl": Decimal("0.00"),
                "total_charges": Decimal("0.00"),
                "profit_factor": "N/A",
                "expectancy": Decimal("0.00"),
                "max_drawdown": Decimal("0.00"),
                "average_win": Decimal("0.00"),
                "average_loss": Decimal("0.00"),
                "average_r_multiple": Decimal("0.00"),
                "trading_streak": {"current": 0, "longest_winning": 0, "longest_losing": 0},
                "today": {"net_pl": Decimal("0.00"), "trades": 0, "win_rate": 0.0},
                "this_week": {"net_pl": Decimal("0.00"), "trades": 0, "win_rate": 0.0},
                "this_month": {"net_pl": Decimal("0.00"), "trades": 0, "win_rate": 0.0},
            }
        
        # Basic counts
        total_trades = len(trades)
        winning_trades = [t for t in trades if t.net_pl and t.net_pl > 0]
        losing_trades = [t for t in trades if t.net_pl and t.net_pl < 0]
        
        win_rate = (len(winning_trades) / total_trades * 100) if total_trades > 0 else Decimal("0.00")
        
        # P&L totals
        total_net_pl = sum((t.net_pl or Decimal("0")) for t in trades)
        total_gross_pl = sum((t.gross_pl or Decimal("0")) for t in trades)
        total_charges = sum((t.total_charges or Decimal("0")) for t in trades)
        
        # Profit factor
        winning_pl = sum((t.net_pl or Decimal("0")) for t in winning_trades)
        losing_pl_abs = abs(sum((t.net_pl or Decimal("0")) for t in losing_trades))
        
        if losing_pl_abs > 0:
            profit_factor = winning_pl / losing_pl_abs
        elif winning_pl > 0:
            profit_factor = "UNLIMITED"  # No losing trades
        else:
            profit_factor = Decimal("0.00")
        
        # Expectancy
        if total_trades > 0:
            avg_win = winning_pl / len(winning_trades) if winning_trades else Decimal("0.00")
            avg_loss = losing_pl_abs / len(losing_trades) if losing_trades else Decimal("0.00")
            loss_rate = len(losing_trades) / total_trades
            win_rate_decimal = len(winning_trades) / total_trades
            expectancy = (win_rate_decimal * avg_win) - (loss_rate * avg_loss)
        else:
            avg_win = Decimal("0.00")
            avg_loss = Decimal("0.00")
            expectancy = Decimal("0.00")
        
        # Max drawdown
        running_pl = Decimal("0.00")
        max_drawdown = Decimal("0.00")
        for t in trades:
            running_pl += (t.net_pl or Decimal("0"))
            if running_pl < max_drawdown:
                max_drawdown = running_pl
        
        # Average metrics
        avg_win = winning_pl / len(winning_trades) if winning_trades else Decimal("0.00")
        avg_loss = losing_pl_abs / len(losing_trades) if losing_trades else Decimal("0.00")
        avg_r_multiple = avg_win / abs(avg_loss) if avg_loss != 0 else "∞"
        
        # Trading streak calculation
        current_streak = 0
        longest_winning = 0
        longest_losing = 0
        
        if trades:
            streak = 0
            for t in trades:
                if (t.net_pl or Decimal("0")) > 0:
                    streak += 1
                    current_streak = max(current_streak, streak)
                    longest_winning = max(longest_winning, current_streak)
                elif (t.net_pl or Decimal("0")) < 0:
                    streak = 0
                    longest_losing = max(longest_losing, streak + 1)
                else:
                    streak = 0
        
        # Today, this week, this month (simplified - would need date filtering)
        today_net = Decimal("0.00")
        today_trades = 0
        today_wins = 0
        
        return {
            "total_trades": total_trades,
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "win_rate": float(win_rate.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "total_net_pl": total_net_pl.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "total_gross_pl": total_gross_pl.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "total_charges": total_charges.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "profit_factor": (
                float(profit_factor.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
                if isinstance(profit_factor, Decimal) else profit_factor
            ),
            "expectancy": float(expectancy.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "max_drawdown": float(max_drawdown.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * -1),  # Positive value
            "average_win": float(avg_win.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "average_loss": float(avg_loss.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "average_r_multiple": float(avg_r_multiple) if avg_r_multiple != "∞" else "∞",
            "trading_streak": {
                "current": current_streak,
                "longest_winning": longest_winning,
                "longest_losing": longest_losing,
            },
            "today": {
                "net_pl": today_net.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                "trades": today_trades,
                "win_rate": 0.0,
            },
            "this_week": {
                "net_pl": Decimal("0.00").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                "trades": 0,
                "win_rate": 0.0,
            },
            "this_month": {
                "net_pl": Decimal("0.00").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                "trades": 0,
                "win_rate": 0.0,
            },
        }