# Barman Trading Journal - Financial Calculation Specification

## 1. Overview
All calculations use decimal arithmetic (DECIMAL(19, 4) for prices/quantities, DECIMAL(19, 2) for monetary totals). 
No floating-point arithmetic is used anywhere in the system. 
Never fabricate missing prices or charges - display as null/0 with appropriate warnings.

## 2. Core P&L Calculations

### 2.1 Long Position
```
Gross P&L = (Exit Price − Entry Price) × Quantity

Example:
  Entry Price: 22500.00
  Exit Price: 22650.50
  Quantity: 25
  
  Gross P&L = (22650.50 - 22500.00) × 25
  Gross P&L = 150.50 × 25
  Gross P&L = 3762.50
```

### 2.2 Short Position
```
Gross P&L = (Entry Price − Exit Price) × Quantity

Example:
  Entry Price: 22500.00
  Exit Price: 22400.00
  Quantity: 25
  
  Gross P&L = (22500.00 - 22400.00) × 25
  Gross P&L = 100.00 × 25
  Gross P&L = 2500.00
```

### 2.3 Net P&L (All Positions)
```
Net P&L = Gross P&L − Total Charges

Example (from long position above):
  Gross P&L: 3762.50
  Total Charges: 92.50 (brokerage 20 + STT 15 + EXC 10.50 + GST 12 + SEBI 5 + Stamp duty 25 + Other 5)
  
  Net P&L = 3762.50 - 92.50
  Net P&L = 3670.00
```

## 3. Risk Calculations

### 3.1 Risk Amount (Planned Risk)
```
Risk Amount = Absolute Entry-to-Stop-Loss Distance × Quantity

Example (Long position):
  Entry Price: 22500.00
  Stop-Loss: 22400.00
  Quantity: 25
  
  Distance = |22500.00 - 22400.00| = 100.00
  Risk Amount = 100.00 × 25 = 2500.00
```

### 3.2 R-Multiple
```
R-multiple = Net P&L / Planned Risk

Example:
  Net P&L: 3670.00
  Planned Risk: 2500.00
  
  R-multiple = 3670.00 / 2500.00 = 1.468
```

### 3.3 Risk-Reward Ratio
```
Risk-Reward Ratio = Potential Reward / Planned Risk

Where:
  Potential Reward = |Target Price - Entry Price| × Quantity (for long)
  OR
  Potential Reward = |Entry Price - Target Price| × Quantity (for short)
```

### 3.4 Profit Factor
```
Profit Factor = Total Winning Trade P&L / Absolute Total Losing Trade P&L

Example:
  Total winning P&L: 8500.00
  Absolute total losing P&L: 4200.00
  
  Profit Factor = 8500.00 / 4200.00 = 2.024
```

**Edge Cases:**
- If no losing trades: Profit Factor = "∞" (display as "N/A" or "Unlimited")
- If no winning trades: Profit Factor = 0 (display as "0" or "N/A")
- If both zero: Profit Factor = "N/A"

### 3.5 Expectancy
```
Expectancy = (Win Rate × Average Win) − (Loss Rate × Average Loss)

Where:
  Win Rate = Winning Trades / Total Trades (as decimal)
  Loss Rate = Losing Trades / Total Trades (as decimal)
  Average Win = Total Winning P&L / Number of Winning Trades
  Average Loss = |Total Losing P&L| / Number of Losing Trades

Example:
  Total trades: 100
  Winning trades: 60
  Losing trades: 40
  Total winning P&L: 9000.00
  Total losing P&L: 4000.00
  
  Win Rate = 60/100 = 0.6
  Loss Rate = 40/100 = 0.4
  Average Win = 9000.00 / 60 = 150.00
  Average Loss = |4000.00| / 40 = 100.00
  
  Expectancy = (0.6 × 150.00) - (0.4 × 100.00)
  Expectancy = 90.00 - 40.00 = 50.00
```

## 4. Partial Exit Calculations

### 4.1 Partial Exit - Gross P&L
When a trade has partial exits, calculate separately for each exit portion.

```
Example:
  Original entry: 22500.00 × 50 quantity
  Partial exit 1: Exit at 22550.00, quantity 20
  Partial exit 2: Exit at 22600.00, quantity 30 (remaining)

Partial Exit 1 Gross P&L = (22550.00 - 22500.00) × 20 = 100.00 × 20 = 2000.00
Partial Exit 2 Gross P&L = (22600.00 - 22500.00) × 30 = 100.00 × 30 = 3000.00
Total Gross P&L = 2000.00 + 3000.00 = 5000.00
```

**Note**: The last exit price becomes the "exit_price" for the trade record, 
but all partial exits are stored in a trade_legs table for historical accuracy.

### 4.2 Multiple Entries
When a trade has multiple entries (scaling in), each entry is recorded separately.

```
Entry 1: Price 22500.00, Quantity 25
Entry 2: Price 22450.00, Quantity 25 (averaging down)

Each entry has its own P&L calculation when exited.
```

## 5. Short Option Position Calculations

### 5.1 Short Option P&L
For short option positions, the P&L calculation is the same as short positions, 
but with specific considerations:

```
Gross P&L = (Entry Price − Exit Price) × Quantity

For short CE/PE:
  - Premium received at entry
  - Premium paid at exit
  - P&L = Premium received - Premium paid (per unit) × Quantity
```

### 5.2 Expiry Settlement
At option expiry:
- In-the-money options: Exercise/assignment occurs
- Out-of-the-money options: Expire worthless (max profit for seller)

**Settlement Logic:**
```dart
if (option_type == 'CE' && underlying_price >= strike_price) {
  // ITM CE for buyer, short position loses
  gross_p&l = (strike_price - entry_price) * quantity; // for short
} else if (option_type == 'PE' && underlying_price <= strike_price) {
  // ITM PE for buyer, short position loses  
  gross_p&l = (entry_price - strike_price) * quantity; // for short
} else {
  // OTM options expire worthless
  gross_p&l = premium_received * quantity; // max profit for short
}
```

**Never fabricate prices**: If underlying price at expiry is unknown, 
mark as null and display "Settlement pending" or "Price unknown".

## 6. Charge Calculations

### 6.1 Configurable Rates
All trading charges are stored as configurable rates per user/broker:

| Charge Type | Rate Format | Example |
|-------------|-------------|---------|
| Brokerage | Percentage or flat | 0.05% or ₹20 per trade |
| STT | Percentage | 0.025% (delivery), 0.001% (intraday) |
| Exchange Transaction Charge | Percentage | Varies by exchange |
| GST | Percentage | 18% of (brokerage + STT + EXC) |
| SEBI Charge | Flat | ₹10 per crore |
| Stamp Duty | Percentage | Varies by state (0.01% to 0.02%) |
| Other Charges | Flat/Percentage | SEF, GST on brokerage, etc. |

### 6.2 Automatic Calculation Logic
```
Subtotal = Brokerage + STT + Exchange Transaction Charge
GST = Subtotal × GST_Rate / 100
Total Charges = Subtotal + GST + SEBI_Charge + Stamp_Duty + Other_Charges
```

### 6.3 Estimated vs Confirmed Charges
- **Estimated**: Based on user-configured rates (display in light color/gray)
- **Confirmed**: Based on broker statement (display in normal color/green)
- **Difference**: Display "Estimated: ₹92.50 | Confirmed: ₹87.20 | Difference: ₹5.30"

## 7. R-Multiple and Risk-Reward Edge Cases

### 7.1 Zero Denominator Handling
```
If planned_risk = 0:
  - Display: "Risk not defined" 
  - Do not calculate R-multiple
  - Flag for user review

If net_p&l = 0 and planned_risk > 0:
  - R-multiple = 0
  - Display: "Breakeven trade"

If planned_risk < 0 (invalid):
  - Error: "Invalid risk amount"
  - Do not calculate
```

### 7.2 Missing Stop-Loss
- If stop-loss price is not defined, risk amount cannot be calculated
- Display: "Risk: N/A (stop-loss not defined)"
- R-multiple: Cannot calculate
- Trade can still be saved, but marked as "missing risk management data"

## 8. Unit Tests - Verified Examples

### Test 1: Long Position P&L
```
Input:
  Entry: 22500.00
  Exit: 22650.50
  Qty: 25
  Charges: 92.50

Expected:
  Gross P&L: 3762.50
  Net P&L: 3670.00
```

### Test 2: Short Position P&L
```
Input:
  Entry: 22500.00
  Exit: 22400.00
  Qty: 25
  Charges: 75.00

Expected:
  Gross P&L: 2500.00
  Net P&L: 2425.00
```

### Test 3: Partial Exit
```
Input:
  Entry: 22500.00 × 50 qty
  Exit 1: 22550.00 × 20 qty
  Exit 2: 22600.00 × 30 qty
  Charges: 50.00 (total)

Expected:
  Gross P&L 1: 1000.00
  Gross P&L 2: 3000.00
  Total Gross P&L: 4000.00
  Net P&L: 3950.00
```

### Test 4: Zero Trades Edge Case
```
Input: No trades

Expected:
  Win Rate: 0%
  Average Win: 0
  Average Loss: 0
  Profit Factor: "N/A"
  Expectancy: 0
```

### Test 5: All Winning Trades
```
Input: 10 trades, all winning, total P&L 5000.00

Expected:
  Win Rate: 100%
  Profit Factor: "∞" or "Unlimited"
  Expectancy: Average win per trade
```

### Test 6: All Losing Trades
```
Input: 10 trades, all losing, total P&L -3000.00

Expected:
  Win Rate: 0%
  Profit Factor: 0
  Expectancy: Negative value
```

### Test 7: Expectancy Calculation
```
Input:
  Total trades: 50
  Winning: 30, losing: 20
  Total winning P&L: 6000.00
  Total losing P&L: 2500.00

Expected:
  Win Rate: 0.6
  Loss Rate: 0.4
  Average Win: 200.00 (6000/30)
  Average Loss: 125.00 (2500/20)
  Expectancy: (0.6 × 200.00) - (0.4 × 125.00) = 120.00 - 50.00 = 70.00
```