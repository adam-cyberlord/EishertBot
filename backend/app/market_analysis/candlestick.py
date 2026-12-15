"""
EISHERT BOT — Candlestick Pattern Recognition Engine
Detects 13 patterns from OHLC data with AI-generated context explanations.
The numerical detection is deterministic — the AI only adds the narrative.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.market_analysis.indicators import Candle


@dataclass
class PatternResult:
    pattern_name: str
    pattern_type: str           # bullish | bearish | neutral
    detected: bool
    candle_indices: list[int]   # which candles (0-based from the input slice)
    reliability_pct: int        # historical reliability estimate
    confirmation_required: str  # what confirms the signal
    false_signal_risk: str
    description: str
    candle_data: Optional[list[dict]] = None


# ── Body / shadow helpers ─────────────────────────────────────

def _body(c: Candle) -> float:
    return abs(c.close - c.open)


def _range(c: Candle) -> float:
    return c.high - c.low


def _upper_shadow(c: Candle) -> float:
    return c.high - max(c.open, c.close)


def _lower_shadow(c: Candle) -> float:
    return min(c.open, c.close) - c.low


def _is_bullish(c: Candle) -> bool:
    return c.close > c.open


def _is_bearish(c: Candle) -> bool:
    return c.close < c.open


def _is_doji(c: Candle, threshold: float = 0.05) -> bool:
    r = _range(c)
    return r > 0 and _body(c) / r < threshold


# ── Individual pattern detectors ──────────────────────────────

def detect_doji(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i, c in enumerate(candles):
        if _is_doji(c):
            results.append(PatternResult(
                pattern_name="Doji",
                pattern_type="neutral",
                detected=True,
                candle_indices=[i],
                reliability_pct=55,
                confirmation_required="Follow-up directional candle with volume",
                false_signal_risk="Common in low-volatility or range-bound markets; not reliable alone",
                description=(
                    "Open and close are nearly equal, forming a cross. "
                    "Signals indecision between buyers and sellers. "
                    "Potential reversal — requires confirmation."
                ),
                candle_data=[{"open": c.open, "high": c.high, "low": c.low, "close": c.close}],
            ))
    return results


def detect_hammer(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i, c in enumerate(candles):
        body = _body(c)
        lower = _lower_shadow(c)
        upper = _upper_shadow(c)
        r = _range(c)
        if r == 0:
            continue
        if (
            lower >= 2 * body
            and upper <= 0.1 * r
            and body / r > 0.1
        ):
            results.append(PatternResult(
                pattern_name="Hammer",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i],
                reliability_pct=72,
                confirmation_required="Bullish candle on next session with above-average volume",
                false_signal_risk="Must appear at bottom of a downtrend; isolated occurrence is unreliable",
                description=(
                    "Small body near the top with a long lower shadow. "
                    "Sellers pushed price low but buyers recovered strongly. "
                    "Bullish reversal signal when found after a downtrend."
                ),
                candle_data=[{"open": c.open, "high": c.high, "low": c.low, "close": c.close}],
            ))
    return results


def detect_inverted_hammer(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i, c in enumerate(candles):
        body  = _body(c)
        upper = _upper_shadow(c)
        lower = _lower_shadow(c)
        r     = _range(c)
        if r == 0:
            continue
        if (
            upper >= 2 * body
            and lower <= 0.1 * r
            and body / r > 0.1
        ):
            results.append(PatternResult(
                pattern_name="Inverted Hammer",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i],
                reliability_pct=65,
                confirmation_required="Gap-up open or strong bullish close on next candle",
                false_signal_risk="Requires downtrend context; can appear during bearish continuation",
                description=(
                    "Long upper shadow, small body near the low. "
                    "Buyers attempted to push higher — sellers resisted. "
                    "Potential bullish reversal; needs follow-through."
                ),
                candle_data=[{"open": c.open, "high": c.high, "low": c.low, "close": c.close}],
            ))
    return results


def detect_shooting_star(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i, c in enumerate(candles):
        body  = _body(c)
        upper = _upper_shadow(c)
        lower = _lower_shadow(c)
        r     = _range(c)
        if r == 0:
            continue
        if (
            upper >= 2 * body
            and lower <= 0.15 * r
            and body / r > 0.05
        ):
            results.append(PatternResult(
                pattern_name="Shooting Star",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i],
                reliability_pct=70,
                confirmation_required="Bearish candle on next session, ideally with volume",
                false_signal_risk="Must appear after uptrend; can occur in consolidation with less significance",
                description=(
                    "Small body near the low with a long upper shadow. "
                    "Buyers pushed price higher but sellers rejected the move. "
                    "Bearish reversal signal after an uptrend."
                ),
                candle_data=[{"open": c.open, "high": c.high, "low": c.low, "close": c.close}],
            ))
    return results


def detect_hanging_man(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i, c in enumerate(candles):
        body  = _body(c)
        lower = _lower_shadow(c)
        upper = _upper_shadow(c)
        r     = _range(c)
        if r == 0:
            continue
        # Same shape as Hammer but appears at top of uptrend — context-dependent
        if (
            lower >= 2 * body
            and upper <= 0.1 * r
            and body / r > 0.1
            and i >= 3
            and all(_is_bullish(candles[j]) for j in range(i - 3, i))
        ):
            results.append(PatternResult(
                pattern_name="Hanging Man",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i],
                reliability_pct=68,
                confirmation_required="Bearish close below Hanging Man body on next session",
                false_signal_risk="Shape identical to Hammer — context (preceding uptrend) is essential",
                description=(
                    "Same shape as Hammer but appears after an uptrend. "
                    "Suggests buyers are losing control; sellers forced a large intraday decline. "
                    "Bearish reversal warning."
                ),
                candle_data=[{"open": c.open, "high": c.high, "low": c.low, "close": c.close}],
            ))
    return results


def detect_bullish_engulfing(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(1, len(candles)):
        prev, curr = candles[i - 1], candles[i]
        if (
            _is_bearish(prev)
            and _is_bullish(curr)
            and curr.open < prev.close
            and curr.close > prev.open
        ):
            results.append(PatternResult(
                pattern_name="Bullish Engulfing",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i - 1, i],
                reliability_pct=78,
                confirmation_required="Continuation bullish candle with volume above 20-day average",
                false_signal_risk="Less reliable in choppy or sideways markets; volume confirmation essential",
                description=(
                    "A large bullish candle completely engulfs the previous bearish candle. "
                    "Strong signal that buyers have overwhelmed sellers. "
                    "More reliable at key support levels."
                ),
                candle_data=[
                    {"open": prev.open, "high": prev.high, "low": prev.low, "close": prev.close},
                    {"open": curr.open, "high": curr.high, "low": curr.low, "close": curr.close},
                ],
            ))
    return results


def detect_bearish_engulfing(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(1, len(candles)):
        prev, curr = candles[i - 1], candles[i]
        if (
            _is_bullish(prev)
            and _is_bearish(curr)
            and curr.open > prev.close
            and curr.close < prev.open
        ):
            results.append(PatternResult(
                pattern_name="Bearish Engulfing",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i - 1, i],
                reliability_pct=76,
                confirmation_required="Bearish follow-through with volume on next session",
                false_signal_risk="Potential false signal if momentum is still strong upward",
                description=(
                    "A large bearish candle completely engulfs the previous bullish candle. "
                    "Sellers have decisively taken control. "
                    "More significant at resistance levels."
                ),
                candle_data=[
                    {"open": prev.open, "high": prev.high, "low": prev.low, "close": prev.close},
                    {"open": curr.open, "high": curr.high, "low": curr.low, "close": curr.close},
                ],
            ))
    return results


def detect_morning_star(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(2, len(candles)):
        c1, c2, c3 = candles[i - 2], candles[i - 1], candles[i]
        c1_body = _body(c1)
        c2_body = _body(c2)
        c3_body = _body(c3)
        if (
            _is_bearish(c1) and c1_body > 0.6 * _range(c1)
            and c2_body < 0.3 * c1_body
            and _is_bullish(c3)
            and c3.close > c1.open + (c1.close - c1.open) * 0.5
        ):
            results.append(PatternResult(
                pattern_name="Morning Star",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i - 2, i - 1, i],
                reliability_pct=83,
                confirmation_required="Bullish close above midpoint of first candle",
                false_signal_risk="Gaps between candles strengthen signal; without gaps reliability drops",
                description=(
                    "Three-candle reversal: large bearish candle, small-bodied middle candle, "
                    "large bullish candle. The middle candle shows indecision; "
                    "the third confirms buyers have regained control."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [c1, c2, c3]
                ],
            ))
    return results


def detect_evening_star(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(2, len(candles)):
        c1, c2, c3 = candles[i - 2], candles[i - 1], candles[i]
        c1_body = _body(c1)
        c2_body = _body(c2)
        if (
            _is_bullish(c1) and c1_body > 0.6 * _range(c1)
            and c2_body < 0.3 * c1_body
            and _is_bearish(c3)
            and c3.close < c1.close - (c1.close - c1.open) * 0.5
        ):
            results.append(PatternResult(
                pattern_name="Evening Star",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i - 2, i - 1, i],
                reliability_pct=80,
                confirmation_required="Bearish close below midpoint of first candle",
                false_signal_risk="Similar to Morning Star — gaps significantly increase reliability",
                description=(
                    "Three-candle topping reversal: large bullish candle, small middle candle, "
                    "large bearish candle. Signals exhaustion of the uptrend."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [c1, c2, c3]
                ],
            ))
    return results


def detect_three_white_soldiers(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(2, len(candles)):
        c1, c2, c3 = candles[i - 2], candles[i - 1], candles[i]
        if (
            all(_is_bullish(c) for c in [c1, c2, c3])
            and c2.open > c1.open and c2.open < c1.close
            and c3.open > c2.open and c3.open < c2.close
            and c2.close > c1.close
            and c3.close > c2.close
            and _body(c1) > 0.5 * _range(c1)
            and _body(c2) > 0.5 * _range(c2)
            and _body(c3) > 0.5 * _range(c3)
        ):
            results.append(PatternResult(
                pattern_name="Three White Soldiers",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i - 2, i - 1, i],
                reliability_pct=85,
                confirmation_required="Continuation on next session; watch for exhaustion after strong move",
                false_signal_risk="After extended run, can signal overbought conditions; monitor RSI",
                description=(
                    "Three consecutive long bullish candles, each opening within the prior body "
                    "and closing at new highs. Very strong bullish momentum signal."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [c1, c2, c3]
                ],
            ))
    return results


def detect_three_black_crows(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(2, len(candles)):
        c1, c2, c3 = candles[i - 2], candles[i - 1], candles[i]
        if (
            all(_is_bearish(c) for c in [c1, c2, c3])
            and c2.open < c1.open and c2.open > c1.close
            and c3.open < c2.open and c3.open > c2.close
            and c2.close < c1.close
            and c3.close < c2.close
            and _body(c1) > 0.5 * _range(c1)
            and _body(c2) > 0.5 * _range(c2)
            and _body(c3) > 0.5 * _range(c3)
        ):
            results.append(PatternResult(
                pattern_name="Three Black Crows",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i - 2, i - 1, i],
                reliability_pct=82,
                confirmation_required="Bearish continuation; check support levels for potential bounce",
                false_signal_risk="Can be oversold after three large moves; watch for reversal signals",
                description=(
                    "Three consecutive long bearish candles, each opening within the prior body "
                    "and closing at new lows. Sustained selling pressure."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [c1, c2, c3]
                ],
            ))
    return results


def detect_piercing_pattern(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(1, len(candles)):
        prev, curr = candles[i - 1], candles[i]
        midpoint = (prev.open + prev.close) / 2
        if (
            _is_bearish(prev)
            and _is_bullish(curr)
            and curr.open < prev.low
            and curr.close > midpoint
            and curr.close < prev.open
        ):
            results.append(PatternResult(
                pattern_name="Piercing Pattern",
                pattern_type="bullish",
                detected=True,
                candle_indices=[i - 1, i],
                reliability_pct=70,
                confirmation_required="Bullish follow-through above piercing candle close",
                false_signal_risk="Weaker than Bullish Engulfing; partial reversal only",
                description=(
                    "Bearish candle followed by bullish candle that opens below prior low "
                    "and closes above midpoint of prior bearish candle. "
                    "Partial reversal signal."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [prev, curr]
                ],
            ))
    return results


def detect_dark_cloud_cover(candles: list[Candle]) -> list[PatternResult]:
    results = []
    for i in range(1, len(candles)):
        prev, curr = candles[i - 1], candles[i]
        midpoint = (prev.open + prev.close) / 2
        if (
            _is_bullish(prev)
            and _is_bearish(curr)
            and curr.open > prev.high
            and curr.close < midpoint
            and curr.close > prev.open
        ):
            results.append(PatternResult(
                pattern_name="Dark Cloud Cover",
                pattern_type="bearish",
                detected=True,
                candle_indices=[i - 1, i],
                reliability_pct=71,
                confirmation_required="Bearish close below dark cloud low on next session",
                false_signal_risk="Requires uptrend context; more reliable near resistance",
                description=(
                    "Bullish candle followed by bearish candle that opens above prior high "
                    "and closes below midpoint of prior bullish candle. Bearish reversal warning."
                ),
                candle_data=[
                    {"open": c.open, "high": c.high, "low": c.low, "close": c.close}
                    for c in [prev, curr]
                ],
            ))
    return results


# ── Main detector ─────────────────────────────────────────────

ALL_DETECTORS = [
    detect_doji,
    detect_hammer,
    detect_inverted_hammer,
    detect_shooting_star,
    detect_hanging_man,
    detect_bullish_engulfing,
    detect_bearish_engulfing,
    detect_morning_star,
    detect_evening_star,
    detect_three_white_soldiers,
    detect_three_black_crows,
    detect_piercing_pattern,
    detect_dark_cloud_cover,
]


def detect_all_patterns(
    candles: list[Candle],
    symbol: str,
    timeframe: str,
    lookback: int = 30,
) -> list[dict]:
    """
    Run all 13 pattern detectors on the last `lookback` candles.
    Returns a list of serialisable dicts.
    """
    if len(candles) < 3:
        return []

    window = candles[-lookback:]
    detected: list[dict] = []

    for detector in ALL_DETECTORS:
        try:
            patterns = detector(window)
            for p in patterns:
                # Only report patterns from the most recent candles
                if p.candle_indices and max(p.candle_indices) >= len(window) - 5:
                    detected.append({
                        "symbol": symbol,
                        "timeframe": timeframe,
                        "pattern_name": p.pattern_name,
                        "pattern_type": p.pattern_type,
                        "reliability_pct": p.reliability_pct,
                        "confirmation_required": p.confirmation_required,
                        "false_signal_risk": p.false_signal_risk,
                        "description": p.description,
                        "candle_data": p.candle_data,
                        "candle_indices": p.candle_indices,
                    })
        except Exception:
            continue

    return detected
