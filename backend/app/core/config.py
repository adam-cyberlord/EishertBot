"""
EISHERT BOT — Core Configuration
Loads all settings from environment variables / .env file.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator, EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────
    APP_NAME: str = "EISHERT BOT"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_DEBUG: bool = False
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent

    # ── Database ─────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://eishert:password@localhost:5432/eishertbot"
    DATABASE_URL_SYNC: str = "postgresql://eishert:password@localhost:5432/eishertbot"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_ECHO: bool = False

    # ── Redis ────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── OpenAI ───────────────────────────────────────────────
    OPENAI_API_KEY: str = ""
    OPENAI_CHAT_MODEL: str = "gpt-4o"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_MAX_TOKENS: int = 4096
    OPENAI_TEMPERATURE: float = 0.2
    OPENAI_EMBEDDING_DIMENSIONS: int = 1536   # text-embedding-3-small

    # ── JWT ──────────────────────────────────────────────────
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # ── File uploads ─────────────────────────────────────────
    UPLOAD_DIR: Path = Path("./uploads/pdfs")
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_UPLOAD_EXTENSIONS: str = ".pdf"

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def allowed_extensions(self) -> List[str]:
        return [e.strip().lower() for e in self.ALLOWED_UPLOAD_EXTENSIONS.split(",")]

    # ── External APIs ────────────────────────────────────────
    COINGECKO_API_KEY: str = ""
    COINGECKO_BASE_URL: str = "https://api.coingecko.com/api/v3"
    COINMARKETCAP_API_KEY: str = ""
    NEWS_API_KEY: str = ""

    # ── CORS ─────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:8080,http://127.0.0.1:8080"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    # ── Rate Limiting ────────────────────────────────────────
    RATE_LIMIT_DEFAULT: str = "100/minute"
    RATE_LIMIT_AI_CHAT: str = "20/minute"
    RATE_LIMIT_UPLOAD: str = "10/minute"

    # ── Scheduler ────────────────────────────────────────────
    SCHEDULER_TIMEZONE: str = "UTC"
    DAILY_RESEARCH_HOUR: int = 6
    DAILY_RESEARCH_MINUTE: int = 0
    WEEKLY_REVIEW_DAY: str = "monday"
    MONTHLY_REVIEW_DAY: int = 1

    # ── Logging ──────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/eishert.log"

    # ── Security ─────────────────────────────────────────────
    BCRYPT_ROUNDS: int = 12
    TRUSTED_IPS: str = ""

    # ── Bybit Exchange ────────────────────────────────────────
    BYBIT_API_KEY: str = ""
    BYBIT_API_SECRET: str = ""
    BYBIT_TESTNET: bool = True           # Always start on testnet
    BYBIT_BASE_URL: str = "https://api.bybit.com"
    BYBIT_TESTNET_URL: str = "https://api-testnet.bybit.com"
    BYBIT_RECV_WINDOW: int = 5000
    BYBIT_MAX_RETRIES: int = 3

    # ── Trading Configuration Defaults ────────────────────────
    MAX_AUTO_TRADES_PER_DAY: int = 5
    DEFAULT_RISK_PER_TRADE_PCT: float = 1.5
    DEFAULT_DAILY_LOSS_LIMIT_PCT: float = 5.0
    DEFAULT_MAX_DRAWDOWN_PCT: float = 15.0
    DEFAULT_MAX_OPEN_POSITIONS: int = 3
    DEFAULT_MAX_TOTAL_EXPOSURE_PCT: float = 40.0
    DEFAULT_STOP_LOSS_PCT: float = 2.5
    DEFAULT_TAKE_PROFIT_PCT: float = 5.0
    SLIPPAGE_ALLOWANCE_PCT: float = 0.2
    BALANCE_SYNC_INTERVAL_SECONDS: int = 30
    POSITION_MONITOR_INTERVAL_SECONDS: int = 15
    STALE_DATA_THRESHOLD_SECONDS: int = 60

    # ── Payments ──────────────────────────────────────────────
    PAYMENT_MAX_SEND_USDT: float = 50000.0
    PAYMENT_MIN_SEND_USDT: float = 1.0

    # ── TradingView (keyless embed integration) ──────────────
    TRADINGVIEW_WIDGET_LOADER_URL: str = "https://s3.tradingview.com/tv.js"
    TRADINGVIEW_WIDGETS_ENABLED: bool = True   # default state of the embed toggle

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def bybit_active_url(self) -> str:
        return self.BYBIT_TESTNET_URL if self.BYBIT_TESTNET else self.BYBIT_BASE_URL


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance. Reload not needed unless testing."""
    return Settings()


settings = get_settings()
