"""
EISHERT BOT — Technical Analysis Engine
Pure-Python indicator calculations. No external TA library dependency.
Values are always calculated from real data — the AI never invents them.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Candle:
    open: float
    high: float
    low: float
    close: float
    volume: float
    timestamp: Optional[float] = None


@dataclass
class IndicatorResult:
    symbol: str
    timeframe: str
    close_price: float
    rsi_14: Optional[float] = None
    macd_line: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    ema_20: Optional[float] = None
    ema_50: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    atr_14: Optional[float] = None
    volume_avg_20: Optional[float] = None
    support_level: Optional[float] = None
    resistance_level: Optional[float] = None
    trend: Optional[str] = None
    trend_strength: Optional[str] = None


# ── Core calculations ─────────────────────────────────────────

def sma(values: list[float], period: int) -> list[Optional[float]]:
    """Simple Moving Average."""
    result: list[Optional[float]] = [None] * len(values)
    for i in range(period - 1, len(values)):
        result[i] = sum(values[i - period + 1: i + 1]) / period
    return result


def ema(values: list[float], period: int) -> list[Optional[float]]:
    """Exponential Moving Average."""
    result: list[Optional[float]] = [None] * len(values)
    if len(values) < period:
        return result
    k = 2.0 / (period + 1)
    # Seed with SMA of first `period` values
    seed = sum(values[:period]) / period
    result[period - 1] = seed
    for i in range(period, len(values)):
        prev = result[i - 1]
        result[i] = values[i] * k + prev * (1 - k)
    return result


def rsi(closes: list[float], period: int = 14) -> list[Optional[float]]:
    """Relative Strength Index (Wilder's smoothing)."""
    result: list[Optional[float]] = [None] * len(closes)
    if len(closes) <= period:
        return result

    gains, losses = [], []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))

    # Initial averages
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(closes)):
        if avg_loss == 0:
            result[i] = 100.0
        else:
            rs = avg_gain / avg_loss
            result[i] = 100.0 - (100.0 / (1.0 + rs))
        # Wilder smoothing
        idx = i - period
        avg_gain = (avg_gain * (period - 1) + gains[idx]) / period
        avg_loss = (avg_loss * (period - 1) + losses[idx]) / period

    return result


def macd(
    closes: list[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[list[Optional[float]], list[Optional[float]], list[Optional[float]]]:
    """
    Returns (macd_line, signal_line, histogram).
    """
    ema_fast   = ema(closes, fast)
    ema_slow   = ema(closes, slow)
    macd_line: list[Optional[float]] = []

    for f, s in zip(ema_fast, ema_slow):
        if f is None or s is None:
            macd_line.append(None)
        else:
            macd_line.append(f - s)

    # Signal = EMA of macd_line (non-None values only)
    non_none = [(i, v) for i, v in enumerate(macd_line) if v is not None]
    signal_line: list[Optional[float]] = [None] * len(closes)
    histogram:   list[Optional[float]] = [None] * len(closes)

    if len(non_none) >= signal:
        indices, values = zip(*non_none)
        signal_vals = ema(list(values), signal)
        for local_i, global_i in enumerate(indices):
            if signal_vals[local_i] is not None:
                signal_line[global_i] = signal_vals[local_i]
                ml = macd_line[global_i]
                if ml is not None:
                    histogram[global_i] = ml - signal_vals[local_i]

    return macd_line, signal_line, histogram


def bollinger_bands(
    closes: list[float],
    period: int = 20,
    std_dev: float = 2.0,
) -> tuple[list[Optional[float]], list[Optional[float]], list[Optional[float]]]:
    """Returns (upper, middle, lower)."""
    middle = sma(closes, period)
    upper:  list[Optional[float]] = [None] * len(closes)
    lower:  list[Optional[float]] = [None] * len(closes)

    for i in range(period - 1, len(closes)):
        window = closes[i - period + 1: i + 1]
        mean = middle[i]
        if mean is None:
            continue
        variance = sum((x - mean) ** 2 for x in window) / period
        std = math.sqrt(variance)
        upper[i] = mean + std_dev * std
        lower[i] = mean - std_dev * std

    return upper, middle, lower


def atr(candles: list[Candle], period: int = 14) -> list[Optional[float]]:
    """Average True Range (Wilder's smoothing)."""
    result: list[Optional[float]] = [None] * len(candles)
    if len(candles) < 2:
        return result

    true_ranges: list[float] = []
    for i in range(1, len(candles)):
        c = candles[i]
        prev_close = candles[i - 1].close
        tr = max(
            c.high - c.low,
            abs(c.high - prev_close),
            abs(c.low  - prev_close),
        )
        true_ranges.append(tr)

    if len(true_ranges) < period:
        return result

    # Seed
    avg = sum(true_ranges[:period]) / period
    result[period] = avg
    for i in range(period, len(true_ranges)):
        avg = (avg * (period - 1) + true_ranges[i]) / period
        result[i + 1] = avg

    return result


def volume_sma(candles: list[Candle], period: int = 20) -> list[Optional[float]]:
    volumes = [c.volume for c in candles]
    return sma(volumes, period)


def find_support_resistance(
    candles: list[Candle], lookback: int = 20
) -> tuple[Optional[float], Optional[float]]:
    """
    Identify recent support (swing low) and resistance (swing high).
    Uses the last `lookback` candles.
    """
    if not candles:
        return None, None
    recent = candles[-lookback:]
    support    = min(c.low  for c in recent)
    resistance = max(c.high for c in recent)
    return support, resistance


def determine_trend(
    closes: list[float],
    ema20_vals: list[Optional[float]],
    ema50_vals: list[Optional[float]],
) -> tuple[str, str]:
    """Returns (trend, strength): trend ∈ {uptrend, downtrend, sideways}."""
    if len(closes) < 50:
        return "sideways", "weak"

    last_close = closes[-1]
    e20 = ema20_vals[-1]
    e50 = ema50_vals[-1]

    if e20 is None or e50 is None:
        return "sideways", "weak"

    price_vs_e50 = (last_close - e50) / e50 * 100
    ema_spread   = (e20 - e50) / e50 * 100

    if e20 > e50 and last_close > e20:
        trend = "uptrend"
        strength = "strong" if abs(ema_spread) > 3 else "moderate" if abs(ema_spread) > 1 else "weak"
    elif e20 < e50 and last_close < e20:
        trend = "downtrend"
        strength = "strong" if abs(ema_spread) > 3 else "moderate" if abs(ema_spread) > 1 else "weak"
    else:
        trend = "sideways"
        strength = "weak"

    return trend, strength


# ── Full analysis runner ──────────────────────────────────────

def analyse(candles: list[Candle], symbol: str, timeframe: str) -> IndicatorResult:
    """
    Run all indicators on a candle list.
    Requires at least 50 candles for meaningful results.
    """
    if not candles:
        raise ValueError("No candle data provided")

    closes  = [c.close for c in candles]
    n       = len(candles)

    rsi_vals    = rsi(closes)
    ema20_vals  = ema(closes, 20)
    ema50_vals  = ema(closes, 50)
    sma20_vals  = sma(closes, 20)
    sma50_vals  = sma(closes, 50)
    ml, sl, hl  = macd(closes)
    bb_up, bb_mid, bb_low = bollinger_bands(closes)
    atr_vals    = atr(candles)
    vol_avg     = volume_sma(candles)
    support, resistance = find_support_resistance(candles)
    trend, strength = determine_trend(closes, ema20_vals, ema50_vals)

    def _last(lst: list) -> Optional[float]:
        for v in reversed(lst):
            if v is not None:
                return round(float(v), 8)
        return None

    return IndicatorResult(
        symbol=symbol,
        timeframe=timeframe,
        close_price=round(closes[-1], 8),
        rsi_14=round(float(_last(rsi_vals) or 0), 4),
        macd_line=_last(ml),
        macd_signal=_last(sl),
        macd_histogram=_last(hl),
        ema_20=_last(ema20_vals),
        ema_50=_last(ema50_vals),
        sma_20=_last(sma20_vals),
        sma_50=_last(sma50_vals),
        bb_upper=_last(bb_up),
        bb_middle=_last(bb_mid),
        bb_lower=_last(bb_low),
        atr_14=_last(atr_vals),
        volume_avg_20=_last(vol_avg),
        support_level=round(support, 8) if support else None,
        resistance_level=round(resistance, 8) if resistance else None,
        trend=trend,
        trend_strength=strength,
    )
