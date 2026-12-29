# Barman Trading Journal - Development Roadmap with Acceptance Criteria

## Phase 1 — MVP (Minimum Viable Product)

### Objective
Build a functional trading journal with core trade entry, P&L calculation, and dashboard viewing capabilities.

### Features
- [ ] Project setup with Flutter and FastAPI
- [ ] User authentication (register, login, refresh, logout)
- [ ] Manual trade entry form
- [ ] P&L calculation engine (long/short, charges)
- [ ] SQLite local database for offline storage
- [ ] Basic dashboard with key metrics
- [ ] Trade history list with search
- [ ] Basic analytics (win rate, total trades)
- [ ] Dark mode support
- [ ] JWT token management

### Acceptance Criteria - Phase 1
- [ ] Users can register and login with JWT tokens
- [ ] Trade entry form validates all fields
- [ ] P&L calculations match specification (verified with unit tests)
- [ ] Trades stored locally in SQLite, viewable offline
- [ ] Dashboard displays correct metrics for sample data
- [ ] Dark mode toggles between light and dark themes
- [ ] Navigation bottom bar works across all screens
- [ ] All Flutter widget tests pass
- [ ] All backend API tests pass (auth, trades CRUD)
- [ ] No floating-point arithmetic used in calculations

### Phase 1 Deliverables
- Flutter project structure with pubspec.yaml
- FastAPI backend with SQLAlchemy and Alembic
- PostgreSQL database schema and migrations
- Docker Compose for local development
- OpenAPI documentation at /api/v1/docs
- Unit tests for P&L calculations
- Integration tests for auth flow
- Sample CSV template for future imports
- Local setup instructions
- Android build instructions (debug build)
- Security checklist for Phase 1

### Phase 1 Timeline
- Week 1: Project setup, auth, database schema
- Week 2: Trade entry form and local storage
- Week 3: P&L calculation engine and dashboard
- Week 4: Testing, bug fixes, documentation
- Week 5: Review and Phase 2 planning

### Phase 1 Success Metrics
- 100% of critical path features functional
- All financial calculations verified with test cases
- Offline trade entry works without internet
- No crashes on valid/invalid input
- Documentation complete for onboarding