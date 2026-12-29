# Barman Trading Journal - System Architecture

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          USER DEVICE                              │
│                                                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  Flutter App   │  │  Local SQLite   │  │  Shared Prefs  │ │
│  │  (Mobile)      │  │  Database       │  │  (Token Cache)  │ │
│  └───────┬─────────┘  └───────┬─────────┘  └───────┬─────────┘ │
│          │                  │                  │            │
│          │  HTTPS (TLS 1.3) │                  │            │
│          │                  │                  │            │
│  ┌───────▼─────────┐  ┌───────▼─────────┐  ┌───────▼─────────┐ │
│  │  API Layer      │  │  Sync Engine    │  │  Offline Cache  │ │
│  │  Riverpod       │  │  (Conflict      │  │  (Trade Data)   │ │
│  │  State Mgmt)    │  │   Detection)    │  │                │ │
│  └───────┬─────────┘  └───────┬─────────┘  └───────┬─────────┘ │
│          │                  │                  │            │
│  GET/POST  │                  │              HTTPS │
│  to        │                  │  to            │
│  Backend   │                  │  API           │
│            │                  │                │
└────────────┴──────────────────┴────────────────┘
                    ▲
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CLOUD / BACKEND INFRASTRUCTURE                │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                        FastAPI App                           │ │
│  │  ┌─────────────┐  ┌─────────────────┐  ┌───────────────┐ │ │
│  │  │  API Routes │  │  Auth Middleware│  │  Rate Limiting│ │ │
│  │  └──────┬──────┘  └───────┬─────────┘  └───────┬───────┘ │ │
│  │         │                │                     │            │ │
│  │         ▼                ▼                     ▼            │ │
│  │  ┌─────────────┐  ┌─────────────────┐  ┌─────────────┐ │ │
│  │  │  DB Layer   │  │  Auth Service   │  │  Validation │ │ │
│  │  │(SQLAlchemy) │  │(Argon2id/JWT)   │  │(Pydantic)   │ │ │
│  │  └──────┬──────┘  └───────┬─────────┘  └───────┬───────┘ │ │
│  │         │                │                     │            │ │
│  │         ▼                ▼                     ▼            │ │
│  │  ┌─────────────────────────────────────────────────────┐ │ │
│  │  │                      PostgreSQL                     │ │ │
│  │  │  Tables: Users, Trades, Strategies, SynMetadata   │ │ │
│  │  └─────────────────────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │ │
│                                                                   │
│  ┌───────────────────────┐  ┌───────────────────────┐ │ │
│  │          Redis         │  │         Nginx          │ │ │
│  │   (Optional, cache)    │  │   (Reverse Proxy, TLS) │ │ │
│  └───────────────────────┘  └───────────────────────┘ │ │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Component Details

### 2.1 Flutter Frontend (Mobile)
- **Framework**: Flutter 3.22+ with Dart
- **UI**: Material Design 3, responsive for Android and iOS
- **State Management**: Riverpod (provider-based, not singleton)
- **Navigation**: GoRouter (declarative routing)
- **Local Storage**: SQLite via `drift` package or `sqlite3` plugin
- **Preferences**: `shared_preferences` with encrypted storage
- **Charting**: `fl_chart` for P&L charts
- **HTTP**: `dio` or `http` client with interceptors
- **Image Picking**: `image_picker` for screenshot attachments
- **Share**: `share_plus` for report export

### 2.2 Backend (FastAPI)
- **Framework**: FastAPI with Python 3.12+
- **ORM**: SQLAlchemy 2.0+
- **Validation**: Pydantic v2 for request/response modeling
- **Authentication**: JWT access tokens (short-lived) + refresh tokens
- **Password Hashing**: Argon2id via `passlib[argon2]`
- **Migrations**: Alembic for schema versioning
- **API Documentation**: OpenAPI (auto-generated Swagger)
- **Testing**: `pytest` with `httpx` test client

### 2.3 Database (PostgreSQL)
- **Primary DB**: PostgreSQL 15+ for production
- **Offline DB**: SQLite on mobile device
- **Schema**: Normalized with UUID primary keys
- **Indexes**: Appropriate indexes on frequently queried columns
- **Timestamps**: Created_at, updated_at on all tables

### 2.4 Infrastructure
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Nginx with TLS/SSL
- **CI/CD**: GitHub Actions
- **Backup**: Automated PostgreSQL backups
- **Environment**: .env-based configuration

## 3. Data Flow Diagrams

### 3.1 Trade Entry Flow
```
User fills trade form
    │
    ▼
Validate input locally
    │
    ▼
Save to SQLite (offline first)
    │
    ▼
Show success feedback
    │
    ▼
Trigger sync check
    │
    ├─ If online: HTTPS POST to /api/v1/trades
    │   │
    │   ├─ Server validates & saves
    │   ├─ Returns trade ID
    │   └─ Client updates local record
    │
    └─ If offline: Mark as "pending sync"
            │
            ▼
        When connectivity restored:
            □ Send pending trades to backend
            □ Receive sync status
            □ Handle conflicts if any
```

### 3.2 Sync Flow
```
Local change detected
    │
    ▼
Check connectivity
    │
    ├─ Online: Immediately sync
    │   │
    │   ├─ POST/PUT to appropriate endpoint
    │   ├─ Server applies changes
    │   ├─ Returns new version/timestamp
    │   └─ Client updates UI, marks synced
    │
    └─ Offline: Queue change
            │
            ▼
        Periodic check or on-app-foreground
            □ Send queued changes
            □ Detect conflicts
            □ Notify user of resolution needed
```

### 3.3 P&L Calculation Flow
```
Trade data from SQLite/local
    │
    ▼
P&L engine (Dart/Flatten)
    │
    ├─ long: (exit - entry) * qty
    │   └─ short: (entry - exit) * qty
    │
    └─ Subtract charges
        │
        ▼
Net P&L calculation
    │
    ▼
Store net_p&l, gross_p&l, r_multiple, etc.
    │
    ▼
Update dashboard metrics
```

## 4. Sync Conflict Resolution Policy

**Policy: "Server Authority with User Notification"**

1. When a sync occurs, the server sends its timestamp/version for each record.
2. If local timestamp > server timestamp: Client data is newer → Server overwrites with client data (client wins).
3. If server timestamp > local timestamp: Server data is newer → Client data is replaced with server data (server wins).
4. If timestamps are equal: No change needed.
5. **Critical fields** (P&L, charges, strategy) always trigger a user notification if server and client data differ.
6. **Never silently overwrite** user data without explicit confirmation for critical financial fields.

## 5. Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERED DEFENSES                     │
┌─────────────────────────────────────────────────────────────────┐
│  Application Layer                                              │
│  • Argon2id password hashing (no bcrypt fallback)               │
│  • JWT access tokens (15-min expiry)                            │
│  • Refresh token rotation (single-use)                          │
│  • Input validation (Pydantic) on every endpoint                │
│  • API rate limiting (per-user, per-IP)                         │
│  • Per-user data isolation (WHERE user_id = ...)                │
│  • HTTPS-only enforcement                                       │
│  • Rate limiting: 100 requests/min per user                     │
│                                                                 │
│  Transport Layer                                                │
│  • TLS 1.3+ for all connections                                 │
│  • HSTS header: max-age=31536000                                 │
│  • Certificate pinning (optional, future)                       │
│                                                                 │
│  Data Layer                                                     │
│  • PostgreSQL row-level security                                │
│  • Encrypted sensitive fields (emotions, notes)                 │
│  • Database backups with encryption at rest                     │
│  • Audit log for all CRUD operations                            │
│                                                                 │
│  Mobile Layer                                                   │
│  • Secure token storage (encrypted shared preferences)          │
│  • No credentials stored in plain text                          │
│  • Clear cache on logout                                        │
│  • Session invalidation on password change                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## 6. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCTION DEPLOYMENT                         │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Domain: trading.journal.example.com                      │  │
│  │                                                             │  │
│  │  ┌─────────────┐  ┌───────────────────────┐             │  │
│  │  │  Nginx      │→ │  FastAPI (uvicorn)     │             │  │
│  │  │  Reverse    │  │  Container (Docker)     │             │  │
│  │  │  Proxy      │  │  Port: 8000           │             │  │
│  │  └──────┬──────┘  └───────────────────────┘             │  │
│  │         │                                              │  │
│  │  ┌──────▼──────┐  ┌────────────────────────────┐   │  │
│  │  │  PostgreSQL │  │  Docker Volume (data)      │   │  │
│  │  │  Database   │  │  Persistent Storage        │   │  │
│  │  └──────┬──────┘  └────────────────────────────┘   │  │
│  │         │                                              │  │
│  │  ┌──────▼──────┐  ┌────────────────────────────┐   │  │
│  │  │   Redis     │  │  Docker Volume (cache)     │   │  │
│  │  │   Cache     │  │  (Optional, future)        │   │  │
│  │  └──────┬──────┘  └────────────────────────────┘   │  │
│  │         │                                              │  │
│  │  ┌──────▼──────┐                                       │  │
│  │  │   Backup    │  ──────────────────────────────   │  │
│  │  │   Script    │                                       │  │
│  │  └─────────────┘                                       │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  GitHub Actions CI/CD:                                      │  │
│  │  • Lint & type check                                        │  │
│  │  • Unit & integration tests                                 │  │
│  │  • Docker build & push                                      │  │
│  │  • Deploy to production (if branch = main)                  │  │
│  │  • Database migration (alembic upgrade head)               │  │
│  │  └───────────────────────────────────────────────────────┘  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 7. Technology Stack Summary

| Layer | Technology | Notes |
|-------|-----------|-------|
| **Mobile** | Flutter 3.22+, Dart | Material Design 3, Riverpod, GoRouter |
| **Local DB** | SQLite (via drift/sqlite3) | Offline-first, auto-sync |
| **Backend** | FastAPI, Python 3.12+ | ASGI, automatic OpenAPI |
| **ORM** | SQLAlchemy 2.0+ | UUID primary keys, relationships |
| **Validation** | Pydantic v2 | Request/response modeling |
| **Auth** | JWT + Argon2id | Short access, refreshed via token |
| **Database** | PostgreSQL 15+ | Production; SQLite offline |
| **Charts** | fl_chart | Interactive P&L charts |
| **Container** | Docker + Docker Compose | Local dev & production |
| **CI/CD** | GitHub Actions | Lint, test, build, deploy |
| **Reverse Proxy** | Nginx | TLS termination, HSTS |
| **Backup** | pg_dump + compression | Automated, encrypted |