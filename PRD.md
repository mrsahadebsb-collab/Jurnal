# Barman Trading Journal - Product Requirements Document

## 1. Vision
A professional, secure, and privacy-first mobile trading journal application helping traders record, analyze, and improve their trading performance through data-driven insights.

## 2. Target Audience
- Retail traders (intraday, swing, positional)
- Options and futures traders
- Stock and equity investors
- Traders in NIFTY, BANKNIFTY, SENSEX, and stock options
- Traders seeking behavioral improvement and risk management

## 3. Primary Objectives
- Record every trade accurately with complete P&L breakdown
- Track profit, loss, brokerage, and statutory charges
- Identify profitable and losing strategies
- Detect emotional and behavioral trading mistakes
- Prevent overtrading through risk limits
- Improve risk management and position sizing
- Review performance across daily, weekly, monthly, and yearly timeframes
- Analyze NIFTY, BANKNIFTY, SENSEX, Stock Options, Futures, and Equity trades
- Maintain complete control and ownership of trading data

## 4. Success Metrics
- Trade entry completed in under 2 minutes
- P&L calculations accurate to 2 decimal places
- 100% user data ownership (no external broker connections)
- Offline-first capability with sync when connectivity restores
- Negative P&L never fabricated; missing data displayed as null

## 5. out of Scope
- Broker integration or automated order execution
- Real-time market data feeds
- Automated technical analysis signals
- Social or copy-trading features
- Leveraged trading or margin financing

## 6. Technology Stack
- **Mobile**: Flutter 3.22+, Dart, Riverpod, GoRouter, Material Design 3
- **Backend**: Python 3.12+, FastAPI, SQLAlchemy, Pydantic, Alembic
- **Database**: PostgreSQL (production), SQLite (offline mobile)
- **Charts**: fl_chart, charting utilities
- **Build**: Docker, Docker Compose, GitHub Actions
- **Formatting**: INR currency, Asia/Kolkata timezone

## 7. Phase Gates / Acceptance Criteria

### Phase 1 (MVP) Acceptance Criteria
- [ ] User registration and login with JWT authentication
- [ ] Manual trade entry form with all required fields
- [ ] P&L calculation engine verified with test cases
- [ ] Local SQLite database with offline trade entry
- [ ] Basic dashboard with key metrics
- [ ] Dark mode support
- [ ] JWT refresh token handling
- [ ] All financial calculations match specification

### Phase 2 (Advanced Journal) Acceptance Criteria
- [ ] Trading calendar with daily P&L
- [ ] Strategy management (create, edit, archive)
- [ ] Psychology and mistake tracker
- [ ] Risk calculator
- [ ] Discipline score calculation
- [ ] Screenshot attachment

### Phase 3 (Cloud and Import) Acceptance Criteria
- [ ] FastAPI backend running with PostgreSQL
- [ ] Cloud synchronization with conflict detection
- [ ] Generic CSV import with column mapping
- [ ] Flattrade adapter (if sample statement provided)
- [ ] Authentication security (Argon2id hashing)
- [ ] Automated database backups

### Phase 4 (Advanced Analytics) Acceptance Criteria
- [ ] Multi-dimensional analytics filters
- [ ] Behavioral pattern detection
- [ ] Strategy performance comparison
- [ ] Excel and PDF export
- [ ] Custom report generation

### Phase 5 (Production) Acceptance Criteria
- [ ] Security audit passed
- [ ] Performance optimized
- [ ] Automated test suite passing (>90% coverage)
- [ ] Docker deployment verified
- [ ] Android and iOS release builds tested
- [ ] CI/CD pipeline operational

## 8. Supported Instruments
- NIFTY (Index)
- BANKNIFTY (Index)
- SENSEX (Index)
- Stock Options (CE/PE)
- Stock Futures
- Equity (Delivery)
- Commodity Futures (if applicable)

## 9. Key Design Principles
1. **Data Ownership**: User owns all data; no external broker connections
2. **Offline-First**: Full functionality without internet; sync when available
3. **Accurate Calculations**: Decimal arithmetic; never fabricate missing data
4. **Security First**: Argon2id hashing, JWT, secure token storage
5. **Privacy First**: Per-user data isolation, no data sharing without explicit export
6. **Minimal UI**: Professional, clean, focused on functionality
7. **Transparency**: Every metric definition inspectable and documented