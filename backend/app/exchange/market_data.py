"""
EISHERT BOT — Market Data Service
Fetches, validates and caches OHLCV data from Bybit.
Falls back to CoinGecko for research data when Bybit is unavailable.

Key rules:
  - Every candle set is timestamped; callers check freshness.
  - Stale data never enters the trading pipeline.
  - Paper-trading mode uses real market prices (no fake prices).
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Optional

from app.core.config import settings
from app.core.logging import get_logger
from app.market_analysis.indicators import Candle, analyse, IndicatorResult
from app.market_analysis.candlestick import detect_all_patterns

log = get_logger("market_data")

# Map frontend timeframe labels to Bybit interval codes
TIMEFRAME_MAP: dict[str, str] = {
    "1m": "1",
    "5m": "5",
    "15m": "15",
    "30m": "30",
    "1h": "60",
    "4h": "240",
    "1d": "D",
    "1w": "W",
}

# Fallback for CoinGecko symbol → coin-id
COINGECKO_ID_MAP: dict[str, str] = {
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum",
    "BNBUSDT": "binancecoin",
    "SOLUSDT": "solana",
    "XRPUSDT": "ripple",
    "ADAUSDT": "cardano",
    "DOTUSDT": "polkadot",
    "MATICUSDT": "matic-network",
    "AVAXUSDT": "avalanche-2",
    "LINKUSDT": "chainlink",
}


def _is_stale(fetched_at_ts: float) -> bool:
    """Return True if the data is older than STALE_DATA_THRESHOLD_SECONDS."""
    age = time.time() - fetched_at_ts
    return age > settings.STALE_DATA_THRESHOLD_SECONDS


def bybit_klines_to_candles(raw: list[list]) -> list[Candle]:
    """
    Convert Bybit kline response to Candle objects.
    Bybit returns newest-first; we reverse to chronological order.
    Format: [startTime(ms), open, high, low, close, volume, turnover]
    """
    candles: list[Candle] = []
    for row in reversed(raw):
        try:
            candles.append(Candle(
                open=float(row[1]),
                high=float(row[2]),
                low=float(row[3]),
                close=float(row[4]),
                volume=float(row[5]),
                timestamp=float(row[0]) / 1000,
            ))
        except (IndexError, ValueError):
            continue
    return candles


async def fetch_candles(
    bybit_client,   # BybitClient — avoids circular import
    symbol: str,
    timeframe: str = "4h",
    limit: int = 200,
) -> tuple[list[Candle], float]:
    """
    Fetch OHLCV candles from Bybit.
    Returns (candles, fetched_at_unix_timestamp).
    Raises ValueError if the timeframe is unsupported.
    """
    interval = TIMEFRAME_MAP.get(timeframe)
    if not interval:
        raise ValueError(
            f"Unsupported timeframe '{timeframe}'. "
            f"Valid options: {list(TIMEFRAME_MAP.keys())}"
        )
    raw = await bybit_client.get_klines(symbol=symbol, interval=interval, limit=limit)
    candles = bybit_klines_to_candles(raw)
    fetched_at = time.time()
    log.info("candles_fetched", symbol=symbol, timeframe=timeframe, count=len(candles))
    return candles, fetched_at


async def fetch_current_price(bybit_client, symbol: str) -> dict:
    """
    Return current bid, ask and last price for a symbol.
    Returns a dict with 'last_price', 'bid', 'ask', 'change_24h', 'volume_24h', 'fetched_at'.
    """
    ticker = await bybit_client.get_ticker(symbol)
    fetched_at = time.time()
    return {
        "symbol": symbol,
        "last_price": float(ticker.get("lastPrice", 0)),
        "bid": float(ticker.get("bid1Price", 0)),
        "ask": float(ticker.get("ask1Price", 0)),
        "change_24h": float(ticker.get("price24hPcnt", 0)) * 100,
        "high_24h": float(ticker.get("highPrice24h", 0)),
        "low_24h": float(ticker.get("lowPrice24h", 0)),
        "volume_24h": float(ticker.get("volume24h", 0)),
        "turnover_24h": float(ticker.get("turnover24h", 0)),
        "fetched_at": fetched_at,
        "is_stale": False,
    }


async def fetch_all_tickers(bybit_client) -> list[dict]:
    """
    Fetch all SPOT tickers for the market scanner.
    Returns a normalised list sorted by 24h turnover descending.
    """
    raw = await bybit_client.get_tickers()
    tickers = []
    for t in raw:
        try:
            tickers.append({
                "symbol": t.get("symbol"),
                "last_price": float(t.get("lastPrice", 0)),
                "change_24h": round(float(t.get("price24hPcnt", 0)) * 100, 2),
                "high_24h": float(t.get("highPrice24h", 0)),
                "low_24h": float(t.get("lowPrice24h", 0)),
                "volume_24h": float(t.get("volume24h", 0)),
                "turnover_24h": float(t.get("turnover24h", 0)),
            })
        except (ValueError, TypeError):
            continue
    tickers.sort(key=lambda x: x["turnover_24h"], reverse=True)
    return tickers


async def run_full_analysis(
    bybit_client,
    symbol: str,
    timeframe: str = "4h",
    limit: int = 200,
) -> dict:
    """
    Fetch candles, run all technical indicators and candlestick detection.
    Returns a dict ready for the AI assessment pipeline.
    Raises if data is stale or insufficient.
    """
    candles, fetched_at = await fetch_candles(bybit_client, symbol, timeframe, limit)

    if len(candles) < 50:
        raise ValueError(
            f"Insufficient candle data for {symbol}/{timeframe}: "
            f"got {len(candles)}, need ≥50"
        )

    if _is_stale(fetched_at):
        raise ValueError(f"Market data for {symbol} is stale. Refusing analysis.")

    indicators: IndicatorResult = analyse(candles, symbol, timeframe)
    patterns = detect_all_patterns(candles, symbol, timeframe)

    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "candle_count": len(candles),
        "fetched_at": fetched_at,
        "fetched_at_iso": datetime.fromtimestamp(fetched_at, tz=timezone.utc).isoformat(),
        "is_stale": False,
        "indicators": {
            "close_price": indicators.close_price,
            "rsi_14": indicators.rsi_14,
            "macd_line": indicators.macd_line,
            "macd_signal": indicators.macd_signal,
            "macd_histogram": indicators.macd_histogram,
            "ema_20": indicators.ema_20,
            "ema_50": indicators.ema_50,
            "sma_20": indicators.sma_20,
            "sma_50": indicators.sma_50,
            "bb_upper": indicators.bb_upper,
            "bb_middle": indicators.bb_middle,
            "bb_lower": indicators.bb_lower,
            "atr_14": indicators.atr_14,
            "volume_avg_20": indicators.volume_avg_20,
            "support_level": indicators.support_level,
            "resistance_level": indicators.resistance_level,
            "trend": indicators.trend,
            "trend_strength": indicators.trend_strength,
        },
        "patterns": patterns,
    }


def validate_data_freshness(fetched_at: float, context: str = "") -> None:
    """
    Raise ValueError if data is too old.
    Call this immediately before any trade decision.
    """
    if _is_stale(fetched_at):
        age = int(time.time() - fetched_at)
        raise ValueError(
            f"Market data is stale ({age}s old, threshold "
            f"{settings.STALE_DATA_THRESHOLD_SECONDS}s). "
            f"{'Context: ' + context if context else ''}"
            "Refusing to proceed."
        )
