-- ============================================================
-- EISHERT BOT — Database Schema
-- PostgreSQL 15+ with pgvector extension
-- Run: psql -U eishert -d eishertbot -f migrations.sql
-- ============================================================

-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Users ────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    name            VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE,
    is_verified     BOOLEAN DEFAULT FALSE,
    tier            VARCHAR(50) DEFAULT 'standard',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- ── Refresh Tokens ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash  VARCHAR(255) NOT NULL,
    expires_at  TIMESTAMPTZ NOT NULL,
    revoked     BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user ON refresh_tokens(user_id);

-- ── PDF Documents ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS documents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    filename        VARCHAR(500) NOT NULL,
    original_name   VARCHAR(500) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    page_count      INTEGER,
    status          VARCHAR(50) DEFAULT 'uploaded',
    -- status: uploaded | extracting | analysing | extracting_knowledge
    --         creating_embeddings | indexing | completed | failed
    error_message   TEXT,
    file_path       VARCHAR(1000) NOT NULL,
    sha256_hash     VARCHAR(64),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_documents_user   ON documents(user_id);
CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status);

-- ── Document Chunks (for RAG) ─────────────────────────────────
CREATE TABLE IF NOT EXISTS document_chunks (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id   UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index   INTEGER NOT NULL,
    page_number   INTEGER,
    section       VARCHAR(500),
    content       TEXT NOT NULL,
    token_count   INTEGER,
    embedding     vector(1536),          -- text-embedding-3-small dimension
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chunks_document ON document_chunks(document_id);
CREATE INDEX IF NOT EXISTS idx_chunks_embedding
    ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- ── Knowledge Items ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS knowledge_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id     UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    category        VARCHAR(100) NOT NULL,
    -- categories: technical_analysis | candlestick_patterns | chart_patterns
    --             trading_strategies | risk_management | market_psychology
    --             cryptocurrency_fundamentals | blockchain | tokenomics
    --             trading_mistakes | financial_management
    title           VARCHAR(500) NOT NULL,
    content         TEXT NOT NULL,
    explanation     TEXT,
    page_number     INTEGER,
    section         VARCHAR(500),
    importance      INTEGER DEFAULT 5 CHECK (importance BETWEEN 1 AND 10),
    embedding       vector(1536),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_knowledge_category   ON knowledge_items(category);
CREATE INDEX IF NOT EXISTS idx_knowledge_document   ON knowledge_items(document_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_embedding
    ON knowledge_items USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- ── Research Reports ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS research_reports (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol                  VARCHAR(20) NOT NULL,
    report_type             VARCHAR(50) DEFAULT 'full',
    -- report_type: full | fundamental | technical | sentiment | security | quick
    status                  VARCHAR(30) DEFAULT 'pending',
    -- status: pending | running | completed | failed
    triggered_by            VARCHAR(50) DEFAULT 'scheduler',
    -- triggered_by: scheduler | user | pre_trade | post_trade
    project_overview        TEXT,
    fundamental_assessment  TEXT,
    tokenomics_assessment   TEXT,
    technical_assessment    TEXT,
    liquidity_assessment    TEXT,
    dev_activity_assessment TEXT,
    security_assessment     TEXT,
    sentiment_assessment    TEXT,
    regulatory_assessment   TEXT,
    positive_findings       JSONB DEFAULT '[]',
    negative_findings       JSONB DEFAULT '[]',
    unverified_claims       JSONB DEFAULT '[]',
    source_references       JSONB DEFAULT '[]',
    final_assessment        VARCHAR(30),
    -- final_assessment: BUY_CANDIDATE | SELL_CANDIDATE | HOLD | WAIT | REJECT
    confidence_score        NUMERIC(4,2),   -- 0.00 – 10.00
    ai_explanation          TEXT,
    missing_information     JSONB DEFAULT '[]',
    conflicting_evidence    JSONB DEFAULT '[]',
    error_message           TEXT,
    research_date           TIMESTAMPTZ DEFAULT NOW(),
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reports_symbol ON research_reports(symbol);
CREATE INDEX IF NOT EXISTS idx_reports_date   ON research_reports(research_date DESC);
CREATE INDEX IF NOT EXISTS idx_reports_assessment ON research_reports(final_assessment);

-- ── Research Sources ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS research_sources (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id       UUID NOT NULL REFERENCES research_reports(id) ON DELETE CASCADE,
    url             TEXT,
    title           VARCHAR(500),
    source_type     VARCHAR(50),
    -- source_type: primary_official | reputable_independent | secondary
    --              community_discussion | unverified
    quality_score   INTEGER DEFAULT 5 CHECK (quality_score BETWEEN 1 AND 10),
    publication_date TIMESTAMPTZ,
    retrieved_at    TIMESTAMPTZ DEFAULT NOW(),
    summary         TEXT,
    contradicts     UUID REFERENCES research_sources(id)  -- if conflicts with another
);

CREATE INDEX IF NOT EXISTS idx_sources_report ON research_sources(report_id);

-- ── Market Data (OHLCV snapshots) ─────────────────────────────
CREATE TABLE IF NOT EXISTS market_data (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol      VARCHAR(20) NOT NULL,
    timeframe   VARCHAR(10) NOT NULL,
    open_time   TIMESTAMPTZ NOT NULL,
    open        NUMERIC(28,8) NOT NULL,
    high        NUMERIC(28,8) NOT NULL,
    low         NUMERIC(28,8) NOT NULL,
    close       NUMERIC(28,8) NOT NULL,
    volume      NUMERIC(28,4) NOT NULL,
    source      VARCHAR(50) DEFAULT 'coingecko',
    fetched_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(symbol, timeframe, open_time)
);

CREATE INDEX IF NOT EXISTS idx_market_symbol_tf_time
    ON market_data(symbol, timeframe, open_time DESC);

-- ── Technical Analysis Results ────────────────────────────────
CREATE TABLE IF NOT EXISTS technical_analyses (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol          VARCHAR(20) NOT NULL,
    timeframe       VARCHAR(10) NOT NULL,
    analysed_at     TIMESTAMPTZ DEFAULT NOW(),
    close_price     NUMERIC(28,8),
    rsi_14          NUMERIC(8,4),
    macd_line       NUMERIC(16,8),
    macd_signal     NUMERIC(16,8),
    macd_histogram  NUMERIC(16,8),
    ema_20          NUMERIC(28,8),
    ema_50          NUMERIC(28,8),
    sma_20          NUMERIC(28,8),
    sma_50          NUMERIC(28,8),
    bb_upper        NUMERIC(28,8),
    bb_middle       NUMERIC(28,8),
    bb_lower        NUMERIC(28,8),
    atr_14          NUMERIC(16,8),
    volume_avg_20   NUMERIC(28,4),
    support_level   NUMERIC(28,8),
    resistance_level NUMERIC(28,8),
    trend           VARCHAR(20),     -- uptrend | downtrend | sideways
    trend_strength  VARCHAR(20),     -- strong | moderate | weak
    ai_summary      TEXT
);

CREATE INDEX IF NOT EXISTS idx_ta_symbol_tf ON technical_analyses(symbol, timeframe, analysed_at DESC);

-- ── Candlestick Pattern Detections ────────────────────────────
CREATE TABLE IF NOT EXISTS candlestick_patterns (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol          VARCHAR(20) NOT NULL,
    timeframe       VARCHAR(10) NOT NULL,
    detected_at     TIMESTAMPTZ DEFAULT NOW(),
    pattern_name    VARCHAR(100) NOT NULL,
    pattern_type    VARCHAR(20) NOT NULL,  -- bullish | bearish | neutral
    candle_data     JSONB,
    reliability_pct INTEGER,
    confirmation    VARCHAR(50),  -- confirmed | unconfirmed | pending
    market_context  TEXT,
    ai_explanation  TEXT,
    false_signal_risk TEXT
);

CREATE INDEX IF NOT EXISTS idx_patterns_symbol ON candlestick_patterns(symbol, detected_at DESC);

-- ── AI Assessments ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ai_assessments (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol              VARCHAR(20) NOT NULL,
    assessment          VARCHAR(30) NOT NULL,
    -- assessment: BUY_CANDIDATE | SELL_CANDIDATE | HOLD | WAIT | REJECT
    confidence_score    NUMERIC(4,2),
    market_conditions   TEXT,
    fundamental_summary TEXT,
    technical_summary   TEXT,
    candlestick_summary TEXT,
    liquidity_summary   TEXT,
    risk_factors        JSONB DEFAULT '[]',
    supporting_evidence JSONB DEFAULT '[]',
    conflicting_evidence JSONB DEFAULT '[]',
    missing_information JSONB DEFAULT '[]',
    final_reasoning     TEXT,
    report_id           UUID REFERENCES research_reports(id),
    assessed_at         TIMESTAMPTZ DEFAULT NOW(),
    -- outcome tracking
    outcome_observed    BOOLEAN DEFAULT FALSE,
    actual_outcome      VARCHAR(50),
    outcome_observed_at TIMESTAMPTZ,
    outcome_notes       TEXT
);

CREATE INDEX IF NOT EXISTS idx_assessments_symbol ON ai_assessments(symbol, assessed_at DESC);

-- ── Market Memory (lessons + history) ────────────────────────
CREATE TABLE IF NOT EXISTS memory_lessons (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesson_type     VARCHAR(50) NOT NULL,
    -- lesson_type: incorrect_assessment | missed_risk | source_quality
    --              technical_error | strategy_insight | market_observation
    symbol          VARCHAR(20),
    description     TEXT NOT NULL,
    original_assessment_id UUID REFERENCES ai_assessments(id),
    lesson_detail   TEXT,
    severity        VARCHAR(20) DEFAULT 'medium',
    applied         BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Chat History ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_messages (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role        VARCHAR(20) NOT NULL,  -- user | assistant | system
    content     TEXT NOT NULL,
    tokens_used INTEGER,
    model_used  VARCHAR(100),
    context_sources JSONB DEFAULT '[]',   -- RAG sources used
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_messages(user_id, created_at DESC);

-- ── Scheduler Jobs Log ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS scheduler_jobs (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_name    VARCHAR(100) NOT NULL,
    job_type    VARCHAR(50) NOT NULL,
    status      VARCHAR(30) DEFAULT 'pending',
    started_at  TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    duration_seconds NUMERIC(10,2),
    result_summary TEXT,
    error_message  TEXT,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_jobs_name ON scheduler_jobs(job_name, created_at DESC);

-- ── Audit Log ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS audit_log (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID REFERENCES users(id),
    action      VARCHAR(200) NOT NULL,
    resource    VARCHAR(200),
    ip_address  INET,
    user_agent  TEXT,
    request_data JSONB,
    response_status INTEGER,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_user   ON audit_log(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_log(action, created_at DESC);

-- ============================================================
-- EISHERT BOT — Prompt 3 Schema Extensions
-- Exchange integration, trading, risk, positions, payments
-- ============================================================

-- ── Exchange Accounts ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS exchange_accounts (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exchange        VARCHAR(50) NOT NULL DEFAULT 'bybit',
    label           VARCHAR(100),
    api_key_hint    VARCHAR(20),          -- last 4 chars only — never store full key here
    is_testnet      BOOLEAN DEFAULT TRUE,
    is_active       BOOLEAN DEFAULT TRUE,
    permissions     JSONB DEFAULT '[]',   -- ['read', 'spot_trading'] — no withdrawals
    connection_status VARCHAR(30) DEFAULT 'disconnected',
    -- status: connected | disconnected | error | invalid_key
    last_connected  TIMESTAMPTZ,
    last_error      TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_exchange_accounts_user ON exchange_accounts(user_id);

-- ── Balance Snapshots ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS balance_snapshots (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    exchange_account_id UUID NOT NULL REFERENCES exchange_accounts(id) ON DELETE CASCADE,
    total_equity    NUMERIC(28,8) NOT NULL,
    available_balance NUMERIC(28,8) NOT NULL,
    locked_balance  NUMERIC(28,8) NOT NULL DEFAULT 0,
    asset_balances  JSONB DEFAULT '{}',  -- {"BTC": "0.5", "USDT": "1000"}
    source          VARCHAR(30) DEFAULT 'sync', -- sync | manual | websocket
    is_stale        BOOLEAN DEFAULT FALSE,
    fetched_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_balance_snapshots_account ON balance_snapshots(exchange_account_id, fetched_at DESC);

-- ── Trading Configuration ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS trading_configs (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                 UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exchange_account_id     UUID REFERENCES exchange_accounts(id),
    mode                    VARCHAR(30) DEFAULT 'paper',
    -- mode: paper | live
    is_autonomous_enabled   BOOLEAN DEFAULT FALSE,
    live_trading_authorised BOOLEAN DEFAULT FALSE,
    authorised_at           TIMESTAMPTZ,
    max_trades_per_day      INTEGER DEFAULT 5,
    trading_pairs           JSONB DEFAULT '["BTCUSDT","ETHUSDT"]',
    active_strategy_id      UUID,
    bot_status              VARCHAR(20) DEFAULT 'stopped',
    -- bot_status: running | stopped | paused
    bot_stopped_at          TIMESTAMPTZ,
    bot_started_at          TIMESTAMPTZ,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_trading_config_user ON trading_configs(user_id);

-- ── Risk Configuration ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS risk_configs (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                 UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    risk_per_trade_pct      NUMERIC(5,2) DEFAULT 1.5,
    daily_loss_limit_pct    NUMERIC(5,2) DEFAULT 5.0,
    max_drawdown_pct        NUMERIC(5,2) DEFAULT 15.0,
    max_open_positions      INTEGER DEFAULT 3,
    max_daily_trades        INTEGER DEFAULT 5,
    max_total_exposure_pct  NUMERIC(5,2) DEFAULT 40.0,
    default_stop_loss_pct   NUMERIC(5,2) DEFAULT 2.5,
    default_take_profit_pct NUMERIC(5,2) DEFAULT 5.0,
    fee_allowance_pct       NUMERIC(5,3) DEFAULT 0.1,
    slippage_allowance_pct  NUMERIC(5,3) DEFAULT 0.2,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_risk_config_user ON risk_configs(user_id);

-- ── Trading Strategies ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS strategies (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name            VARCHAR(200) NOT NULL,
    version         VARCHAR(20) DEFAULT '1.0',
    description     TEXT,
    entry_rules     JSONB DEFAULT '[]',
    exit_rules      JSONB DEFAULT '[]',
    timeframes      JSONB DEFAULT '["4h","1d"]',
    indicators      JSONB DEFAULT '[]',
    risk_level      VARCHAR(20) DEFAULT 'medium',
    supported_pairs JSONB DEFAULT '[]',
    is_active       BOOLEAN DEFAULT FALSE,
    is_tested       BOOLEAN DEFAULT FALSE,
    is_live_approved BOOLEAN DEFAULT FALSE,
    win_rate        NUMERIC(5,2),
    max_drawdown    NUMERIC(5,2),
    profit_factor   NUMERIC(8,4),
    total_trades    INTEGER DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_strategies_user ON strategies(user_id);

-- ── Orders ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exchange_account_id UUID REFERENCES exchange_accounts(id),
    exchange_order_id   VARCHAR(100),          -- returned by Bybit
    client_order_id     VARCHAR(100) UNIQUE,   -- idempotency key
    symbol              VARCHAR(20) NOT NULL,
    side                VARCHAR(10) NOT NULL,  -- Buy | Sell
    order_type          VARCHAR(20) NOT NULL,  -- Market | Limit
    mode                VARCHAR(20) DEFAULT 'paper', -- paper | live
    source              VARCHAR(20) DEFAULT 'manual', -- manual | ai_auto
    quantity            NUMERIC(28,8) NOT NULL,
    price               NUMERIC(28,8),         -- null for market orders
    stop_loss_price     NUMERIC(28,8),
    take_profit_price   NUMERIC(28,8),
    status              VARCHAR(30) DEFAULT 'pending',
    -- status: pending | submitted | partial | filled | cancelled | rejected | failed
    filled_quantity     NUMERIC(28,8) DEFAULT 0,
    avg_fill_price      NUMERIC(28,8),
    trading_fee         NUMERIC(28,8) DEFAULT 0,
    fee_currency        VARCHAR(10),
    strategy_id         UUID REFERENCES strategies(id),
    assessment_id       UUID REFERENCES ai_assessments(id),
    risk_approved       BOOLEAN DEFAULT FALSE,
    risk_rejection_reason TEXT,
    exchange_response   JSONB,
    submitted_at        TIMESTAMPTZ,
    filled_at           TIMESTAMPTZ,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_orders_user       ON orders(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_orders_symbol     ON orders(symbol);
CREATE INDEX IF NOT EXISTS idx_orders_status     ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_exchange   ON orders(exchange_order_id);
CREATE INDEX IF NOT EXISTS idx_orders_client     ON orders(client_order_id);

-- ── Positions ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS positions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exchange_account_id UUID REFERENCES exchange_accounts(id),
    symbol              VARCHAR(20) NOT NULL,
    side                VARCHAR(10) NOT NULL,  -- long | short (spot always long)
    mode                VARCHAR(20) DEFAULT 'paper',
    source              VARCHAR(20) DEFAULT 'manual',
    entry_order_id      UUID REFERENCES orders(id),
    quantity            NUMERIC(28,8) NOT NULL,
    entry_price         NUMERIC(28,8) NOT NULL,
    current_price       NUMERIC(28,8),
    stop_loss_price     NUMERIC(28,8),
    take_profit_price   NUMERIC(28,8),
    stop_loss_order_id  VARCHAR(100),    -- exchange SL order ID if placed on exchange
    take_profit_order_id VARCHAR(100),
    sl_on_exchange      BOOLEAN DEFAULT FALSE,
    tp_on_exchange      BOOLEAN DEFAULT FALSE,
    invested_amount     NUMERIC(28,8),
    unrealised_pnl      NUMERIC(28,8) DEFAULT 0,
    realised_pnl        NUMERIC(28,8) DEFAULT 0,
    total_fees          NUMERIC(28,8) DEFAULT 0,
    status              VARCHAR(20) DEFAULT 'open',
    -- status: open | closed | partially_closed | liquidated
    exit_price          NUMERIC(28,8),
    exit_reason         VARCHAR(100),   -- take_profit | stop_loss | manual | ai_decision | emergency
    opened_at           TIMESTAMPTZ DEFAULT NOW(),
    closed_at           TIMESTAMPTZ,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_positions_user   ON positions(user_id, status);
CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol, status);

-- ── P&L Records ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pnl_records (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    position_id     UUID REFERENCES positions(id),
    order_id        UUID REFERENCES orders(id),
    record_type     VARCHAR(30) NOT NULL,
    -- record_type: realised_trade | unrealised_snapshot | fee | deposit
    --              withdrawal | internal_transfer | payment_send | payment_receive
    symbol          VARCHAR(20),
    amount          NUMERIC(28,8) NOT NULL,  -- positive = profit/income, negative = loss/cost
    currency        VARCHAR(10) DEFAULT 'USDT',
    description     TEXT,
    period_date     DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_pnl_user_date ON pnl_records(user_id, period_date DESC);
CREATE INDEX IF NOT EXISTS idx_pnl_type      ON pnl_records(record_type);

-- ── Daily Risk Tracking ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS daily_risk_tracking (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tracking_date       DATE NOT NULL DEFAULT CURRENT_DATE,
    trades_today        INTEGER DEFAULT 0,
    wins_today          INTEGER DEFAULT 0,
    losses_today        INTEGER DEFAULT 0,
    realised_pnl_today  NUMERIC(28,8) DEFAULT 0,
    fees_today          NUMERIC(28,8) DEFAULT 0,
    daily_loss_used_pct NUMERIC(5,2) DEFAULT 0,
    limit_breached      BOOLEAN DEFAULT FALSE,
    UNIQUE(user_id, tracking_date)
);
CREATE INDEX IF NOT EXISTS idx_daily_risk_user ON daily_risk_tracking(user_id, tracking_date DESC);

-- ── Bot Control Events ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event_type      VARCHAR(50) NOT NULL,
    -- event_type: started | stopped | paused | emergency_stop
    --             live_trading_activated | live_trading_deactivated
    triggered_by    VARCHAR(50) DEFAULT 'user',
    details         TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_bot_events_user ON bot_events(user_id, created_at DESC);

-- ── Payment Wallets ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS payment_wallets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    wallet_type     VARCHAR(30) DEFAULT 'usdt_trc20',
    address         VARCHAR(500),
    network         VARCHAR(30) DEFAULT 'TRC-20',
    label           VARCHAR(100),
    is_default      BOOLEAN DEFAULT TRUE,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_wallet_user ON payment_wallets(user_id, wallet_type);

-- ── Payment Transactions ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS payment_transactions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tx_type             VARCHAR(30) NOT NULL,
    -- tx_type: receive | send | internal_transfer | payment_request
    tx_reference        VARCHAR(200),    -- blockchain txid or internal ref
    from_address        VARCHAR(500),
    to_address          VARCHAR(500),
    to_user_id          UUID REFERENCES users(id),   -- for internal transfers
    amount              NUMERIC(28,8) NOT NULL,
    currency            VARCHAR(10) DEFAULT 'USDT',
    network             VARCHAR(30) DEFAULT 'TRC-20',
    network_fee         NUMERIC(28,8) DEFAULT 0,
    description         TEXT,
    status              VARCHAR(30) DEFAULT 'pending',
    -- status: pending | submitted | confirmed | completed | failed | cancelled
    confirmations       INTEGER DEFAULT 0,
    confirmed_at        TIMESTAMPTZ,
    provider_response   JSONB,
    requires_confirmation BOOLEAN DEFAULT TRUE,
    confirmed_by_user   BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_payment_tx_user   ON payment_transactions(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_payment_tx_ref    ON payment_transactions(tx_reference);

-- ── Payment Requests ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS payment_requests (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount          NUMERIC(28,8) NOT NULL,
    currency        VARCHAR(10) DEFAULT 'USDT',
    description     TEXT,
    reference_code  VARCHAR(50) UNIQUE,
    is_paid         BOOLEAN DEFAULT FALSE,
    paid_at         TIMESTAMPTZ,
    paid_tx_id      UUID REFERENCES payment_transactions(id),
    expires_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_payment_requests_user ON payment_requests(user_id, created_at DESC);

-- ── Notifications ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS notifications (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    ntype           VARCHAR(50) NOT NULL,
    -- ntype: trade_executed | trade_rejected | stop_loss | take_profit
    --        bot_started | bot_stopped | risk_limit | payment_received
    --        payment_sent | payment_failed | exchange_disconnected | research_complete
    title           VARCHAR(200) NOT NULL,
    message         TEXT,
    is_read         BOOLEAN DEFAULT FALSE,
    metadata        JSONB DEFAULT '{}',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(user_id, is_read);

-- ============================================================
-- EISHERT BOT — Prompt 4 Schema Extensions
-- Encrypted API credentials store
-- ============================================================

-- ── Encrypted API Credentials ─────────────────────────────────
CREATE TABLE IF NOT EXISTS api_credentials (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider        VARCHAR(50) NOT NULL,
    -- provider: openai | bybit | coingecko | newsapi
    label           VARCHAR(100),
    -- Encrypted fields — never stored or logged in plaintext
    encrypted_key   TEXT,          -- AES-256-GCM encrypted API key
    encrypted_secret TEXT,         -- AES-256-GCM encrypted API secret (Bybit only)
    key_hint        VARCHAR(20),   -- Last 4 chars only, for display
    -- Configuration metadata
    extra_config    JSONB DEFAULT '{}',
    -- e.g. {"model": "gpt-4o", "is_testnet": true, "environment": "mainnet"}
    is_active       BOOLEAN DEFAULT TRUE,
    connection_status VARCHAR(30) DEFAULT 'not_tested',
    -- status: connected | failed | invalid_key | not_tested | service_unavailable
    last_tested     TIMESTAMPTZ,
    last_test_error TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, provider)
);

CREATE INDEX IF NOT EXISTS idx_api_credentials_user     ON api_credentials(user_id);
CREATE INDEX IF NOT EXISTS idx_api_credentials_provider ON api_credentials(user_id, provider);
