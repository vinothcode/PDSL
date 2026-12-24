"""Stage 1: source-faithful market-structure primitives.

Only explicit rules from the Precision Markets book are encoded here.
Swing-point discovery and the exact two-high/two-low trend pattern are NOT
automated because the book does not specify a mechanical algorithm for them.
Callers must supply marked swing levels and a confirmed trend state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional, Sequence

Direction = Literal["bullish", "bearish"]
Timeframe = Literal["D1", "H4", "M15", "M1", "S"]

@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float

@dataclass(frozen=True)
class BreakResult:
    broken: bool
    direction: Optional[Direction]
    method: str
    level: float
    explanation: str

@dataclass(frozen=True)
class StructureContext:
    timeframe: Timeframe
    confirmed_trend: Optional[Direction]
    protected_high: Optional[float] = None
    protected_low: Optional[float] = None
    source_note: str = "Swing levels/trend confirmation must be supplied from book-based chart analysis."

def detect_structure_break(candle: Candle, level: float, direction: Direction,
                           timeframe: Timeframe) -> BreakResult:
    """Check a break using the book's timeframe-specific rule.

    D1/H4/M15: candle body close must break the level; wick alone is insufficient.
    M1/seconds: wick break counts.
    """
    if timeframe in ("M1", "S"):
        broken = candle.high > level if direction == "bullish" else candle.low < level
        method = "wick"
        detail = "1M/seconds wick break rule"
    else:
        broken = candle.close > level if direction == "bullish" else candle.close < level
        method = "body_close"
        detail = "higher-timeframe candle-body-close rule"
    return BreakResult(
        broken=broken,
        direction=direction if broken else None,
        method=method,
        level=level,
        explanation=f"{'Break confirmed' if broken else 'No break'} by {detail}; wick-only HTF breaks do not qualify."
    )

def resolve_expectational_orderflow(contexts: Sequence[StructureContext]) -> Optional[StructureContext]:
    """Return the highest-priority available book context: D1 > H4 > M15.

    This resolves which timeframe's supplied context takes precedence; it does
    not calculate trend or discover swings.
    """
    priority = {"D1": 0, "H4": 1, "M15": 2}
    eligible = [c for c in contexts if c.timeframe in priority and c.confirmed_trend is not None]
    if not eligible:
        return None
    return min(eligible, key=lambda c: priority[c.timeframe])

def apply_htf_break_to_trend(current_trend: Optional[Direction], candle: Candle,
                             protected_level: Optional[float], timeframe: Timeframe) -> Optional[Direction]:
    """Keep confirmed trend until a qualifying body-close break.

    A bullish trend is invalidated by a bearish body-close break of its protected
    low; a bearish trend is invalidated by a bullish body-close break of its
    protected high. If no protected level is supplied, no trend change is inferred.
    M1/seconds wick breaks are deliberately not allowed to change HTF trend.
    """
    if current_trend is None or protected_level is None:
        return current_trend
    if timeframe in ("M1", "S"):
        return current_trend
    opposite: Direction = "bearish" if current_trend == "bullish" else "bullish"
    result = detect_structure_break(candle, protected_level, opposite, timeframe)
    return opposite if result.broken else current_trend

def trend_confirmation_from_marked_swings(*, two_highs_confirmed: bool = False,
                                          two_lows_confirmed: bool = False) -> Optional[Direction]:
    """Accept an explicitly chart-confirmed book condition; never infer pivots.

    The book describes trend confirmation after two highs or two lows, but does
    not define an algorithm for identifying those highs/lows or resolving
    conflicting/ambiguous sequences. Caller must mark the applicable condition.
    """
    if two_highs_confirmed and two_lows_confirmed:
        return None
    if two_highs_confirmed:
        return "bullish"
    if two_lows_confirmed:
        return "bearish"
    return None
