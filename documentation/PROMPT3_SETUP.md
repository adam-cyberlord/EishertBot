# EISHERT BOT — Prompt 3 Setup Guide

**Autonomous Trading, Risk Management, Exchange Integration, Manual Trading & Eishert Payments**

---

## What was built in Prompt 3

| Component | Location | Status |
|---|---|---|
| Bybit V5 REST client (SPOT only) | `backend/app/exchange/bybit.py` | ✅ Fully implemented |
| Market data service | `backend/app/exchange/market_data.py` | ✅ Fully implemented |
| Balance synchronisation | `backend/app/exchange/balance_sync.py` | ✅ Fully implemented |
| Independent risk engine | `backend/app/trading/risk_engine.py` | ✅ Fully implemented |
| Autonomous trading engine | `backend/app/trading/auto_trader.py` | ✅ Fully implemented |
| Manual trading service | `backend/app/trading/manual_trader.py` | ✅ Fully implemented |
| Position management | `backend/app/trading/position_manager.py` | ✅ Fully implemented |
| P&L accounting | `backend/app/trading/accounting.py` | ✅ Fully implemented |
| Bot control (START/STOP) | `backend/app/trading/bot_control.py` | ✅ Backend-enforced |
| Eishert Payments | `backend/app/payments/wallet.py` | ✅ Fully implemented |
| Memory service | `backend/app/memory/__init__.py` | ✅ Fully implemented |
| Background scheduler | `backend/app/scheduler/__init__.py` | ✅ Fully implemented |
| FastAPI main.py | `backend/app/main.py` | ✅ Fully implemented |
| All API routes | `backend/app/api/routes/` | ✅ 7 route modules |
| Frontend API client | `eishert-bot/js/api.js` | ✅ With demo fallback |
| Dashboard live data | `eishert-bot/js/dashboard.js` | ✅ Wired to backend |
| Database migrations | `backend/app/database/migrations.sql` | ✅ 14 new tables |
| Automated tests | `backend/tests/test_risk_engine.py` | ✅ 20+ test cases |

### Removed in Prompt 3
- **P2P Trading** — removed from the application per specification. Users handle P2P directly on their exchange outside EISHERT BOT.

---

## Prerequisites

- Python 3.11+
- PostgreSQL 15+ with `pgvector` extension
- Redis 7+
- A Bybit account (testnet strongly recommended for initial setup)

---

## 1. Environment Setup

```bash
cd backend
cp .env.example .env
# Edit .env — fill in every REQUIRED value below
```

### Required .env values

```
SECRET_KEY=<64+ char random string>
DATABASE_URL=postgresql+asyncpg://eishert:YOUR_PASSWORD@localhost:5432/eishertbot
DATABASE_URL_SYNC=postgresql://eishert:YOUR_PASSWORD@localhost:5432/eishertbot
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-...

# Bybit — START ON TESTNET
BYBIT_API_KEY=<your testnet key>
BYBIT_API_SECRET=<your testnet secret>
BYBIT_TESTNET=true
```

### Bybit API key setup (critical security steps)

1. Log in to [Bybit Testnet](https://testnet.bybit.com) (or live Bybit for production).
2. Go to **Account → API Management → Create New Key**.
3. Enable permissions: **Read** and **Spot Trading** only.
4. **Do NOT enable Withdrawals** on this key.
5. Copy the API Key and Secret to your `.env` file.
6. Set `BYBIT_TESTNET=true` until your testing is complete.

---

## 2. Database Setup

```bash
# Create database and user
psql -U postgres -c "CREATE USER eishert WITH PASSWORD 'your_password';"
psql -U postgres -c "CREATE DATABASE eishertbot OWNER eishert;"

# Enable extensions
psql -U eishert -d eishertbot -c "CREATE EXTENSION IF NOT EXISTS vector;"
psql -U eishert -d eishertbot -c "CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";"

# Run the full migration (Prompt 2 + Prompt 3 tables)
psql -U eishert -d eishertbot -f backend/app/database/migrations.sql
```

---

## 3. Install Dependencies

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## 4. Run the Backend

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API is now available at `http://localhost:8000`.

- Interactive docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

---

## 5. Run the Frontend

Open `eishert-bot/index.html` directly in a browser, or serve it:

```bash
cd eishert-bot
python -m http.server 8080
# Then open http://localhost:8080
```

The frontend will automatically detect whether the backend is running.  
If the backend is offline it falls back to demo data seamlessly.

---

## 6. Run Tests

```bash
cd backend
pytest tests/test_risk_engine.py -v
```

---

## 7. Connecting Your Exchange Account (via API)

After registering and logging in:

```bash
# 1. Register
POST /api/auth/register
{ "email": "you@example.com", "name": "Your Name", "password": "yourpassword" }

# 2. Login
POST /api/auth/login
{ "email": "you@example.com", "password": "yourpassword" }
# Returns: access_token

# 3. Connect Bybit (testnet)
POST /api/exchange/connect
Authorization: Bearer <access_token>
{
  "api_key": "your_bybit_api_key",
  "api_secret": "your_bybit_api_secret",
  "is_testnet": true,
  "label": "Bybit Testnet"
}
```

---

## 8. Trading Workflow

### Paper Trading (default — safe)
No configuration needed beyond connecting an exchange account.  
The bot uses real market prices but does not submit real orders.

### Live Trading (requires explicit authorisation)

```bash
# 1. Authorise live trading (one-time)
POST /api/bot/authorise-live
{
  "exchange_account_id": "<from connect response>",
  "trading_pairs": ["BTCUSDT", "ETHUSDT"],
  "confirm": true
}

# 2. Start the bot
POST /api/bot/start

# 3. Stop the bot at any time (backend-enforced)
POST /api/bot/stop
```

**STOP BOT is enforced by the backend** — it sets `bot_status = stopped` in the database and immediately blocks all new automated entries. Existing positions continue under their configured stop-loss and take-profit rules.

---

## 9. API Reference Summary

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Register account |
| POST | `/api/auth/login` | Login, get token |
| GET | `/api/exchange/status` | Exchange connection status |
| POST | `/api/exchange/connect` | Connect Bybit account |
| GET | `/api/exchange/balance` | Current balance |
| GET | `/api/exchange/market/tickers` | All SPOT tickers |
| GET | `/api/exchange/market/analysis/{symbol}` | Full TA + patterns |
| GET | `/api/bot/status` | Bot status |
| POST | `/api/bot/start` | Start bot |
| POST | `/api/bot/stop` | **Stop bot (backend-enforced)** |
| POST | `/api/bot/authorise-live` | Authorise live trading |
| POST | `/api/trading/cycle` | Trigger a trading cycle |
| GET | `/api/trading/positions` | Open positions |
| GET | `/api/trading/history` | Trade history |
| GET | `/api/trading/performance` | P&L summary |
| POST | `/api/manual-trading/validate` | Validate manual order |
| POST | `/api/manual-trading/submit` | Submit manual order |
| GET | `/api/risk/config` | Risk configuration |
| PATCH | `/api/risk/config` | Update risk limits |
| GET | `/api/payments/wallet` | Wallet info |
| POST | `/api/payments/send` | Initiate USDT send |
| GET | `/api/payments/transactions` | Payment history |
| POST | `/api/payments/requests` | Create payment request |
| GET | `/api/notifications` | All notifications |
| POST | `/api/ai/chat` | Chat with AI |
| POST | `/api/ai/research/{symbol}` | Trigger research |

---

## 10. Security Notes

- **Never enable Withdrawals** on your Bybit trading API key.
- API secrets are stored in the backend only — never exposed to frontend JavaScript.
- The STOP BOT command is enforced by backend database state, not just the UI.
- All trades pass through the independent risk engine — the AI cannot bypass it.
- Deposits, withdrawals and transfers are never counted as trading profits.
- Always test on Bybit testnet before enabling live trading.
- In production, encrypt API credentials at rest using a KMS or secrets manager.

---

## 11. What Requires External Services / Licensing

| Feature | Requirement |
|---|---|
| Live Bybit trading | Bybit account, KYC verified |
| Real on-chain USDT withdrawals | Withdrawal-enabled API key (separate from trading key) or Bybit web UI |
| Real-time WebSocket prices | Extend `balance_sync.py` with Bybit WebSocket |
| Payment provider integration | Licensed payment service (jurisdiction-dependent) |
| Nigeria-specific compliance | Review CBN, SEC Nigeria and VASP regulations before enabling payment features |
| Email/push notifications | SMTP or push provider (Prompt 4) |

---

## 12. Architecture Diagram

```
Frontend (HTML/CSS/JS)
        │
        │ REST API (JWT auth)
        ▼
FastAPI (main.py)
├── /api/auth         → auth.py (JWT, bcrypt)
├── /api/exchange     → exchange.py + bybit.py
├── /api/bot          → bot.py + bot_control.py
├── /api/trading      → trading.py + auto_trader.py
│                       position_manager.py
│                       accounting.py
├── /api/manual-trading → manual_trader.py
├── /api/risk         → risk.py + risk_engine.py
├── /api/payments     → payments.py + wallet.py
├── /api/notifications→ notifications.py
└── /api/ai           → ai.py + engine.py + research + knowledge

Background Scheduler (APScheduler)
├── daily_research      (06:00 UTC)
├── balance_sync        (every 30s)
├── position_monitor    (every 15s)
└── weekly_review       (Monday 07:00 UTC)

PostgreSQL + pgvector
Redis (caching, job queuing)
```

---

*EISHERT BOT — Intelligent Trading. Disciplined Decisions.*  
*Prompt 3 of 4 — Build completed.*
