# Barman Trading Journal - Database ER Diagram

## 1. Overview
Normalized relational schema using PostgreSQL. All tables use UUID primary keys. 
Soft deletes used where appropriate (is_active, is_archived flags). 
All monetary values stored as DECIMAL(19, 4) for precision.

## 2. Entity Relationship Diagram

```
┌─────────────┐      ┌────────────────────┐      ┌─────────────────┐
│    users     │──────│    trades          │──────│   attachments   │
│ (UUID PK)    │      │ (UUID PK, FK→users)│      │ (UUID PK, FK→users)│
│              │      │                      │      │                 │
│ - name       │      │ - uuid             │      │ - uuid          │
│ - email      │      │ - user_id          │      │ - user_id       │
│ - password   │      │ - trade_id (if leg)│      │ - filename      │
│ - created_at │      │ - instrument       │      │ - file_path     │
│ - updated_at │      │ - entry_time       │      │ - mime_type     │
│ - is_active  │      │ - exit_time        │      │ - uploaded_at   │
└──────┬───────┘      │ - entry_price      │      │                 │
       │               │ - exit_price       │      └─────────────────┘
       │               │ - quantity         │
       │               │ - side (LONG/SHORT)│
       │               │ - strategy_id (FK) │
       │               │ - status (OPEN/CLOSED)│
       │               │ - net_p&l          │
       │               │ - gross_p&l        │
       │               │ - total_charges      │
       │               │ - r_multiple         │
       │               │ - created_at         │
       │               │ - updated_at         │
       │               └──────────────────────┘
       │
       │
┌─────────────┐      ┌────────────────────┐
│ strategies   │──────│   strategy_versions│
│ (UUID PK)    │      │ (UUID PK, FK→strategies)│
│              │      │                      │
│ - name       │      │ - uuid               │
│ - description│      │ - strategy_id        │
│ - is_active  │      │ - version_number     │
│ - created_at │      │ - entry_conditions   │
│ - updated_at │      │ - exit_conditions    │
│            │      │ - stop_loss_rules    │
│            │      │ - target_rules       │
│            │      │ - risk_parameters    │
│            │      │ - created_at         │
│            │      │ - is_default         │
└──────┬───────┘      └──────────────────────────┘
       │
       │
┌─────────────┐
│   tags       │
│ (UUID PK)    │
│              │
│ - name         │
│ - color        │
│ - user_id     │
│ - created_at   │
└──────┬───────┘
       │
       │──────────────┐
       │   trade_tags │──────┐
       │   (junction) │     │
       │   (PK: trade_id + tag_id)│ │
       │                 │     │
       │                 │     │
       ▼                 ▼     ▼
┌─────────────┐      ┌─────────────────┐
│   emotions   │      │   mistakes      │
│ (UUID PK)    │      │ (UUID PK)       │
│              │      │                 │
│ - name       │      │ - code          │
│ - category   │      │ - description   │
│ - user_id    │      │ - category      │
│ - created_at │      │ - severity      │
└──────┬───────┘      │ - user_id       │
       │             │ - created_at    │
       │             └─────────────────┘
       │
       │───────────────────────┐
       │   trade_emotions       │
       │   (junction)           │
       │   (PK: trade_id + emo_id)││
       │                       ││
       ▼                       ▼▼
┌─────────────┐      ┌─────────────────┐
│   trades     │      │   trade_mistakes│
│ (FK reference)│     │   (junction)    │
│               │     │   (PK: trade_id + mis_id)││
│               │     │                 ││
└─────────────┘      └─────────────────┘

┌─────────────┐
│ risk_settings│
│ (UUID PK, FK→users, unique)│
│                              │
│ - trading_capital            │
│ - max_risk_per_trade          │
│ - max_daily_loss             │
│ - max_weekly_loss             │
│ - max_monthly_loss            │
│ - max_trades_per_day          │
│ - max_open_positions          │
│ - min_risk_reward_ratio       │
│ - max_quantity                │
│ - created_at                  │
│ - updated_at                  │
└─────────────────────────────┘

┌─────────────┐
│ daily_summaries│
│ (UUID PK, FK→users, unique on (user_id, summary_date))│
│                              │
│ - user_id                    │
│ - summary_date (DATE)        │
│ - total_trades               │
│ - winning_trades             │
│ - losing_trades              │
│ - net_p&l                   │
│ - gross_p&l                 │
│ - total_charges              │
│ - max_drawdown               │
│ - discipline_score           │
│ - created_at                 │
│ - updated_at                 │
└─────────────────────────────┘

┌─────────────┐
│ audit_logs   │
│ (UUID PK)                                   │
│                              │
│ - user_id                    │
│ - action (INSERT/UPDATE/DELETE)│
│ - entity_type (trade/user/etc)│
│ - entity_id (UUID)            │
│ - old_values (JSONB)          │
│ - new_values (JSONB)          │
│ - ip_address                  │
│ - user_agent                  │
│ - created_at                  │
└─────────────────────────────┘
```

## 3. Detailed Table Designs

### 3.1 users Table
```sql
CREATE TABLE users (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    full_name VARCHAR(255),
    time_zone VARCHAR(50) DEFAULT 'Asia/Kolkata',
    currency VARCHAR(3) DEFAULT 'INR',
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.2 trades Table
```sql
CREATE TABLE trades (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE CASCADE,
    strategy_id UUID REFERENCES strategies(uuid),
    
    -- Basic Trade Information
    trade_id VARCHAR(50) UNIQUE, -- Human-readable trade ID
    instrument VARCHAR(50) NOT NULL,
    underlying_symbol VARCHAR(50),
    segment VARCHAR(50), -- NSE, BSE, NFO, BFO, etc.
    strategy VARCHAR(100),
    direction VARCHAR(10) CHECK (direction IN ('LONG', 'SHORT')),
    entry_time TIMESTAMP WITH TIME ZONE NOT NULL,
    exit_time TIMESTAMP WITH TIME ZONE,
    
    -- Pricing
    entry_price DECIMAL(19, 4) NOT NULL,
    exit_price DECIMAL(19, 4),
    
    -- Quantity and Size
    quantity DECIMAL(19, 4) NOT NULL,
    lot_size DECIMAL(19, 4),
    expiry_date DATE,
    strike_price DECIMAL(19, 4),
    option_type VARCHAR(10) CHECK (option_type IN ('CE', 'PE', 'NONE')),
    
    -- P&L Calculations (stored, not computed at query time)
    gross_p&l DECIMAL(19, 4),
    net_p&l DECIMAL(19, 4),
    
    -- Risk Management
    planned_risk DECIMAL(19, 4),
    stop_loss_price DECIMAL(19, 4),
    target_price DECIMAL(19, 4),
    planned_risk_reward_ratio DECIMAL(19, 4),
    actual_r_multiple DECIMAL(19, 4),
    max_adverse_excursion DECIMAL(19, 4),
    max_favorable_excursion DECIMAL(19, 4),
    
    -- Trading Costs
    brokerage DECIMAL(19, 4) DEFAULT 0,
    stt DECIMAL(19, 4) DEFAULT 0,
    exchange_transaction_charge DECIMAL(19, 4) DEFAULT 0,
    gst DECIMAL(19, 4) DEFAULT 0,
    sebi_charge DECIMAL(19, 4) DEFAULT 0,
    stamp_duty DECIMAL(19, 4) DEFAULT 0,
    other_charges DECIMAL(19, 4) DEFAULT 0,
    total_charges DECIMAL(19, 4) DEFAULT 0,
    
    -- Status
    status VARCHAR(20) DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'CLOSED', 'SETTLED')),
    is_partial_exit BOOLEAN DEFAULT FALSE,
    
    -- Journal Fields
    entry_reason TEXT,
    exit_reason TEXT,
    market_trend TEXT,
    support_resistance TEXT,
    market_conditions TEXT,
    confidence_level VARCHAR(20) CHECK (confidence_level IN ('VERY_LOW', 'LOW', 'MODERATE', 'HIGH', 'VERY_HIGH')),
    lessons_learned TEXT,
    
    -- Psychology
    emotions JSONB, -- JSON array of emotion codes
    mistakes JSONB, -- JSON array of mistake codes
    
    -- Tags (normalized via trade_tags junction)
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.3 trade_tags Junction Table
```sql
CREATE TABLE trade_tags (
    trade_id UUID REFERENCES trades(uuid) ON DELETE CASCADE,
    tag_id UUID REFERENCES tags(uuid) ON DELETE CASCADE,
    PRIMARY KEY (trade_id, tag_id)
);
```

### 3.4 emotions Table
```sql
CREATE TABLE emotions (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    category VARCHAR(50) DEFAULT 'primary', -- primary, secondary, background
    color VARCHAR(7) DEFAULT '#3B82F6',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Pre-defined emotions (insert on first run)
-- fear, greed, fomo, revenge, overconfidence, impatience, hesitation, anxiety, discipline, neutral
```

### 3.5 mistakes Table
```sql
CREATE TABLE mistakes (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE CASCADE,
    code VARCHAR(50) NOT NULL, -- e.g., 'early_exit', 'late_entry', 'stop_loss_violation', etc.
    description TEXT,
    category VARCHAR(50) DEFAULT 'behavioral',
    severity VARCHAR(20) DEFAULT 'medium', -- low, medium, high
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Pre-defined mistakes (insert on first run)
-- early_exit, late_entry, stop_loss_violation, overtrading, 
-- no_trading_plan, excessive_position_size, 
-- averaging_a_losing_trade, target_modification, 
-- unplanned_trade, trading_without_confirmation
```

### 3.6 trade_mistakes Junction Table
```sql
CREATE TABLE trade_mistakes (
    trade_id UUID REFERENCES trades(uuid) ON DELETE CASCADE,
    mistake_id UUID REFERENCES mistakes(uuid) ON DELETE CASCADE,
    PRIMARY KEY (trade_id, mistake_id)
);
```

### 3.7 trade_emotions Junction Table
```sql
CREATE TABLE trade_emotions (
    trade_id UUID REFERENCES trades(uuid) ON DELETE CASCADE,
    emotion_id UUID REFERENCES emotions(uuid) ON DELETE CASCADE,
    PRIMARY KEY (trade_id, emotion_id)
);
```

### 3.8 strategies Table
```sql
CREATE TABLE strategies (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE SET NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    is_default BOOLEAN DEFAULT FALSE,
    version VARCHAR(20) DEFAULT '1.0',
    entry_conditions TEXT,
    exit_conditions TEXT,
    stop_loss_rules TEXT,
    target_rules TEXT,
    time_filters TEXT,
    applicable_instruments JSONB DEFAULT '["NIFTY", "BANKNIFTY", "STOCK", "OPTION"]',
    risk_parameters JSONB DEFAULT '{}',
    performance_metrics JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.9 strategy_versions Table
```sql
CREATE TABLE strategy_versions (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    strategy_id UUID REFERENCES strategies(uuid) ON DELETE CASCADE,
    version_number VARCHAR(20) NOT NULL,
    entry_conditions TEXT,
    exit_conditions TEXT,
    stop_loss_rules TEXT,
    target_rules TEXT,
    risk_parameters JSONB,
    performance_statistics JSONB,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (strategy_id, version_number)
);
```

### 3.10 risk_settings Table
```sql
CREATE TABLE risk_settings (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE REFERENCES users(uuid) ON DELETE CASCADE,
    trading_capital DECIMAL(19, 2) DEFAULT 100000.00,
    max_risk_per_trade DECIMAL(19, 2) DEFAULT 5000.00,
    max_daily_loss DECIMAL(19, 2) DEFAULT 10000.00,
    max_weekly_loss DECIMAL(19, 2) DEFAULT 20000.00,
    max_monthly_loss DECIMAL(19, 2) DEFAULT 50000.00,
    max_trades_per_day INTEGER DEFAULT 10,
    max_open_positions INTEGER DEFAULT 3,
    min_risk_reward_ratio DECIMAL(10, 2) DEFAULT 1.50,
    max_quantity DECIMAL(19, 4) DEFAULT 10000.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.11 daily_summaries Table
```sql
CREATE TABLE daily_summaries (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE CASCADE,
    summary_date DATE NOT NULL,
    total_trades INTEGER DEFAULT 0,
    winning_trades INTEGER DEFAULT 0,
    losing_trades INTEGER DEFAULT 0,
    net_p&l DECIMAL(19, 2) DEFAULT 0.00,
    gross_p&l DECIMAL(19, 2) DEFAULT 0.00,
    total_charges DECIMAL(19, 2) DEFAULT 0.00,
    max_drawdown DECIMAL(19, 2) DEFAULT 0.00,
    discipline_score INTEGER DEFAULT 0, -- 0-100
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (user_id, summary_date)
);
```

### 3.12 audit_logs Table
```sql
CREATE TABLE audit_logs (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE SET NULL,
    action VARCHAR(20) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID NOT NULL,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.13 import_batches Table
```sql
CREATE TABLE import_batches (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(uuid) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    total_rows INTEGER DEFAULT 0,
    imported_rows INTEGER DEFAULT 0,
    failed_rows INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'IMPORTING', 'COMPLETED', 'FAILED', 'ROLLING_BACK')),
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    error_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3.14 import_rows Table
```sql
CREATE TABLE import_rows (
    uuid UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id UUID REFERENCES import_batches(uuid) ON DELETE CASCADE,
    row_number INTEGER NOT NULL,
    original_data JSONB,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'IMPORTED', 'FAILED', 'DUPLICATE')),
    error_message TEXT,
    matched_trade_uuid UUID REFERENCES trades(uuid),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 4. Indexes for Performance

```sql
-- Users table
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_active ON users(is_active);

-- Trades table
CREATE INDEX idx_trades_user_id ON trades(user_id);
CREATE INDEX idx_trades_created_at ON trades(created_at);
CREATE INDEX idx_trades_entry_time ON trades(entry_time);
CREATE INDEX idx_trades_instrument ON trades(instrument);
CREATE INDEX idx_trades_strategy ON trades(strategy_id);
CREATE INDEX idx_trades_status ON trades(status);
CREATE INDEX idx_trades_instrument_user ON trades(instrument, user_id);

-- Strategies table
CREATE INDEX idx_strategies_user_id ON strategies(user_id);
CREATE INDEX idx_strategies_active strategies(is_active);

-- Daily summaries
CREATE INDEX idx_daily_summaries_user_date ON daily_summaries(user_id, summary_date);

-- Audit logs
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at);

-- Import batches
CREATE INDEX idx_import_batches_user_id ON import_batches(user_id);
CREATE INDEX idx_import_batches_status ON import_batches(status);