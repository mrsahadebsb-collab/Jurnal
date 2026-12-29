# Barman Trading Journal - MVP Feature List and Priorities

## MVP Core Features (Minimum Viable Product)

### 1. Authentication
- [x] User registration with email/phone
- [x] Login with JWT access and refresh tokens
- [x] Password hashing with Argon2id
- [x] Forgot password functionality
- [x] Secure token storage (encrypted shared preferences)
- [x] Session management (logout on token expiry)

### 2. Trade Entry
- [x] Comprehensive trade entry form
  - Basic info: date, time, instrument, direction, quantity, price
  - Risk management: stop-loss, target, planned risk-reward
  - Trading costs: brokerage, STT, GST, SEBI, stamp duty
  - Journal notes: entry reason, exit reason, market conditions, tags
  - Psychology: emotion tracking before/during/after
- [x] Automatic cost calculation with configurable rates
- [x] Distinction between estimated and confirmed charges
- [x] Trade ID generation (UUID)

### 3. P&L Calculation Engine
- [x] Long position: (Exit Price − Entry Price) × Quantity
- [x] Short position: (Entry Price − Exit Price) × Quantity
- [x] Net P&L = Gross P&L − Total Charges
- [x] R-multiple = Net P&L / Planned Risk
- [x] Profit Factor = Total Winning P&L / |Total Losing P&L|
- [x] Expectancy = (Win Rate × Average Win) − (Loss Rate × Average Loss)
- [x] Handling of partial exits, multiple entries/exits
- [x] Zero denominator handling
- [x] Unit tests with verified examples

### 4. Local Database
- [x] SQLite database for offline storage
- [x] Trade record model with all fields
- [x] Database migration support
- [x] Offline trade entry capability
- [x] Offline trade editing capability

### 5. Dashboard
- [x] Today's realized P&L
- [x] Weekly P&L
- [x] Monthly P&L
- [x] Total net P&L
- [x] Win rate percentage
- [x] Total trades count
- [x] Average winning trade
- [x] Average losing trade
- [x] Profit factor
- [x] Expectancy
- [x] Maximum drawdown
- [x] Average R-multiple
- [x] Trading streak
- [x] Total trading charges
- [x] INR formatting
- [x] Asia/Kolkata timezone

### 6. Trade History/List
- [x] List of all trades with summary cards
- [x] Search and filter functionality
- [x] Trade details screen
- [x] Trade edit capability
- [x] Trade delete with confirmation

### 7. Basic Analytics
- [x] Strategy-wise profitability
- [x] Instrument-wise profitability
- [x] Winning vs losing trades
- [x] Basic charts and graphs

### 8. UI/UX
- [x] Bottom navigation bar: Dashboard, Trades, Add Trade, Analytics, Settings
- [x] Light mode and dark mode
- [x] Responsive layouts (Android and iOS)
- [x] Accessible contrast ratios
- [x] Green for profit, red for loss
- [x] Empty states
- [x] Loading states
- [x] Error states
- [x] Confirmation before deleting trades

### 9. Configuration
- [x] Configurable trading cost rates (brokerage, STT, GST, etc.)
- [x] Configurable risk parameters (max risk per trade, max daily loss)

## Phase 2 (Advanced Journal) Features

### 1. Trading Calendar
- [ ] Monthly calendar with daily net P&L
- [ ] Daily trade count
- [ ] Winning/losing day indicators
- [ ] Tap-to-view trades for a specific date
- [ ] Daily discipline score

### 2. Strategy Management
- [ ] Create, edit, archive strategies
- [ ] Strategy versions and history
- [ ] Performance statistics per strategy
- [ ] Example templates (EMA, SuperTrend, Breakout, Pullback, RSI divergence, etc.)
- [ ] Entry/exit conditions configuration

### 3. Psychology Tracker
- [ ] Emotion recording (fear, greed, FOMO, revenge, overconfidence, impatience, hesitation, anxiety, discipline, neutral)
- [ ] Mistake tracking (early exit, late entry, stop-loss violation, overtrading, no plan, excessive position size, averaging losing trade, target modification, unplanned trade, trading without confirmation)
- [ ] Multiple mistakes per trade
- [ ] Behavioral pattern identification

### 4. Risk Calculator
- [ ] Position size calculator
- [ ] Stop-loss risk calculator
- [ ] Risk-reward calculator
- [ ] Capital allocation tracker
- [ ] Daily/weekly/month loss limit warnings
- [ ] Overtrading warnings
- [ ] Consecutive-loss warnings
- [ ] Discipline score

### 5. Trade Psychology Dashboard
- [ ] Emotion frequency analysis
- [ ] Mistake pattern detection
- [ ] Discipline score history

### 6. Screenshot Attachments
- [ ] Image capture or gallery selection
- [ ] Attachment storage and display
- [ ] Optimization for mobile storage

## Phase 3 (Cloud and Import) Features

### 1. Backend Infrastructure
- [ ] FastAPI application
- [ ] PostgreSQL database
- [ ] Docker containers
- [ ] Docker Compose for local development
- [ ] GitHub Actions CI/CD

### 2. Authentication (Backend)
- [ ] POST /api/v1/auth/register
- [ ] POST /api/v1/auth/login
- [ ] POST /api/v1/auth/refresh
- [ ] POST /api/v1/auth/logout
- [ ] POST /api/v1/auth/forgot-password
- [ ] Argon2id password hashing
- [ ] JWT access and refresh tokens
- [ ] Per-user data isolation

### 3. Cloud Synchronization
- [ ] Sync metadata per user
- [ ] Conflict detection on merge
- [ ] Policy: "last-write-wins" with user notification for critical changes
- [ ] Automatic sync when connectivity returns
- [ ] Sync status indicators in UI

### 4. CSV Import
- [ ] Generic CSV importer
- [ ] Column mapping interface
- [ ] Trade preview before import
- [ ] Duplicate detection
- [ ] Validation errors display
- [ ] Missing-data warnings
- [ ] Charge reconciliation
- [ ] Import history
- [ ] Rollback of imported batches
- [ ] Manual corrections after import

### 5. Broker Adapters
- [ ] Generic CSV (initial)
- [ ] Flattrade adapter (if sample statement available)
- [ ] Extensible architecture for future brokers (Zerodha, Shoonya, Dhan, FYERS)

## Phase 4 (Advanced Analytics) Features

### 1. Advanced Filters
- [ ] Date range filter
- [ ] Instrument filter
- [ ] Strategy filter
- [ ] Trade direction (long/short) filter
- [ ] Option type (CE/PE) filter
- [ ] Expiry filter
- [ ] Day of week filter
- [ ] Entry time filter
- [ ] Exit time filter
- [ ] Emotion filter
- [ ] Mistake filter
- [ ] Tags filter
- [ ] Winning/losing filter

### 2. Analytics Reports
- [ ] Strategy-wise profitability
- [ ] Instrument-wise profitability
- [ ] Long vs short performance
- [ ] CE vs PE performance
- [ ] Time-of-day performance
- [ ] Day-of-week performance
- [ ] Average holding duration
- [ ] Largest winner and loser
- [ ] Maximum consecutive wins and losses
- [ ] Average R-multiple
- [ ] Drawdown duration
- [ ] Risk-adjusted performance
- [ ] Rule-compliant vs non-compliant trades
- [ ] Emotional vs disciplined trades
- [ ] Early-exit impact analysis

### 3. Behavioral Analysis
- [ ] Exiting profitable trades too early pattern detection
- [ ] Increasing position size after losses
- [ ] Overtrading after consecutive losses
- [ ] Poor performance during specific hours
- [ ] Repeated stop-loss violations
- [ ] Low discipline associated with negative expectancy
- [ ] Sample size display for each observation
- [ ] Correlation vs causation warnings

### 4. Export Formats
- [ ] CSV export with date-range selection
- [ ] Excel (.xlsx) export
- [ ] PDF report generation
- [ ] JSON backup export
- [ ] Sharing through native mobile share sheet

## Phase 5 (Production) Features

### 1. Security Hardening
- [ ] Security penetration testing
- [ ] Dependency vulnerability scanning
- [ ] Environment-based configuration
- [ ] No hardcoded secrets
- [ ] HTTPS enforcement
- [ ] API rate limiting
- [ ] Audit logging for critical changes

### 2. Performance Optimization
- [ ] Database query optimization
- [ ] Cache strategy for frequently accessed data
- [ ] Image optimization for attachments
- [ ] Lazy loading for trade lists

### 3. Testing
- [ ] Unit tests (>90% coverage)
- [ ] Integration tests
- [ ] Widget tests
- [ ] Offline synchronization tests
- [ ] Edge case tests (zero trades, all winning/losing, duplicate imports, etc.)

### 4. Deployment
- [ ] Android release build (app signing)
- [ ] iOS release preparation (certificates, provisioning profiles)
- [ ] Docker production deployment
- [ ] CI/CD pipeline fully operational
- [ ] Monitoring and error reporting (Sentry or similar)

### 5. Documentation
- [ ] User manual
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Development setup instructions
- [ ] Deployment instructions
- [ ] Security checklist
- [ ] Future enhancement roadmap