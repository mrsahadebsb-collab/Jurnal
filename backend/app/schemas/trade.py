"""
Schemas for Trade model (plain classes for compatibility).
These are plain Python classes, not Pydantic models, to avoid
syntax issues with Python 3.14 type annotation defaults.
"""

from decimal import Decimal
from typing import Optional, List


class TradeCreate:
    """Schema for creating a new trade."""
    model_config = {"from_attributes": True}
    
    def __init__(self, **kwargs):
        # Basic trade information
        self.trade_id = kwargs.get("trade_id")
        self.instrument = kwargs.get("instrument")
        self.segment = kwargs.get("segment")
        self.strategy = kwargs.get("strategy")
        self.direction = kwargs.get("direction")
        self.entry_time = kwargs.get("entry_time")
        self.exit_time = kwargs.get("exit_time")
        self.entry_price = Decimal(str(kwargs.get("entry_price", 0)))
        self.exit_price = Decimal(str(kwargs.get("exit_price")) if kwargs.get("exit_price") else None)
        self.quantity = Decimal(str(kwargs.get("quantity", 1)))
        self.lot_size = Decimal(str(kwargs.get("lot_size"))) if kwargs.get("lot_size") else None
        self.expiry_date = kwargs.get("expiry_date")
        self.strike_price = Decimal(str(kwargs.get("strike_price"))) if kwargs.get("strike_price") else None
        self.option_type = kwargs.get("option_type")
        
        # Risk management
        self.planned_risk = Decimal(str(kwargs.get("planned_risk"))) if kwargs.get("planned_risk") else None
        self.stop_loss_price = Decimal(str(kwargs.get("stop_loss_price"))) if kwargs.get("stop_loss_price") else None
        self.target_price = Decimal(str(kwargs.get("target_price"))) if kwargs.get("target_price") else None
        self.planned_risk_reward_ratio = Decimal(str(kwargs.get("planned_risk_reward_ratio"))) if kwargs.get("planned_risk_reward_ratio") else None
        self.actual_r_multiple = Decimal(str(kwargs.get("actual_r_multiple"))) if kwargs.get("actual_r_multiple") else None
        self.max_adverse_excursion = Decimal(str(kwargs.get("max_adverse_excursion"))) if kwargs.get("max_adverse_excursion") else None
        self.max_favorable_excursion = Decimal(str(kwargs.get("max_favorable_excursion"))) if kwargs.get("max_favorable_excursion") else None
        
        # Trading costs
        self.brokerage = Decimal(str(kwargs.get("brokerage", 0)))
        self.stt = Decimal(str(kwargs.get("stt", 0)))
        self.exchange_transaction_charge = Decimal(str(kwargs.get("exchange_transaction_charge", 0)))
        self.gst = Decimal(str(kwargs.get("gst", 0)))
        self.sebi_charge = Decimal(str(kwargs.get("sebi_charge", 0)))
        self.stamp_duty = Decimal(str(kwargs.get("stamp_duty", 0)))
        self.other_charges = Decimal(str(kwargs.get("other_charges", 0)))
        
        # Journal fields
        self.entry_reason = kwargs.get("entry_reason")
        self.exit_reason = kwargs.get("exit_reason")
        self.market_trend = kwargs.get("market_trend")
        self.support_resistance = kwargs.get("support_resistance")
        self.market_conditions = kwargs.get("market_conditions")
        self.confidence_level = kwargs.get("confidence_level")
        self.lessons_learned = kwargs.get("lessons_learned")
        
        # Psychology
        self.emotions = kwargs.get("emotions")
        self.mistakes = kwargs.get("mistakes")
        
        # Tags
        self.tag_ids = kwargs.get("tag_ids")


class TradeUpdate:
    """Schema for updating a trade - all fields optional for partial update."""
    model_config = {"populate_by_name": True}
    
    def __init__(self, **kwargs):
        # Fields that can be updated
        self.exit_time = kwargs.get("exit_time")
        self.exit_price = Decimal(str(kwargs.get("exit_price"))) if kwargs.get("exit_price") else None
        self.gross_pl = Decimal(str(kwargs.get("gross_pl"))) if kwargs.get("gross_pl") else None
        self.net_pl = Decimal(str(kwargs.get("net_pl"))) if kwargs.get("net_pl") else None
        self.status = kwargs.get("status")
        self.is_partial_exit = kwargs.get("is_partial_exit")
        self.exit_reason = kwargs.get("exit_reason")
        self.lessons_learned = kwargs.get("lessons_learned")
        
        self.stop_loss_price = Decimal(str(kwargs.get("stop_loss_price"))) if kwargs.get("stop_loss_price") else None
        self.target_price = Decimal(str(kwargs.get("target_price"))) if kwargs.get("target_price") else None
        self.planned_risk_reward_ratio = Decimal(str(kwargs.get("planned_risk_reward_ratio"))) if kwargs.get("planned_risk_reward_ratio") else None
        self.actual_r_multiple = Decimal(str(kwargs.get("actual_r_multiple"))) if kwargs.get("actual_r_multiple") else None
        
        self.brokerage = Decimal(str(kwargs.get("brokerage"))) if kwargs.get("brokerage") else None
        self.stt = Decimal(str(kwargs.get("stt"))) if kwargs.get("stt") else None
        self.exchange_transaction_charge = Decimal(str(kwargs.get("exchange_transaction_charge"))) if kwargs.get("exchange_transaction_charge") else None
        self.gst = Decimal(str(kwargs.get("gst"))) if kwargs.get("gst") else None
        self.sebi_charge = Decimal(str(kwargs.get("sebi_charge"))) if kwargs.get("sebi_charge") else None
        self.stamp_duty = Decimal(str(kwargs.get("stamp_duty"))) if kwargs.get("stamp_duty") else None
        self.other_charges = Decimal(str(kwargs.get("other_charges"))) if kwargs.get("other_charges") else None
        
        # Journal fields
        self.entry_reason = kwargs.get("entry_reason")
        self.exit_reason = kwargs.get("exit_reason")
        self.market_trend = kwargs.get("market_trend")
        self.support_resistance = kwargs.get("support_resistance")
        self.market_conditions = kwargs.get("market_conditions")
        self.confidence_level = kwargs.get("confidence_level")
        self.lessons_learned = kwargs.get("lessons_learned")
        
        self.emotions = kwargs.get("emotions")
        self.mistakes = kwargs.get("mistakes")
        
        self.tag_ids = kwargs.get("tag_ids")


class TradeResponse:
    """Schema for trade response."""
    model_config = {"from_attributes": True}
    
    def __init__(self, **kwargs):
        self.uuid = kwargs.get("uuid")
        self.trade_id = kwargs.get("trade_id")
        self.user_id = kwargs.get("user_id")
        self.instrument = kwargs.get("instrument")
        self.segment = kwargs.get("segment")
        self.strategy = kwargs.get("strategy")
        self.direction = kwargs.get("direction")
        self.entry_time = kwargs.get("entry_time")
        self.exit_time = kwargs.get("exit_time")
        self.entry_price = Decimal(str(kwargs.get("entry_price", 0)))
        self.exit_price = Decimal(str(kwargs.get("exit_price"))) if kwargs.get("exit_price") else None
        self.quantity = Decimal(str(kwargs.get("quantity", 1)))
        self.lot_size = Decimal(str(kwargs.get("lot_size"))) if kwargs.get("lot_size") else None
        self.expiry_date = kwargs.get("expiry_date")
        self.strike_price = Decimal(str(kwargs.get("strike_price"))) if kwargs.get("strike_price") else None
        self.option_type = kwargs.get("option_type")
        self.status = kwargs.get("status")
        self.is_partial_exit = kwargs.get("is_partial_exit", False)
        
        # P&L
        self.gross_pl = Decimal(str(kwargs.get("gross_pl"))) if kwargs.get("gross_pl") else None
        self.net_pl = Decimal(str(kwargs.get("net_pl"))) if kwargs.get("net_pl") else None
        
        # Risk
        self.planned_risk = Decimal(str(kwargs.get("planned_risk"))) if kwargs.get("planned_risk") else None
        self.stop_loss_price = Decimal(str(kwargs.get("stop_loss_price"))) if kwargs.get("stop_loss_price") else None
        self.target_price = Decimal(str(kwargs.get("target_price"))) if kwargs.get("target_price") else None
        self.planned_risk_reward_ratio = Decimal(str(kwargs.get("planned_risk_reward_ratio"))) if kwargs.get("planned_risk_reward_ratio") else None
        self.actual_r_multiple = Decimal(str(kwargs.get("actual_r_multiple"))) if kwargs.get("actual_r_multiple") else None
        self.max_adverse_excursion = Decimal(str(kwargs.get("max_adverse_excursion"))) if kwargs.get("max_adverse_excursion") else None
        self.max_favorable_excursion = Decimal(str(kwargs.get("max_favorable_excursion"))) if kwargs.get("max_favorable_excursion") else None
        
        # Costs
        self.brokerage = Decimal(str(kwargs.get("brokerage", 0)))
        self.stt = Decimal(str(kwargs.get("stt", 0)))
        self.exchange_transaction_charge = Decimal(str(kwargs.get("exchange_transaction_charge", 0)))
        self.gst = Decimal(str(kwargs.get("gst", 0)))
        self.sebi_charge = Decimal(str(kwargs.get("sebi_charge", 0)))
        self.stamp_duty = Decimal(str(kwargs.get("stamp_duty", 0)))
        self.other_charges = Decimal(str(kwargs.get("other_charges", 0)))
        self.total_charges = Decimal(str(kwargs.get("total_charges", 0)))
        
        # Journal
        self.entry_reason = kwargs.get("entry_reason")
        self.exit_reason = kwargs.get("exit_reason")
        self.market_trend = kwargs.get("market_trend")
        self.support_resistance = kwargs.get("support_resistance")
        self.market_conditions = kwargs.get("market_conditions")
        self.confidence_level = kwargs.get("confidence_level")
        self.lessons_learned = kwargs.get("lessons_learned")
        
        # Psychology
        self.emotions = kwargs.get("emotions")
        self.mistakes = kwargs.get("mistakes")
        
        self.tag_ids = kwargs.get("tag_ids")
        
        self.created_at = kwargs.get("created_at")
        self.updated_at = kwargs.get("updated_at")


class TradeSummary:
    """Schema for trade summary in listings."""
    model_config = {"from_attributes": True}
    
    def __init__(self, **kwargs):
        self.uuid = kwargs.get("uuid")
        self.trade_id = kwargs.get("trade_id")
        self.instrument = kwargs.get("instrument")
        self.direction = kwargs.get("direction")
        self.entry_time = kwargs.get("entry_time")
        self.exit_time = kwargs.get("exit_time")
        self.gross_pl = Decimal(str(kwargs.get("gross_pl"))) if kwargs.get("gross_pl") else None
        self.net_pl = Decimal(str(kwargs.get("net_pl"))) if kwargs.get("net_pl") else None
        self.status = kwargs.get("status")
        self.created_at = kwargs.get("created_at")