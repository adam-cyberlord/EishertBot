"""
EISHERT BOT — SQLAlchemy ORM Models
Mirrors migrations.sql exactly. pgvector columns use the Vector type.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, Float, ForeignKey,
    Index, Integer, Numeric, String, Text, UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import relationship

from app.database.connection import Base

EMBEDDING_DIM = 1536  # text-embedding-3-small


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _uuid() -> uuid.UUID:
    return uuid.uuid4()


# ── Users ─────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    email           = Column(String(255), unique=True, nullable=False, index=True)
    name            = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active       = Column(Boolean, default=True)
    is_verified     = Column(Boolean, default=False)
    tier            = Column(String(50), default="standard")
    created_at      = Column(DateTime(timezone=True), default=_now)
    updated_at      = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    documents     = relationship("Document",    back_populates="user", cascade="all, delete")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete")


# ── Refresh Tokens ────────────────────────────────────────────
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash  = Column(String(255), nullable=False)
    expires_at  = Column(DateTime(timezone=True), nullable=False)
    revoked     = Column(Boolean, default=False)
    created_at  = Column(DateTime(timezone=True), default=_now)

    user = relationship("User", back_populates="refresh_tokens")


# ── Documents ─────────────────────────────────────────────────
class Document(Base):
    __tablename__ = "documents"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id         = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename        = Column(String(500), nullable=False)
    original_name   = Column(String(500), nullable=False)
    file_size_bytes = Column(BigInteger, nullable=False)
    page_count      = Column(Integer)
    status          = Column(String(50), default="uploaded")
    error_message   = Column(Text)
    file_path       = Column(String(1000), nullable=False)
    sha256_hash     = Column(String(64))
    created_at      = Column(DateTime(timezone=True), default=_now)
    updated_at      = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    user            = relationship("User",           back_populates="documents")
    chunks          = relationship("DocumentChunk",  back_populates="document", cascade="all, delete")
    knowledge_items = relationship("KnowledgeItem",  back_populates="document", cascade="all, delete")


# ── Document Chunks ───────────────────────────────────────────
class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    page_number = Column(Integer)
    section     = Column(String(500))
    content     = Column(Text, nullable=False)
    token_count = Column(Integer)
    embedding   = Column(Vector(EMBEDDING_DIM))
    created_at  = Column(DateTime(timezone=True), default=_now)

    document = relationship("Document", back_populates="chunks")

    __table_args__ = (
        Index("idx_chunks_embedding", "embedding",
              postgresql_using="ivfflat",
              postgresql_with={"lists": 100},
              postgresql_ops={"embedding": "vector_cosine_ops"}),
    )


# ── Knowledge Items ───────────────────────────────────────────
class KnowledgeItem(Base):
    __tablename__ = "knowledge_items"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    category    = Column(String(100), nullable=False, index=True)
    title       = Column(String(500), nullable=False)
    content     = Column(Text, nullable=False)
    explanation = Column(Text)
    page_number = Column(Integer)
    section     = Column(String(500))
    importance  = Column(Integer, default=5)
    embedding   = Column(Vector(EMBEDDING_DIM))
    created_at  = Column(DateTime(timezone=True), default=_now)

    document = relationship("Document", back_populates="knowledge_items")


# ── Research Reports ──────────────────────────────────────────
class ResearchReport(Base):
    __tablename__ = "research_reports"

    id                      = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    symbol                  = Column(String(20), nullable=False, index=True)
    report_type             = Column(String(50), default="full")
    status                  = Column(String(30), default="pending")
    triggered_by            = Column(String(50), default="scheduler")
    project_overview        = Column(Text)
    fundamental_assessment  = Column(Text)
    tokenomics_assessment   = Column(Text)
    technical_assessment    = Column(Text)
    liquidity_assessment    = Column(Text)
    dev_activity_assessment = Column(Text)
    security_assessment     = Column(Text)
    sentiment_assessment    = Column(Text)
    regulatory_assessment   = Column(Text)
    positive_findings       = Column(JSONB, default=list)
    negative_findings       = Column(JSONB, default=list)
    unverified_claims       = Column(JSONB, default=list)
    source_references       = Column(JSONB, default=list)
    final_assessment        = Column(String(30))
    confidence_score        = Column(Numeric(4, 2))
    ai_explanation          = Column(Text)
    missing_information     = Column(JSONB, default=list)
    conflicting_evidence    = Column(JSONB, default=list)
    error_message           = Column(Text)
    research_date           = Column(DateTime(timezone=True), default=_now)
    created_at              = Column(DateTime(timezone=True), default=_now)
    updated_at              = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    sources     = relationship("ResearchSource", back_populates="report", cascade="all, delete")
    assessments = relationship("AIAssessment",   back_populates="report")


# ── Research Sources ──────────────────────────────────────────
class ResearchSource(Base):
    __tablename__ = "research_sources"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    report_id        = Column(UUID(as_uuid=True), ForeignKey("research_reports.id", ondelete="CASCADE"), nullable=False)
    url              = Column(Text)
    title            = Column(String(500))
    source_type      = Column(String(50))
    quality_score    = Column(Integer, default=5)
    publication_date = Column(DateTime(timezone=True))
    retrieved_at     = Column(DateTime(timezone=True), default=_now)
    summary          = Column(Text)
    contradicts      = Column(UUID(as_uuid=True), ForeignKey("research_sources.id"), nullable=True)

    report = relationship("ResearchReport", back_populates="sources")


# ── Market Data ───────────────────────────────────────────────
class MarketData(Base):
    __tablename__ = "market_data"

    id        = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    symbol    = Column(String(20), nullable=False)
    timeframe = Column(String(10), nullable=False)
    open_time = Column(DateTime(timezone=True), nullable=False)
    open      = Column(Numeric(28, 8), nullable=False)
    high      = Column(Numeric(28, 8), nullable=False)
    low       = Column(Numeric(28, 8), nullable=False)
    close     = Column(Numeric(28, 8), nullable=False)
    volume    = Column(Numeric(28, 4), nullable=False)
    source    = Column(String(50), default="coingecko")
    fetched_at = Column(DateTime(timezone=True), default=_now)

    __table_args__ = (
        UniqueConstraint("symbol", "timeframe", "open_time", name="uq_market_data"),
    )


# ── Technical Analyses ────────────────────────────────────────
class TechnicalAnalysis(Base):
    __tablename__ = "technical_analyses"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    symbol           = Column(String(20), nullable=False)
    timeframe        = Column(String(10), nullable=False)
    analysed_at      = Column(DateTime(timezone=True), default=_now)
    close_price      = Column(Numeric(28, 8))
    rsi_14           = Column(Numeric(8, 4))
    macd_line        = Column(Numeric(16, 8))
    macd_signal      = Column(Numeric(16, 8))
    macd_histogram   = Column(Numeric(16, 8))
    ema_20           = Column(Numeric(28, 8))
    ema_50           = Column(Numeric(28, 8))
    sma_20           = Column(Numeric(28, 8))
    sma_50           = Column(Numeric(28, 8))
    bb_upper         = Column(Numeric(28, 8))
    bb_middle        = Column(Numeric(28, 8))
    bb_lower         = Column(Numeric(28, 8))
    atr_14           = Column(Numeric(16, 8))
    volume_avg_20    = Column(Numeric(28, 4))
    support_level    = Column(Numeric(28, 8))
    resistance_level = Column(Numeric(28, 8))
    trend            = Column(String(20))
    trend_strength   = Column(String(20))
    ai_summary       = Column(Text)


# ── Candlestick Patterns ──────────────────────────────────────
class CandlestickPattern(Base):
    __tablename__ = "candlestick_patterns"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    symbol           = Column(String(20), nullable=False)
    timeframe        = Column(String(10), nullable=False)
    detected_at      = Column(DateTime(timezone=True), default=_now)
    pattern_name     = Column(String(100), nullable=False)
    pattern_type     = Column(String(20), nullable=False)
    candle_data      = Column(JSONB)
    reliability_pct  = Column(Integer)
    confirmation     = Column(String(50))
    market_context   = Column(Text)
    ai_explanation   = Column(Text)
    false_signal_risk = Column(Text)


# ── AI Assessments ────────────────────────────────────────────
class AIAssessment(Base):
    __tablename__ = "ai_assessments"

    id                   = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    symbol               = Column(String(20), nullable=False)
    assessment           = Column(String(30), nullable=False)
    confidence_score     = Column(Numeric(4, 2))
    market_conditions    = Column(Text)
    fundamental_summary  = Column(Text)
    technical_summary    = Column(Text)
    candlestick_summary  = Column(Text)
    liquidity_summary    = Column(Text)
    risk_factors         = Column(JSONB, default=list)
    supporting_evidence  = Column(JSONB, default=list)
    conflicting_evidence = Column(JSONB, default=list)
    missing_information  = Column(JSONB, default=list)
    final_reasoning      = Column(Text)
    report_id            = Column(UUID(as_uuid=True), ForeignKey("research_reports.id"), nullable=True)
    assessed_at          = Column(DateTime(timezone=True), default=_now)
    outcome_observed     = Column(Boolean, default=False)
    actual_outcome       = Column(String(50))
    outcome_observed_at  = Column(DateTime(timezone=True))
    outcome_notes        = Column(Text)

    report = relationship("ResearchReport", back_populates="assessments")


# ── Memory Lessons ────────────────────────────────────────────
class MemoryLesson(Base):
    __tablename__ = "memory_lessons"

    id                       = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    lesson_type              = Column(String(50), nullable=False)
    symbol                   = Column(String(20))
    description              = Column(Text, nullable=False)
    original_assessment_id   = Column(UUID(as_uuid=True), ForeignKey("ai_assessments.id"), nullable=True)
    lesson_detail            = Column(Text)
    severity                 = Column(String(20), default="medium")
    applied                  = Column(Boolean, default=False)
    created_at               = Column(DateTime(timezone=True), default=_now)


# ── Chat Messages ─────────────────────────────────────────────
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id         = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role            = Column(String(20), nullable=False)
    content         = Column(Text, nullable=False)
    tokens_used     = Column(Integer)
    model_used      = Column(String(100))
    context_sources = Column(JSONB, default=list)
    created_at      = Column(DateTime(timezone=True), default=_now)

    user = relationship("User", back_populates="chat_messages")


# ── Scheduler Jobs ────────────────────────────────────────────
class SchedulerJob(Base):
    __tablename__ = "scheduler_jobs"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    job_name         = Column(String(100), nullable=False)
    job_type         = Column(String(50), nullable=False)
    status           = Column(String(30), default="pending")
    started_at       = Column(DateTime(timezone=True))
    completed_at     = Column(DateTime(timezone=True))
    duration_seconds = Column(Numeric(10, 2))
    result_summary   = Column(Text)
    error_message    = Column(Text)
    created_at       = Column(DateTime(timezone=True), default=_now)


# ── Audit Log ─────────────────────────────────────────────────
class AuditLog(Base):
    __tablename__ = "audit_log"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id         = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action          = Column(String(200), nullable=False)
    resource        = Column(String(200))
    ip_address      = Column(INET)
    user_agent      = Column(Text)
    request_data    = Column(JSONB)
    response_status = Column(Integer)
    created_at      = Column(DateTime(timezone=True), default=_now)


# ═══════════════════════════════════════════════════════════════
# PROMPT 3 — Trading, Risk, Payments, Notifications
# ═══════════════════════════════════════════════════════════════

# ── Exchange Accounts ──────────────────────────────────────────
class ExchangeAccount(Base):
    __tablename__ = "exchange_accounts"

    id                = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id           = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    exchange          = Column(String(50), default="bybit")
    label             = Column(String(100))
    api_key_hint      = Column(String(20))
    is_testnet        = Column(Boolean, default=True)
    is_active         = Column(Boolean, default=True)
    permissions       = Column(JSONB, default=list)
    connection_status = Column(String(30), default="disconnected")
    last_connected    = Column(DateTime(timezone=True))
    last_error        = Column(Text)
    created_at        = Column(DateTime(timezone=True), default=_now)
    updated_at        = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    balance_snapshots = relationship("BalanceSnapshot", back_populates="exchange_account", cascade="all, delete")
    orders            = relationship("Order",           back_populates="exchange_account")
    positions         = relationship("Position",        back_populates="exchange_account")


# ── Balance Snapshots ─────────────────────────────────────────
class BalanceSnapshot(Base):
    __tablename__ = "balance_snapshots"

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    exchange_account_id = Column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id", ondelete="CASCADE"), nullable=False)
    total_equity        = Column(Numeric(28, 8), nullable=False)
    available_balance   = Column(Numeric(28, 8), nullable=False)
    locked_balance      = Column(Numeric(28, 8), default=0)
    asset_balances      = Column(JSONB, default=dict)
    source              = Column(String(30), default="sync")
    is_stale            = Column(Boolean, default=False)
    fetched_at          = Column(DateTime(timezone=True), default=_now)

    exchange_account = relationship("ExchangeAccount", back_populates="balance_snapshots")


# ── Trading Configuration ─────────────────────────────────────
class TradingConfig(Base):
    __tablename__ = "trading_configs"

    id                      = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id                 = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    exchange_account_id     = Column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=True)
    mode                    = Column(String(30), default="paper")
    is_autonomous_enabled   = Column(Boolean, default=False)
    live_trading_authorised = Column(Boolean, default=False)
    authorised_at           = Column(DateTime(timezone=True))
    max_trades_per_day      = Column(Integer, default=5)
    trading_pairs           = Column(JSONB, default=list)
    active_strategy_id      = Column(UUID(as_uuid=True), ForeignKey("strategies.id"), nullable=True)
    bot_status              = Column(String(20), default="stopped")
    bot_stopped_at          = Column(DateTime(timezone=True))
    bot_started_at          = Column(DateTime(timezone=True))
    created_at              = Column(DateTime(timezone=True), default=_now)
    updated_at              = Column(DateTime(timezone=True), default=_now, onupdate=_now)


# ── Risk Configuration ────────────────────────────────────────
class RiskConfig(Base):
    __tablename__ = "risk_configs"

    id                      = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id                 = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    risk_per_trade_pct      = Column(Numeric(5, 2), default=1.5)
    daily_loss_limit_pct    = Column(Numeric(5, 2), default=5.0)
    max_drawdown_pct        = Column(Numeric(5, 2), default=15.0)
    max_open_positions      = Column(Integer, default=3)
    max_daily_trades        = Column(Integer, default=5)
    max_total_exposure_pct  = Column(Numeric(5, 2), default=40.0)
    default_stop_loss_pct   = Column(Numeric(5, 2), default=2.5)
    default_take_profit_pct = Column(Numeric(5, 2), default=5.0)
    fee_allowance_pct       = Column(Numeric(5, 3), default=0.1)
    slippage_allowance_pct  = Column(Numeric(5, 3), default=0.2)
    created_at              = Column(DateTime(timezone=True), default=_now)
    updated_at              = Column(DateTime(timezone=True), default=_now, onupdate=_now)


# ── Strategies ────────────────────────────────────────────────
class Strategy(Base):
    __tablename__ = "strategies"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id          = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name             = Column(String(200), nullable=False)
    version          = Column(String(20), default="1.0")
    description      = Column(Text)
    entry_rules      = Column(JSONB, default=list)
    exit_rules       = Column(JSONB, default=list)
    timeframes       = Column(JSONB, default=list)
    indicators       = Column(JSONB, default=list)
    risk_level       = Column(String(20), default="medium")
    supported_pairs  = Column(JSONB, default=list)
    is_active        = Column(Boolean, default=False)
    is_tested        = Column(Boolean, default=False)
    is_live_approved = Column(Boolean, default=False)
    win_rate         = Column(Numeric(5, 2))
    max_drawdown     = Column(Numeric(5, 2))
    profit_factor    = Column(Numeric(8, 4))
    total_trades     = Column(Integer, default=0)
    created_at       = Column(DateTime(timezone=True), default=_now)
    updated_at       = Column(DateTime(timezone=True), default=_now, onupdate=_now)


# ── Orders ─────────────────────────────────────────────────────
class Order(Base):
    __tablename__ = "orders"

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id             = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    exchange_account_id = Column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=True)
    exchange_order_id   = Column(String(100))
    client_order_id     = Column(String(100), unique=True)
    symbol              = Column(String(20), nullable=False)
    side                = Column(String(10), nullable=False)
    order_type          = Column(String(20), nullable=False)
    mode                = Column(String(20), default="paper")
    source              = Column(String(20), default="manual")
    quantity            = Column(Numeric(28, 8), nullable=False)
    price               = Column(Numeric(28, 8))
    stop_loss_price     = Column(Numeric(28, 8))
    take_profit_price   = Column(Numeric(28, 8))
    status              = Column(String(30), default="pending")
    filled_quantity     = Column(Numeric(28, 8), default=0)
    avg_fill_price      = Column(Numeric(28, 8))
    trading_fee         = Column(Numeric(28, 8), default=0)
    fee_currency        = Column(String(10))
    strategy_id         = Column(UUID(as_uuid=True), ForeignKey("strategies.id"), nullable=True)
    assessment_id       = Column(UUID(as_uuid=True), ForeignKey("ai_assessments.id"), nullable=True)
    risk_approved       = Column(Boolean, default=False)
    risk_rejection_reason = Column(Text)
    exchange_response   = Column(JSONB)
    submitted_at        = Column(DateTime(timezone=True))
    filled_at           = Column(DateTime(timezone=True))
    created_at          = Column(DateTime(timezone=True), default=_now)
    updated_at          = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    exchange_account = relationship("ExchangeAccount", back_populates="orders")
    position         = relationship("Position", back_populates="entry_order", foreign_keys="Position.entry_order_id")


# ── Positions ──────────────────────────────────────────────────
class Position(Base):
    __tablename__ = "positions"

    id                   = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id              = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    exchange_account_id  = Column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=True)
    symbol               = Column(String(20), nullable=False)
    side                 = Column(String(10), nullable=False)
    mode                 = Column(String(20), default="paper")
    source               = Column(String(20), default="manual")
    entry_order_id       = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    quantity             = Column(Numeric(28, 8), nullable=False)
    entry_price          = Column(Numeric(28, 8), nullable=False)
    current_price        = Column(Numeric(28, 8))
    stop_loss_price      = Column(Numeric(28, 8))
    take_profit_price    = Column(Numeric(28, 8))
    stop_loss_order_id   = Column(String(100))
    take_profit_order_id = Column(String(100))
    sl_on_exchange       = Column(Boolean, default=False)
    tp_on_exchange       = Column(Boolean, default=False)
    invested_amount      = Column(Numeric(28, 8))
    unrealised_pnl       = Column(Numeric(28, 8), default=0)
    realised_pnl         = Column(Numeric(28, 8), default=0)
    total_fees           = Column(Numeric(28, 8), default=0)
    status               = Column(String(20), default="open")
    exit_price           = Column(Numeric(28, 8))
    exit_reason          = Column(String(100))
    opened_at            = Column(DateTime(timezone=True), default=_now)
    closed_at            = Column(DateTime(timezone=True))
    created_at           = Column(DateTime(timezone=True), default=_now)
    updated_at           = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    exchange_account = relationship("ExchangeAccount", back_populates="positions")
    entry_order      = relationship("Order", back_populates="position", foreign_keys=[entry_order_id])


# ── P&L Records ───────────────────────────────────────────────
class PnLRecord(Base):
    __tablename__ = "pnl_records"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    position_id = Column(UUID(as_uuid=True), ForeignKey("positions.id"), nullable=True)
    order_id    = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    record_type = Column(String(30), nullable=False)
    symbol      = Column(String(20))
    amount      = Column(Numeric(28, 8), nullable=False)
    currency    = Column(String(10), default="USDT")
    description = Column(Text)
    period_date = Column(String(10))   # YYYY-MM-DD
    created_at  = Column(DateTime(timezone=True), default=_now)


# ── Daily Risk Tracking ───────────────────────────────────────
class DailyRiskTracking(Base):
    __tablename__ = "daily_risk_tracking"

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id             = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    tracking_date       = Column(String(10), nullable=False)   # YYYY-MM-DD
    trades_today        = Column(Integer, default=0)
    wins_today          = Column(Integer, default=0)
    losses_today        = Column(Integer, default=0)
    realised_pnl_today  = Column(Numeric(28, 8), default=0)
    fees_today          = Column(Numeric(28, 8), default=0)
    daily_loss_used_pct = Column(Numeric(5, 2), default=0)
    limit_breached      = Column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("user_id", "tracking_date", name="uq_daily_risk"),
    )


# ── Bot Events ─────────────────────────────────────────────────
class BotEvent(Base):
    __tablename__ = "bot_events"

    id           = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id      = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    event_type   = Column(String(50), nullable=False)
    triggered_by = Column(String(50), default="user")
    details      = Column(Text)
    created_at   = Column(DateTime(timezone=True), default=_now)


# ── Payment Wallets ───────────────────────────────────────────
class PaymentWallet(Base):
    __tablename__ = "payment_wallets"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    wallet_type = Column(String(30), default="usdt_trc20")
    address     = Column(String(500))
    network     = Column(String(30), default="TRC-20")
    label       = Column(String(100))
    is_default  = Column(Boolean, default=True)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime(timezone=True), default=_now)

    __table_args__ = (
        UniqueConstraint("user_id", "wallet_type", name="uq_wallet_user"),
    )


# ── Payment Transactions ──────────────────────────────────────
class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id                   = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id              = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    tx_type              = Column(String(30), nullable=False)
    tx_reference         = Column(String(200))
    from_address         = Column(String(500))
    to_address           = Column(String(500))
    to_user_id           = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    amount               = Column(Numeric(28, 8), nullable=False)
    currency             = Column(String(10), default="USDT")
    network              = Column(String(30), default="TRC-20")
    network_fee          = Column(Numeric(28, 8), default=0)
    description          = Column(Text)
    status               = Column(String(30), default="pending")
    confirmations        = Column(Integer, default=0)
    confirmed_at         = Column(DateTime(timezone=True))
    provider_response    = Column(JSONB)
    requires_confirmation = Column(Boolean, default=True)
    confirmed_by_user    = Column(Boolean, default=False)
    created_at           = Column(DateTime(timezone=True), default=_now)
    updated_at           = Column(DateTime(timezone=True), default=_now, onupdate=_now)


# ── Payment Requests ──────────────────────────────────────────
class PaymentRequest(Base):
    __tablename__ = "payment_requests"

    id             = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id        = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount         = Column(Numeric(28, 8), nullable=False)
    currency       = Column(String(10), default="USDT")
    description    = Column(Text)
    reference_code = Column(String(50), unique=True)
    is_paid        = Column(Boolean, default=False)
    paid_at        = Column(DateTime(timezone=True))
    paid_tx_id     = Column(UUID(as_uuid=True), ForeignKey("payment_transactions.id"), nullable=True)
    expires_at     = Column(DateTime(timezone=True))
    created_at     = Column(DateTime(timezone=True), default=_now)


# ── Notifications ─────────────────────────────────────────────
class Notification(Base):
    __tablename__ = "notifications"

    id         = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id    = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    ntype      = Column(String(50), nullable=False)
    title      = Column(String(200), nullable=False)
    message    = Column(Text)
    is_read    = Column(Boolean, default=False)
    meta        = Column("metadata", JSONB, default=dict)
    created_at = Column(DateTime(timezone=True), default=_now)


# ═══════════════════════════════════════════════════════════════
# PROMPT 4 — Encrypted API Credentials
# ═══════════════════════════════════════════════════════════════

class ApiCredential(Base):
    """
    Encrypted storage for external API credentials.
    encrypted_key / encrypted_secret hold AES-256-GCM ciphertext.
    They are NEVER returned to the frontend in decrypted form.
    """
    __tablename__ = "api_credentials"

    id                = Column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id           = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider          = Column(String(50), nullable=False)
    label             = Column(String(100))
    encrypted_key     = Column(Text)
    encrypted_secret  = Column(Text)
    key_hint          = Column(String(20))
    extra_config      = Column(JSONB, default=dict)
    is_active         = Column(Boolean, default=True)
    connection_status = Column(String(30), default="not_tested")
    last_tested       = Column(DateTime(timezone=True))
    last_test_error   = Column(Text)
    created_at        = Column(DateTime(timezone=True), default=_now)
    updated_at        = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    __table_args__ = (
        UniqueConstraint("user_id", "provider", name="uq_api_credentials_user_provider"),
    )
