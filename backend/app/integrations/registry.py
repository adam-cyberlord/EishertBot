"""
EISHERT BOT — Integrations Registry
Single source of truth for every external provider EISHERT BOT can be
configured with: its category, authentication model, documentation link and
whether an API credential exists at all.

This module is intentionally PURE (no FastAPI/SQL/network) so the settings UI,
the /settings/integrations response and the automated tests all share one
catalog — and so the app can never advertise a credential field for a provider
that has no officially supported credential.

TradingView facts encoded here (verified against TradingView's own docs):
  - Embed widgets are free, officially supported, require no API key and are
    hosted on TradingView's servers.
  - The Charting/Advanced Charts library is free to obtain but requires
    TradingView's signed license agreement and official-repo-only distribution.
  - TradingView's REST API is for brokers integrating with TradingView's
    platform; there is no public market-data / indicator-values API.
Therefore TradingView is registered as a KEYLESS market-analysis provider whose
only configuration is an embed toggle plus a licence acknowledgement for the
optional self-hosted charting-library path.
"""
from __future__ import annotations

from typing import Optional

# ── Category definitions ──────────────────────────────────────

CATEGORIES: list[dict] = [
    {"id": "ai",          "label": "AI Providers"},
    {"id": "exchanges",   "label": "Cryptocurrency Exchanges"},
    {"id": "market_data", "label": "Market Analysis & Data Providers"},
    {"id": "payments",    "label": "Payment Providers"},
]

CATEGORY_LABELS = {c["id"]: c["label"] for c in CATEGORIES}

# ── Provider catalog ───────────────────────────────────────────

_TRADINGVIEW_WIDGET_DOCS = "https://www.tradingview.com/widgets/"
_TRADINGVIEW_LIBRARY_DOCS = "https://www.tradingview.com/charting-library-docs/latest/getting_started/quick-start/"
_TRADINGVIEW_API_CLARIFICATION = "https://www.tradingview.com/support/solutions/43000474413/"

PROVIDERS: dict[str, dict] = {

    "openai": {
        "provider": "openai",
        "label": "OpenAI",
        "category": "ai",
        "key_required": True,
        "auth_model": (
            "OpenAI secret API key (sk-…). Required for AI conversations, "
            "research, PDF knowledge extraction and trading assessments."
        ),
        "docs": "https://platform.openai.com/api-keys",
        "credential_fields": ["api_key", "model"],
    },

    "bybit": {
        "provider": "bybit",
        "label": "Bybit",
        "category": "exchanges",
        "key_required": True,
        "auth_model": (
            "Bybit API key + secret with Read and Spot-Trade permissions only. "
            "Withdrawal permission must never be enabled on the trading key."
        ),
        "docs": "https://www.bybit.com/en/help-center/article/How-to-create-an-API-key",
        "credential_fields": ["api_key", "api_secret", "environment"],
    },

    "tradingview": {
        "provider": "tradingview",
        "label": "TradingView",
        "category": "market_data",
        "key_required": False,
        "auth_model": (
            "No API credential exists for this integration. TradingView's official "
            "embed widgets are free, keyless and hosted by TradingView. The optional "
            "self-hosted Charting/Advanced Charts library requires TradingView's "
            "signed licence agreement, and TradingView's REST API is reserved for "
            "brokers integrating with the TradingView platform — there is no public "
            "market-data or indicator-values API."
        ),
        "docs": _TRADINGVIEW_WIDGET_DOCS,
        "extra_docs": {
            "charting_library_docs": _TRADINGVIEW_LIBRARY_DOCS,
            "api_clarification": _TRADINGVIEW_API_CLARIFICATION,
        },
        "credential_fields": [],          # deliberately empty — keyless
        "config_fields": ["embed_enabled", "library_license_acknowledged"],
        "capabilities": {
            "interactive_charts": True,    # via official embed widgets
            "numeric_ta_feed": False,     # no public data API; TA computed in-app
        },
        "licensing_note": (
            "Widget embedding is covered by TradingView's public widget terms. "
            "The downloadable charting library is licence-restricted and must be "
            "obtained only from TradingView's official repositories."
        ),
    },

    "coingecko": {
        "provider": "coingecko",
        "label": "CoinGecko",
        "category": "market_data",
        "key_required": False,
        "auth_model": (
            "No key required on the free public tier; an optional Pro key "
            "(environment variable COINGECKO_API_KEY) raises rate limits."
        ),
        "docs": "https://www.coingecko.com/en/api",
        "credential_fields": [],
    },

    "newsapi": {
        "provider": "newsapi",
        "label": "NewsAPI",
        "category": "market_data",
        "key_required": False,
        "auth_model": (
            "Optional key (environment variable NEWS_API_KEY). Without it, news "
            "gathering in autonomous research is skipped rather than fabricated."
        ),
        "docs": "https://newsapi.org/docs",
        "credential_fields": [],
    },

    "eishert_payments": {
        "provider": "eishert_payments",
        "label": "Eishert Payments",
        "category": "payments",
        "key_required": False,
        "auth_model": (
            "Internal wallet service. On-chain USDT settlement runs through your "
            "Bybit account withdrawal flow or a separately licensed wallet "
            "provider — never through the withdrawal-disabled Bybit trading key."
        ),
        "docs": "",                       # managed inside the Payments page
        "credential_fields": [],
    },
}


def provider_catalog() -> list[dict]:
    """Return the catalog grouped by category, in display order."""
    grouped: list[dict] = []
    for cat in CATEGORIES:
        grouped.append({
            "id": cat["id"],
            "label": cat["label"],
            "providers": [
                dict(spec)
                for pid, spec in PROVIDERS.items()
                if spec["category"] == cat["id"]
            ],
        })
    return grouped


def get_provider(provider: str) -> Optional[dict]:
    return PROVIDERS.get(provider)


def tradingview_widget_interval(timeframe: str) -> str:
    """
    Map EISHERT timeframe labels to TradingView widget interval codes.
    Used only for chart EMBEDS — never presented as data retrieval.
    """
    return {
        "1m": "1", "5m": "5", "15m": "15", "30m": "30",
        "1h": "60", "4h": "240", "1d": "D", "1w": "W",
    }.get(timeframe, "240")
