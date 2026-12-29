"""
Basic tests for Barman Trading Journal Backend.
"""

import sys
import os
from decimal import Decimal

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.core.config import settings


def test_app_exists():
    """Test that the FastAPI app exists and has routes."""
    assert app is not None
    assert len(app.routes) > 0


def test_config_exists():
    """Test that configuration is loaded correctly."""
    assert settings is not None
    assert settings.api_v1_str == "/api/v1"


def test_calculation_verified():
    """Test P&L calculations match the specification."""
    # Long position: (Exit Price - Entry Price) * Quantity
    entry_price = Decimal("22500.00")
    exit_price = Decimal("22650.50")
    quantity = Decimal("25")
    
    # Gross P&L for long position
    gross_pl = (exit_price - entry_price) * quantity
    assert gross_pl == Decimal("3762.50"), f"Expected 3762.50, got {gross_pl}"
    
    # Net P&L with charges
    total_charges = Decimal("92.50")
    net_pl = gross_pl - total_charges
    assert net_pl == Decimal("3670.00"), f"Expected 3670.00, got {net_pl}"
    
    # R-multiple
    planned_risk = Decimal("2500.00")
    r_multiple = net_pl / planned_risk
    assert r_multiple == Decimal("1.468"), f"Expected 1.468, got {r_multiple}"
    
    print("All calculation tests passed!")


def test_short_position_calculation():
    """Test short position P&L calculation."""
    entry_price = Decimal("22500.00")
    exit_price = Decimal("22400.00")
    quantity = Decimal("25")
    
    # Gross P&L for short position
    gross_pl = (entry_price - exit_price) * quantity
    assert gross_pl == Decimal("2500.00"), f"Expected 2500.00, got {gross_pl}"
    
    # Net P&L
    total_charges = Decimal("75.00")
    net_pl = gross_pl - total_charges
    assert net_pl == Decimal("2425.00"), f"Expected 2425.00, got {net_pl}"
    
    print("Short position calculation test passed!")


def test_profit_factor():
    """Test profit factor calculation."""
    # Winning trades total P&L
    winning_pl = Decimal("8500.00")
    # Losing trades absolute total P&L
    losing_pl_abs = Decimal("4200.00")
    
    # Profit factor
    profit_factor = winning_pl / losing_pl_abs
    assert profit_factor == Decimal("2.02380952380952380952380952381"), \
        f"Expected ~2.024, got {profit_factor}"
    
    print("Profit factor test passed!")


def test_expectancy():
    """Test expectancy calculation."""
    total_trades = 100
    winning_trades = 60
    losing_trades = 40
    total_winning_pl = Decimal("9000.00")
    total_losing_pl_abs = Decimal("4000.00")
    
    win_rate = winning_trades / total_trades
    loss_rate = losing_trades / total_trades
    avg_win = total_winning_pl / winning_trades
    avg_loss = total_losing_pl_abs / losing_trades
    
    expectancy = (win_rate * avg_win) - (loss_rate * avg_loss)
    assert expectancy == Decimal("50.00"), f"Expected 50.00, got {expectancy}"
    
    print("Expectancy test passed!")


def test_zero_trades_edge_case():
    """Test edge case of zero trades."""
    total_trades = 0
    winning_trades = 0
    losing_trades = 0
    
    win_rate = winning_trades / total_trades if total_trades > 0 else Decimal("0.00")
    assert win_rate == Decimal("0.00"), f"Expected 0.00, got {win_rate}"
    
    print("Zero trades edge case test passed!")


def test_all_winning_trades():
    """Test all winning trades edge case."""
    total_trades = 10
    winning_trades = 10
    losing_trades = 0
    total_winning_pl = Decimal("5000.00")
    total_losing_pl_abs = Decimal("0.00")
    
    win_rate = winning_trades / total_trades
    assert win_rate == Decimal("1.00"), f"Expected 1.00, got {win_rate}"
    
    # Profit factor: no losing trades
    if losing_pl_abs == 0 and total_winning_pl > 0:
        profit_factor = "UNLIMITED"  # or "∞"
        assert profit_factor == "UNLIMITED"
    
    print("All winning trades test passed!")


if __name__ == "__main__":
    test_app_exists()
    test_config_exists()
    test_calculation_verified()
    test_short_position_calculation()
    test_profit_factor()
    test_expectancy()
    test_zero_trades_edge_case()
    test_all_winning_trades()
    print("\n✅ All basic tests passed!")