# Barman Trading Journal - API Contract

## 1. Base URL
`https://api.barman.trading/journal/v1/`

## 2. Authentication

All API endpoints require authentication unless otherwise noted. 
Authentication is handled via JWT access tokens and refresh tokens.

### 2.1 Headers
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

### 2.2 Token Types
- **Access Token**: Short-lived (15 minutes), contains user UUID
- **Refresh Token**: Long-lived (30 days), used to obtain new access tokens
- Both tokens are UUID v4 strings

### 2.3 Auth Endpoints

#### POST /api/v1/auth/register
Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "full_name": "User Name",
  "time_zone": "Asia/Kolkata",
  "currency": "INR"
}
```

**Response (201):**
```json
{
  "access_token": "uuid-string",
  "refresh_token": "uuid-string",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "uuid": "user-uuid",
    "email": "user@example.com",
    "full_name": "User Name",
    "is_active": true
  }
}
```

**Response (400):**
```json
{
  "detail": "Email already registered"
}
```

#### POST /api/v1/auth/login
Login user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200):** Same as register response.

**Response (401):** Invalid credentials.

#### POST /api/v1/auth/refresh
Refresh access token using refresh token.

**Request:**
```json
{
  "refresh_token": "uuid-string"
}
```

**Response (200):**
```json
{
  "access_token": "new-uuid-string",
  "token_type": "bearer",
  "expires_in": 900
}
```

**Response (401):** Invalid or expired refresh token.

#### POST /api/v1/auth/logout
Logout user and invalidate tokens.

**Request:** 
```json
{
  "refresh_token": "uuid-string"
}
```

**Response (204):** No content.

#### POST /api/v1/auth/forgot-password
Initiate password reset.

**Request:**
```json
{
  "email": "user@example.com"
}
```

**Response (202):** Reset initiation successful.

### 3. Trade Endpoints

#### GET /api/v1/trades
List trades with pagination and filtering.

**Query Parameters:**
- `page`: int (default: 1)
- `page_size`: int (default: 50, max: 200)
- `instrument`: string (filter)
- `strategy`: string (filter)
- `direction`: string (LONG/SHORT)
- `status`: string (OPEN/CLOSED/SETTLED)
- `date_from`: ISO date string
- `date_to`: ISO date string
- `min_p&l`: decimal
- `max_p&l`: decimal

**Response (200):**
```json
{
  "trades": [...],
  "page": 1,
  "page_size": 50,
  "total_count": 123,
  "total_pages": 3
}
```

#### POST /api/v1/trades
Create a new trade.

**Request:**
```json
{
  "trade_id": "TR-20240115-001",
  "user_id": "user-uuid",
  "instrument": "NIFTY",
  "segment": "NFO",
  "strategy": "EMA Crossover",
  "direction": "LONG",
  "entry_time": "2024-01-15T09:15:00+05:30",
  "exit_time": "2024-01-15T15:30:00+05:30",
  "entry_price": 22500.00,
  "exit_price": 22650.50,
  "quantity": 25,
  "lot_size": 25,
  "expiry_date": "2024-01-31",
  "strike_price": 22500.00,
  "option_type": "CE",
  
  -- Risk management
  "planned_risk": 5000.00,
  "stop_loss_price": 22400.00,
  "target_price": 22700.00,
  "planned_risk_reward_ratio": 2.0,
  "actual_r_multiple": 3.1,
  "max_adverse_excursion": 800.00,
  "max_favorable_excursion": 2000.00,
  
  -- Trading costs
  "brokerage": 20.00,
  "stt": 15.00,
  "exchange_transaction_charge": 10.50,
  "gst": 12.00,
  "sebi_charge": 5.00,
  "stamp_duty": 25.00,
  "other_charges": 5.00,
  "total_charges": 92.50,
  
  -- P&L (calculated server-side, but can be provided)
  "gross_p&l": 3750.00,
  "net_p&l": 3657.50,
  
  -- Journal fields
  "entry_reason": "EMA 20 crossed above EMA 50 with volume confirmation",
  "exit_reason": "Target hit at R:R 2:1",
  "market_trend": "Bullish",
  "market_conditions": "Normal volatility",
  "confidence_level": "HIGH",
  "lessons_learned": "Wait for second confirmation",
  
  -- Psychology
  "emotions": ["discipline", "confidence"],
  "mistakes": [],
  
  -- Tags
  "tag_ids": ["tag-uuid-1", "tag-uuid-2"]
}
```

**Response (201):** Created trade object.

**Response (400):** Validation errors.

#### GET /api/v1/trades/{trade_id}
Get a single trade by UUID.

**Response (200):** Trade object.

**Response (404):** Trade not found or not owned by user.

#### PATCH /api/v1/trades/{trade_id}
Partially update a trade.

**Request body:** Same fields as POST, but all optional.

**Response (200):** Updated trade.

**Response (400):** Validation errors.

#### DELETE /api/v1/trades/{trade_id}
Soft delete a trade (set status to CLOSED or is_active = false).

**Response (204):** No content.

### 4. Analytics Endpoints

#### GET /api/v1/analytics/summary
Get summary analytics for the user.

**Query Parameters:**
- `date_from`: ISO date string (optional)
- `date_to`: ISO date string (optional)

**Response (200):**
```json
{
  "total_trades": 150,
  "winning_trades": 92,
  "losing_trades": 58,
  "win_rate": 61.33,
  "total_net_p&l": 45250.00,
  "total_gross_p&l": 48900.00,
  "total_charges": 3650.00,
  "profit_factor": 1.87,
  "expectancy": 245.67,
  "max_drawdown": 8950.00,
  "max_drawdown_duration": "2024-03-10 to 2024-03-18",
  "average_win": 850.50,
  "average_loss": 425.25,
  "average_r_multiple": 1.67,
  "trading_streak": {
    "current": 3,
    "longest_winning": 7,
    "longest_losing": 4
  },
  "today": {
    "net_p&l": 250.00,
    "trades": 2,
    "win_rate": 100.0
  },
  "this_week": {
    "net_p&l": 1250.00,
    "trades": 8,
    "win_rate": 75.0
  },
  "this_month": {
    "net_p&l": 5250.00,
    "trades": 22,
    "win_rate": 63.64
  }
}
```

#### GET /api/v1/analytics/equity-curve
Get equity curve data.

**Query Parameters:**
- `date_from`: ISO date string (optional)
- `date_to`: ISO date string (optional)
- `interval`: "daily" | "weekly" | "monthly" (default: "daily")

**Response (200):**
```json
{
  "interval": "daily",
  "labels": ["2024-01-01", "2024-01-02", ...],
  "net_p&l": [150.00, -75.50, ...],
  "cumulative_p&l": [150.00, 74.50, -1.00, ...]
}
```

#### GET /api/v1/analytics/calendar
Get daily P&L calendar data.

**Query Parameters:**
- `date_from`: ISO date string (optional)
- `date_to`: ISO date string (optional)

**Response (200):**
```json
{
  "calendar": [
    {
      "date": "2024-01-15",
      "net_p&l": 250.00,
      "trade_count": 2,
      "winning": true,
      "discipline_score": 85,
      "trade_count_today": 2
    },
    ...
  ]
}
```

#### GET /api/v1/analytics/strategies
Get strategy performance.

**Response (200):**
```json
{
  "strategies": [
    {
      "strategy_id": "strat-uuid",
      "name": "EMA Crossover",
      "total_trades": 45,
      "winning_trades": 30,
      "losing_trades": 15,
      "win_rate": 66.67,
      "net_p&l": 18500.00,
      "profit_factor": 2.1,
      "average_r_multiple": 1.8,
      "is_default": true
    },
    ...
  ]
}
```

#### GET /api/v1/analytics/instruments
Get instrument performance.

**Response (200):** Array of instrument performance objects.

#### GET /api/v1/analytics/psychology
Get psychology and mistake analysis.

**Response (200):**
```json
{
  "emotion_frequencies": {
    "discipline": 85,
    "anxiety": 42,
    "greed": 38,
    ...
  },
  "mistake_frequencies": {
    "early_exit": 23,
    "stop_loss_violation": 15,
    "overtrading": 12,
    ...
  },
  "discipline_score_history": [85, 78, 92, ...],
  "average_discipline_score": 82.5
}
```

#### GET /api/v1/analytics/drawdown
Get drawdown analysis.

**Response (200):**
```json
{
  "current_drawdown": -500.00,
  "max_drawdown": -8950.00,
  "max_drawdown_start": "2024-03-10",
  "max_drawdown_end": "2024-03-18",
  "drawdown_recovery": 350.00,
  "drawdown_duration_days": 8,
  "recent_drawdowns": [
    {
      "start": "2024-01-15",
      "end": "2024-01-20",
      "depth": -320.00,
      "duration": 5
    }
  ]
}
```

### 5. Strategy Endpoints

#### GET /api/v1/strategies
List user's strategies.

**Response (200):** Array of strategy summaries.

#### POST /api/v1/strategies
Create a new strategy.

**Request:**
```json
{
  "name": "EMA 20/50 Crossover",
  "description": "EMA 20 crossing above EMA 50 with volume confirmation",
  "entry_conditions": "EMA 20 > EMA 50 and volume > 3-month average",
  "exit_conditions": "EMA 20 crosses back below EMA 50 or R:R 1:1 hit",
  "stop_loss_rules": "2% below entry price",
  "target_rules": "2:1 risk-reward ratio",
  "time_filters": "9:15 AM to 3:30 PM only",
  "applicable_instruments": ["NIFTY", "BANKNIFTY", "STOCK"],
  "risk_parameters": {
    "max_risk_per_trade": 5000,
    "max_quantity": 50
  }
}
```

**Response (201):** Created strategy.

#### GET /api/v1/strategies/{strategy_id}
Get a single strategy with versions.

#### PATCH /api/v1/strategies/{strategy_id}
Update strategy.

#### POST /api/v1/strategies/{strategy_id}/versions
Create a new strategy version.

### 6. Risk Settings Endpoint

#### GET /api/v1/risk-settings
Get user's risk settings.

**Response (200):**
```json
{
  "trading_capital": 100000.00,
  "max_risk_per_trade": 5000.00,
  "max_daily_loss": 10000.00,
  "max_weekly_loss": 20000.00,
  "max_monthly_loss": 50000.00,
  "max_trades_per_day": 10,
  "max_open_positions": 3,
  "min_risk_reward_ratio": 1.50,
  "max_quantity": 10000.00
}
```

#### PATCH /api/v1/risk-settings
Update risk settings.

### 7. Import Endpoints

#### POST /api/v1/imports
Create an import batch.

**Request:**
```json
{
  "filename": "zerodha_statement_2024_01.csv",
  "file_type": "csv",
  "total_rows": 100
}
```

**Response (202):** Import started.

**Response (200) - Progress updates via WebSocket or polling:**
```json
{
  "batch_id": "import-uuid",
  "status": "PROCESSING",
  "processed_rows": 45,
  "total_rows": 100,
  "imported_rows": 40,
  "failed_rows": 5,
  "duplicate_rows": 0
}
```

#### GET /api/v1/imports/{batch_id}
Get import batch status.

#### POST /api/v1/imports/{batch_id}/rollback
Rollback an import batch.

### 8. Report Endpoints

#### GET /api/v1/reports/daily
Get daily trading report.

**Query Parameters:**
- `date`: ISO date string

#### GET /api/v1/reports/weekly
Get weekly performance report.

**Query Parameters:**
- `date_from`: ISO date string
- `date_to`: ISO date string

#### GET /api/v1/reports/monthly
Get monthly performance report.

**Query Parameters:**
- `date_from`: ISO date string
- `date_to`: ISO date string

#### GET /api/v1/reports/yearly
Get yearly summary report.

**Query Parameters:**
- `year`: integer (e.g., 2024)

#### GET /api/v1/reports/strategy/{strategy_id}
Get strategy report.

#### GET /api/v1/reports/psychology
Get psychology report.

#### GET /api/v1/reports/mistake
Get mistake analysis report.

#### GET /api/v1/reports/risk
Get risk management report.

### 9. Sync Endpoints

#### GET /api/v1/sync/status
Get sync status.

**Response (200):**
```json
{
  "is_online": true,
  "pending_syncs": 0,
  "last_sync": "2024-01-15T15:30:00+05:30",
  "conflicts_resolved": 0
}
```

#### POST /api/v1/sync/trades
Sync trades from client.

**Request:**
```json
{
  "trades": [...], -- Array of trade objects with local changes
  "version": "timestamp-or-version"
}
```

**Response (200):**
```json
{
  "synced": 5,
  "conflicts": 0,
  "conflicts_resolved": 0,
  "new_records": 2,
  "updated_records": 3
}
```

### 10. OpenAPI Documentation
- Auto-generated at `/api/v1/docs` (Swagger UI)
- Auto-generated at `/api/v1/redoc` (ReDoc)
- Schema defined in `openapi.yaml` at root

### 11. Error Format
All error responses follow a consistent format:
```json
{
  "detail": "Specific error message",
  "error_code": "VALIDATION_ERROR | NOT_FOUND | AUTHENTICATION_ERROR | AUTHORIZATION_ERROR | RATE_LIMITED",
  "timestamp": "ISO datetime",
  "path": "/api/v1/trades"
}
```

### 12. Rate Limiting
- **General API**: 100 requests/minute per user
- **Auth endpoints**: 10 requests/minute per IP
- **Import endpoints**: 5 requests/minute per user
- **Report endpoints**: 20 requests/minute per user

Rate limit header included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: timestamp
```