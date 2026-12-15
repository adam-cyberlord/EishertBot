# EISHERT BOT — Final Documentation

**Intelligent Trading. Disciplined Decisions.**

Complete install, configuration, operation and deployment guide for the integrated
EISHERT BOT application (Prompts 1–4). This document covers every item required by
the final specification, including how to configure your OpenAI and Bybit API keys
from inside the application.

---

## Contents

1. [System Overview](#1-system-overview)
2. [Installation](#2-installation)
3. [Starting the Frontend](#3-starting-the-frontend)
4. [Starting the Backend](#4-starting-the-backend)
5. [Configuring PostgreSQL](#5-configuring-postgresql)
6. [Configuring Redis](#6-configuring-redis)
7. [Obtaining an OpenAI API Key](#7-obtaining-an-openai-api-key)
8. [Obtaining a Bybit API Key](#8-obtaining-a-bybit-api-key)
9. [Bybit API Permissions — Enable / Disable](#9-bybit-api-permissions--enable--disable)
10. [Entering API Credentials in EISHERT BOT](#10-entering-api-credentials-in-eishert-bot)
11. [Testing the Integrations](#11-testing-the-integrations)
11A. [TradingView Integration (Market Analysis Provider)](#11a-tradingview-integration-market-analysis-provider)
12. [Activating Paper Trading](#12-activating-paper-trading)
13. [Authorising Live Trading](#13-authorising-live-trading)
14. [Stopping Autonomous Trading (STOP BOT)](#14-stopping-autonomous-trading-stop-bot)
15. [Managing Eishert Payments](#15-managing-eishert-payments)
16. [Running the Tests](#16-running-the-tests)
17. [Deploying the Complete System](#17-deploying-the-complete-system)
18. [Security Summary](#18-security-summary)
19. [Backup and Recovery](#19-backup-and-recovery)
20. [Feature Status Matrix](#20-feature-status-matrix)

---

## 1. System Overview

EISHERT BOT is an AI-powered cryptocurrency **spot** trading application:

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript (no frameworks) |
| Backend | Python 3.11, FastAPI, Uvicorn |
| Database | PostgreSQL 15+ with pgvector |
| Cache / jobs | Redis 7 |
| AI intelligence | OpenAI API (model configurable per user) |
| Exchange | Bybit V5 REST API (SPOT category only) |
| Scheduler | APScheduler (runs inside the backend process) |

Architecture in one line:

```
AI research → trading decision → independent risk engine → order execution
→ exchange confirmation → position monitoring → accounting & reporting
```

The risk engine always has final authority. The AI can never bypass it.

Directory layout:

```
EISHERT BOT/
├── eishert-bot/            # Frontend (index.html, css/, js/, assets/)
│   ├── Dockerfile          # nginx static hosting
│   └── nginx.conf         # static hosting + /api reverse proxy + HTTPS template
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI entrypoint (version 4.0.0)
│   │   ├── api/routes/     # auth, settings, exchange, bot, trading,
│   │   │                   # manual_trading, risk, payments, notifications, ai
│   │   ├── ai/             # OpenAI engine + prompt templates
│   │   ├── research/       # autonomous research engine
│   │   ├── knowledge/      # PDF ingestion + RAG vector search
│   │   ├── market_analysis/# indicators + candlestick patterns
│   │   ├── exchange/       # bybit client, market data, balance sync
│   │   ├── trading/        # risk engine, auto trader, manual trader,
│   │   │                   # position manager, accounting, bot control
│   │   ├── payments/       # Eishert Payments wallet service
│   │   ├── memory/         # research memory & lessons
│   │   ├── scheduler/      # APScheduler background jobs
│   │   ├── security/       # JWT auth, encryption, credentials, sanitise, rate limit
│   │   └── database/       # SQLAlchemy models, connection, migrations.sql
│   ├── alembic/            # migration environment + baseline revision
│   ├── tests/              # pytest suites (risk engine + Prompt 4)
│   ├── requirements.txt
│   ├── pytest.ini
│   └── .env.example        # placeholder values only — never real secrets
├── documentation/          # this file + PROMPT3_SETUP.md
└── docker-compose.yml      # full production stack
```

**P2P trading is intentionally absent.** All P2P navigation, pages, workflows and
backend code were removed per the specification. Conduct P2P transactions directly
on your exchange. Eishert Payments (wallet transfers, requests, history) remains
fully available inside the app.

---

## 2. Installation

Prerequisites: Python 3.11+, Docker (for containerised deployment), or a local
PostgreSQL 15+ and Redis 7 for bare-metal runs.

```bash
git clone <your-repository> eishert-bot-project
cd eishert-bot-project/backend

python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — at minimum set SECRET_KEY and the DATABASE_URL passwords.
```

> **Local verification note.** This codebase was smoke-tested on a workstation
> whose only interpreter is Python 3.14, where several pinned 2024 wheels
> (pymupdf, tiktoken) could not be fetched. The offline test suite
> (56 tests) passes there using import-stubs for those four libraries, and the
> full application imports cleanly. Run the real stack on Python 3.11 as pinned
> in `requirements.txt` (the backend Docker image does exactly this).

---

## 3. Starting the Frontend

The frontend is pure static files — serve it any way you like:

```bash
cd eishert-bot
python3 -m http.server 8080
# open http://localhost:8080
```

In production the nginx container serves it (see [section 17](#17-deploying-the-complete-system)).

The frontend auto-detects the backend: with the API online every page loads live
data; offline it degrades to clearly-labelled demo data. A mode banner states
which state is active.

---

## 4. Starting the Backend

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- API root: `http://localhost:8000/api`
- Interactive docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`
- Deep per-service health: `GET /api/settings/health` (probes PostgreSQL,
  Redis, OpenAI and Bybit — statuses reflect actual responses only)

The background scheduler starts with the app: daily research (06:00 UTC),
balance sync (every 30 s), position monitor (every 15 s), weekly review
(Monday 07:00 UTC). Jobs log to the `scheduler_jobs` table and keep running
after you close the browser, because they live in the backend process.

---

## 5. Configuring PostgreSQL

```sql
CREATE USER eishert WITH PASSWORD 'your_strong_password';
CREATE DATABASE eishertbot OWNER eishert;
\c eishertbot
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

Set in `backend/.env`:

```
DATABASE_URL=postgresql+asyncpg://eishert:your_strong_password@localhost:5432/eishertbot
DATABASE_URL_SYNC=postgresql://eishert:your_strong_password@localhost:5432/eishertbot
```

Apply the schema — either canonical SQL or Alembic:

```bash
# Option A — canonical SQL (creates every table idempotently)
psql -U eishert -d eishertbot -f backend/app/database/migrations.sql
cd backend && alembic stamp 0001_baseline     # record baseline

# Option B — Alembic from an empty database
cd backend && alembic upgrade head            # baseline applies migrations.sql
```

Later schema changes:

```bash
cd backend
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

---

## 6. Configuring Redis

Redis is used for caching and background-job coordination.

```bash
redis-server --appendonly yes        # local
docker run -d -p 6379:6379 redis:7-alpine
```

`backend/.env` → `REDIS_URL=redis://localhost:6379/0`. Verify with
`redis-cli ping`; the deep health endpoint reports its status.

---

## 7. Obtaining an OpenAI API Key

1. Create an account at <https://platform.openai.com>.
2. Billing → add a payment method (API usage is pay-as-you-go).
3. API keys → **Create new secret key** → copy the `sk-…` value immediately
   (it is shown once).
4. Optionally set a monthly spend limit on the platform.

Where it is used: AI conversations, autonomous research, PDF knowledge
extraction, embeddings, and trading assessments. The key may also be provided
system-wide via `OPENAI_API_KEY` in `.env`; a per-user key saved in the app
always takes precedence.

---

## 8. Obtaining a Bybit API Key

1. Register and complete KYC at <https://www.bybit.com>.
2. Start on the **testnet**: <https://testnet.bybit.com> (separate credentials;
   use it until everything is verified).
3. Account → **API Management** → Create New Key → choose **System-generated
   APIs**.
4. Enable exactly: **Read** (account & market data) and **Spot Trade**.
5. Copy the API Key and Secret. If your account enforces IP restrictions,
   whitelist your server's static IP.

The integration uses Bybit V5 SPOT endpoints: wallet balance, instruments,
tickers, klines, order create/cancel/history, executions. Futures, leverage and
margin are intentionally not implemented.

---

## 9. Bybit API Permissions — Enable / Disable

| Permission | State | Why |
|---|---|---|
| Read (Account / Market data) | **Enable** | Balances, instruments, tickers, order status |
| Spot Trade | **Enable** | Placing and cancelling spot orders |
| Withdrawals | **Disable — always** | The trading key must never move funds |
| Futures / Derivatives | **Disable** | Out of scope; spot only |
| Internal transfer | **Disable** | Payment flows are recorded and completed via your Bybit account with a separate, explicitly confirmed withdrawal action |

Bybit never returns which scopes a key holds in a queryable way, so EISHERT
BOT enforces this by policy and tells you in the UI: the API Keys page repeats
this table wherever credentials are entered. Verify permissions yourself in
Bybit's API Management screen before authorising live trading.

---

## 10. Entering API Credentials in EISHERT BOT

Everything is done inside the app — no source-file edits are ever required.

1. Register an account and sign in (JWT auth, bcrypt password hashing).
2. Open **Settings → 🔑 API Keys**.
3. **OpenAI**: paste the `sk-…` key into the masked field, choose the model,
   click **Save OpenAI Key**. Optionally click **Test Connection**.
4. **Bybit**: paste API Key and Secret into their masked fields, select
   **Testnet** (or Mainnet — a confirmation dialog warns about real money),
   click **Save Bybit Credentials**, then **Test Connection**.
5. The **System Status** cards show Database / Redis / OpenAI / Bybit health;
   press **🔄 Check All** to probe every service.

What the backend does on Save: validates the shape, encrypts the key (and
secret) with AES-256-GCM (PBKDF2-derived key from `SECRET_KEY`, per-record
random IV, authenticated tag), stores only ciphertext plus a last-4-character
hint, and marks the integration `not_tested`. What it does on Test: calls the
real provider (`GET /v1/models` for OpenAI; an authenticated wallet request for
Bybit, which also triggers a balance sync) and records the actual outcome —
`connected`, `invalid_key`, `service_unavailable` or `failed` — with the last
error message. A success indicator is never shown without a verified response.

Replace = save again (old ciphertext is overwritten). Remove/Disconnect =
`DELETE /api/settings/openai|bybit`, which wipes the ciphertext and deactivates
the exchange account.

---

## 11. Testing the Integrations

- **OpenAI**: Settings → API Keys → *Test Connection*. Also ask the AI
  something on any AI-enabled page; research endpoints exercise the full chain
  (CoinGecko data gathering + AI reasoning).
- **Bybit**: *Test Connection* first; then check the Dashboard and Payments
  pages — equity/available/locked balances and the last-sync timestamp come
  from the exchange, and stale data is explicitly labelled. The Market Scanner
  loads live SPOT tickers (public endpoints) with a live-status badge and a
  manual 🔄 Refresh.
- **Everything at once**: `GET /api/settings/health` (or **🔄 Check All**) —
  database, Redis, OpenAI and Bybit probed in one call.

Automated coverage: 56 tests (see [section 16](#16-running-the-tests)) including
credential encryption/tamper detection, credential-summary leak checks, JWT
auth (forged-secret rejection), Bybit request signing and environment
separation, order-field validation, idempotency-key uniqueness, address
validation, stale-data guards, kline conversion, risk maths, P&L maths and the
STOP-BOT no-liquidation contract.

---

## 11A. TradingView Integration (Market Analysis Provider)

Where it lives: **Settings → 🔑 API Keys & Integrations → Market Analysis & Data
Providers → TradingView**. TradingView is listed strictly as a market-analysis
provider and never as a cryptocurrency exchange — Bybit is the only exchange
integration.

### Verified access model (checked against TradingView's own documentation)

| TradingView product | Credential required? | Used by EISHERT BOT |
|---|---|---|
| Embed widgets (Advanced Chart etc.) | **No API key.** Free, officially supported, hosted on TradingView's servers | ✅ Default integration — interactive charts embedded in Candlestick Intelligence |
| Charting / Advanced Charts library | No key, but **TradingView's signed licence agreement**; library must be obtained only from official TradingView repositories and is non-redistributable | ⏸ Optional path — shown as *licence acknowledgement*, stays unconfigured until you hold the licence |
| TradingView REST API | **No public market-data API exists.** The REST API is for brokers integrating with the TradingView platform | ❌ Not integrated — never presented as available |

Because no general-purpose TradingView API key exists, the TradingView
configuration page deliberately contains **no credential fields**. It offers
instead: connection/configuration status with the real availability result, the
embed on/off toggle (Save Configuration), the Test Availability button, a Reset
option, official documentation links, the licensing note, and the last
successful data-update timestamp. Sources for the table above: TradingView's
widget/product comparison and charting-library quick-start documentation, the
Charting Library licence agreement, and TradingView's support article
clarifying that no data/indicator-values API is offered
(<https://www.tradingview.com/support/solutions/43000474413/>).

### What the integration provides

- **Interactive TradingView charts** inside Candlestick Intelligence: the
  official widget script (`s3.tradingview.com/tv.js`) loads only when embeds
  are enabled; the chart mounts for the selected symbol and timeframe (1m→1W
  mapped to TradingView intervals), with RSI / MA / Bollinger studies, and
  remounts on symbol/timeframe changes. A source note under the chart states
  that the embed is TradingView-hosted.
- **Numeric technical analysis stays in-house and honest**: RSI, MACD, moving
  averages, Bollinger Bands, ATR, volume analysis, multi-timeframe trend and
  support/resistance are computed by EISHERT BOT's indicator engine from
  exchange market data (Bybit public endpoints). These values — not the embed —
  feed the AI assessment pipeline, so the AI can never be described as "reading
  TradingView data": every dataset it consumes is labelled with its true
  source (exchange market data, CoinGecko research data, or your uploaded PDFs).
- **Test Availability** is exactly what it says: the backend probes TradingView's
  widget-delivery endpoint and reports reachability (`connected` /
  `service_unavailable`) scoped as `widget_embed_availability`. It is never
  rendered as an account login or data-API connection.

### Security and licensing posture

Only officially supported integration methods are used: the public widget
loader and (optionally, licence-gated) official charting library. No
TradingView pages are scraped, no subscription or authentication is bypassed,
nothing is stored in frontend code, and connection success is never invented.
Chart **embedding** is clearly distinguished from API-based market-data access
throughout the UI and the `/settings/tradingview` payload (which also carries a
`data_provenance` field stating where numeric TA actually comes from).



## 12. Activating Paper Trading

Paper mode is the default (`trading_configs.mode = 'paper'`). It uses **real
market prices** from Bybit public endpoints but records fills internally with
estimated fees — no order is ever sent to the exchange. Simulated results are
labelled Paper everywhere. No manual switch is needed; simply do not perform the
live-trading authorisation below.

---

## 13. Authorising Live Trading

Live trading is a separate, explicit, one-time authorisation:

1. Connect Bybit credentials (section 10) and confirm the balance sync.
2. Review Risk Management settings — risk per trade, daily loss limit, exposure
   caps, stop-loss/take-profit defaults.
3. `POST /api/bot/authorise-live` with `confirm: true`, the exchange account id
   and the trading pairs (frontend exposes this behind a confirmation dialog).
4. `POST /api/bot/start` (or the dashboard **START BOT** button).

After authorisation the bot may execute eligible trades without asking per
trade — the AI decides, the independent risk engine validates (position sizing
from equity, stop-loss distance, fees, balance, exchange minimums, daily loss
limit, max 5 automated entries/day, max open positions, exposure caps, stale-data
refusal), and only then does an order reach Bybit. Revoking switches back to
paper mode instantly.

---

## 14. Stopping Autonomous Trading (STOP BOT)

The dashboard **STOP BOT** button calls `POST /api/bot/stop`, which is enforced
by backend database state — not a UI animation:

- New automated entries are blocked immediately, everywhere.
- Existing open positions are **not** liquidated; they keep their stop-loss /
  take-profit management.
- The event is recorded (`bot_events`) and a notification is sent.
- Manual trading and Eishert Payments continue to work.

Closing positions is a separate, explicitly confirmed action
(`POST /api/trading/positions/{id}/close`). Paper and live trading results are
never mixed, and the active mode (LIVE / Paper / Demo) is displayed prominently.

---

## 15. Managing Eishert Payments

Scope: USDT wallet overview, receive (address + QR data), send to external
wallets, payment requests with unique reference codes, full transaction
history with fees and status, and transaction detail receipts.

- **Receive** shows your configured USDT address (from Bybit deposit settings
  or a custom address set via `POST /api/payments/wallet/address`; validated
  per network — TRC-20 / ERC-20 / BEP-20).
- **Send** enforces min/max amounts, network checks, address-format validation,
  and two explicit confirmations (form confirm + irreversible-transfer confirm)
  before the backend records the transaction.
- **Payment requests** generate shareable reference codes and expiry times.

Provider boundary (documented honestly): the ordinary Bybit trading key cannot
withdraw. On-chain transfers are therefore **recorded** by EISHERT BOT and
completed through your Bybit account withdrawal flow (or a separately
configured, withdrawal-enabled key / licensed wallet provider). Statuses read
`pending` until provider/blockchain confirmation — the app never fabricates a
completed payment. P2P is not part of the app.

---

## 16. Running the Tests

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v
```

Two suites — `tests/test_risk_engine.py` (position sizing, P&L maths,
Bybit signing/idempotency, address validation, staleness, klines) and
`tests/test_prompt4.py` (encryption round-trip and tamper rejection, credential
summary leak-checks, bcrypt hashing, JWT round-trip and forged-secret
rejection, refresh-token hashing, Bybit environment separation and order-field
validation, network-specific address errors, market-data guards, risk bounds,
deposits-never-count-as-P&L, and STOP-BOT's no-liquidation contract). All 56
tests are offline (no network, no database). The whole FastAPI app also imports
cleanly — every router mounts — which the smoke test verifies.

Do not use real money while testing. Use Bybit **testnet** credentials until
every integration is verified, then repeat on mainnet with minimal size.

---

## 17. Deploying the Complete System

Docker Compose ships the full stack (PostgreSQL 15 + pgvector, Redis 7, backend,
nginx frontend) with health checks and dependency ordering:

```bash
cp backend/.env.example backend/.env     # fill real values
docker compose up -d
docker compose ps                        # all services healthy?
docker compose logs -f backend
```

- Frontend: `http://<host>` (port 80) — nginx serves the static app and reverse
  proxies `/api` and `/health` to the backend container.
- Backend container runs uvicorn (single worker, so the in-process APScheduler
  runs exactly once); it starts as a non-root user and persists
  `uploads/pdfs` and `logs/` inside the image filesystem — mount volumes if you
  need them on the host.
- Migrations: run once against the compose database — either exec the SQL file
  in the `db` container or `alembic upgrade head` from the backend container.

HTTPS: `eishert-bot/nginx.conf` contains a ready TLS server block and an
HTTP→HTTPS redirect, commented out. To enable: obtain certificates (e.g.
Let's Encrypt), uncomment the blocks, mount the cert files (compose volume
lines are provided), and expose port 443.

Background services keep running with the browser closed: the scheduler, the
REST endpoints and the health checks live in the backend container. Restart
policy `unless-stopped` recovers containers after host reboots; APScheduler
jobs resume on process restart, and failed jobs are logged with their error in
`scheduler_jobs` for post-mortem.

---

## 18. Security Summary

- **Authentication**: bcrypt password hashing (configurable rounds), JWT
  access tokens, hashed refresh tokens that are revoked on logout.
- **Credential storage**: AES-256-GCM at rest, PBKDF2(200k)-derived key from
  `SECRET_KEY`, per-record random IV, authenticated ciphertext. Tampering
  raises on decrypt. Only last-4-character hints are ever displayed.
- **Secrets hygiene**: no secrets in frontend JavaScript, localStorage or
  sessionStorage; no secrets in logs; `.env.example` carries placeholders only;
  responses never include decrypted values.
- **Transport**: HTTPS template provided; nginx adds `X-Frame-Options`,
  `nosniff`, `Referrer-Policy` and HSTS (TLS block).
- **Input handling**: pydantic request schemas, filename sanitisation, PDF
  magic-byte + size + extension validation, prompt-injection detection and
  untrusted-content wrapping for document/AI pipelines, SQL access via
  SQLAlchemy parameterisation only.
- **Abuse controls**: slowapi rate limiting (default + tighter AI-chat and
  upload limits), per-user data isolation on every query, audit log table,
  generic 500 handler that never leaks internals.
- **Trading safety**: risk engine cannot be bypassed by the AI; withdrawal
  permission forbidden on the trading key; testnet/live derived from stored
  account flags so environments can never be confused; idempotency keys on
  every order; stale market data refuses trade decisions; deposits/transfers
  never counted as trading P&L.
- **Third-party integrations**: only officially supported access methods are
  used. TradingView is embedded via its public widget service with no
  credentials, its licence-gated library path stays unconfigured until
  acknowledged, and no TradingView scraping, subscription bypass or unofficial
  data API is integrated anywhere.

---

## 19. Backup and Recovery

- **Database**: `docker compose exec db pg_dump -U eishert eishertbot > backup-$(date +%F).sql`
  (nightly cron recommended); restore with
  `psql -U eishert -d eishertbot < backup.sql`. Both compose volumes
  (`db_data`, `redis_data`) survive container recreation.
- **Uploads**: back up `backend/uploads/pdfs` (original PDFs are retained by
  design — never delete them after knowledge extraction).
- **Secrets**: back up `backend/.env` to your secrets manager — losing
  `SECRET_KEY` makes stored credential ciphertext undecryptable (by design).
  Rotating `SECRET_KEY` requires re-entering API keys in the UI.
- **Recovery order**: restore DB → restore `.env`/uploads → `docker compose up
  -d` → verify `/api/settings/health` shows all services connected → re-test
  Bybit connection → confirm balances and open positions reconcile before
  restarting the bot.

---

## 20. Feature Status Matrix

Honest classification — nothing below is claimed working without basis.

### Fully implemented (verified by tests or working code paths)
- JWT registration/login/logout, bcrypt hashing, token revocation
- Credential encryption at rest + save/test/replace/remove flows for OpenAI
  and Bybit; deep multi-service health probe
- Bybit V5 SPOT client: HMAC signing, testnet/mainnet separation, instrument
  rules, market/limit order submission, cancellation, idempotency keys
- Market data: live tickers/klines, stale-data guards, indicator suite
  (RSI/MACD/EMA/SMA/Bollinger/ATR/support-resistance/trend) and 13 candlestick
  detectors feeding AI assessments
- Autonomous trading cycle: research → knowledge RAG → assessment → risk engine
  → execution → position record → daily counters → notifications
- Independent risk engine: risk-per-trade sizing, SL/TP derivation, balance,
  exchange minimums, daily loss limit + breach flag, trade cap, open-position
  and exposure caps, rejection reasons surfaced to the user
- Paper trading (real prices, simulated fills); live trading behind explicit
  authorisation; backend-enforced STOP BOT that preserves open positions
- Position management: open/close, local SL/TP monitoring, unrealised P&L
  refresh, realised P&L with separate fee records
- Accounting: realised/unrealised separation, deposits/withdrawals/transfers
  quarantined from trading P&L, daily/weekly/monthly/all-time summaries
- Balance synchronisation with last-sync timestamp and explicit stale marking
- Eishert Payments: wallet overview, receive address/QR data, validated sends
  with double confirmation, payment requests, full history/receipts
- Notifications: DB-backed, mark-as-read, unread badge, 60 s refresh
- Frontend wiring: every page loads live data with clearly-labelled demo
  fallback when the backend is offline; API Keys & Integrations settings panel
- Scheduler (daily research, 30 s balance sync, 15 s position monitor, weekly
  review) with job logging
- Alembic baseline + canonical SQL schema; Docker Compose stack with nginx,
  security headers and HTTPS template
- Integrations registry: providers grouped into AI Providers / Cryptocurrency
  Exchanges / Market Analysis & Data Providers / Payment Providers, each with
  its authentication model, credential-field list and documentation link
- TradingView integration (keyless): official embed widgets rendered inside
  Candlestick Intelligence with symbol/timeframe remounting, Settings toggles
  (save / availability test / reset), widget-delivery health probe in the deep
  health endpoint, and explicit chart-embed vs data-API distinction
- 68 automated tests, all passing (risk engine, accounting, encryption,
  auth, Bybit client, registry/TradingView truthfulness contracts)

### Requires external credentials/services to activate
- OpenAI key → AI chat, research, PDF knowledge extraction, embeddings,
  trading assessments (until then the UI shows not-configured states)
- Bybit key → authenticated balance sync and live/paper order submission
  (public market data works without a key)
- CoinGecko / NewsAPI keys (environment) → richer research sourcing; the free
  CoinGecko tier works without a key
- TradingView Charting/Advanced Charts library (optional self-hosted path) →
  requires TradingView's signed licence and official-repo download before it
  can replace/augment the keyless embeds

### Explicitly out of scope / unavailable (by specification)
- TradingView market-data / indicator-values API access — does not exist
  publicly (TradingView's REST API is broker-integration only); unofficial
  third-party "TradingView data APIs" and any scraping are prohibited and not
  integrated. Official embeds are the supported TradingView surface.
- P2P trading — removed everywhere; use your exchange directly
- Futures, leverage or margin trading — never implemented
- Automatic on-chain withdrawals from the trading key — prohibited; payment
  sends are recorded and completed via your Bybit account or a separately
  configured, licensed withdrawal provider
- Email/push notification channels — designed for later addition; in-app
  notifications are live
- WebSocket real-time streams — REST polling with staleness guards is
  implemented; upgrade path documented in `balance_sync.py`

---

*EISHERT BOT — Intelligent Trading. Disciplined Decisions.*
