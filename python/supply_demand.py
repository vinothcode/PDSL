"""Stage 3: source-faithful Supply, Demand and POI selection.

The book does not specify a mechanical momentum, swing, or structure-discovery
algorithm. Those confirmations are explicit inputs; this module only draws the
zone from the supplied candle immediately before the supplied momentum candle.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

Direction = Literal["demand", "supply"]
POIQuality = Literal["best_book_criteria", "other_qualified_zone", "not_qualified"]


@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float

    def validate(self) -> Optional[str]:
        values = (self.open, self.high, self.low, self.close)
        if any(not isinstance(v, (int, float)) for v in values):
            return "Candle prices must be numeric."
        if not all(__import__("math").isfinite(float(v)) for v in values):
            return "Candle prices must be finite."
        if self.high < max(self.open, self.close, self.low):
            return "Candle high is inconsistent with its OHLC values."
        if self.low > min(self.open, self.close, self.high):
            return "Candle low is inconsistent with its OHLC values."
        return None


@dataclass(frozen=True)
class POIResult:
    direction: Direction
    zone_low: float
    zone_high: float
    source_candle: Candle
    boundary_method: str
    momentum_confirmed: bool
    creates_new_structure: bool
    inducement_intact: bool
    unmitigated: Optional[bool]
    quality: POIQuality
    qualified: bool
    explanation: str


@dataclass(frozen=True)
class POIGate:
    ready: bool
    status: str
    result: Optional[POIResult]
    explanation: str


def build_supply_demand_poi(
    *,
    direction: Direction,
    candle_before_momentum: Candle,
    momentum_confirmed: bool,
    creates_new_structure: bool,
    inducement_intact: bool,
    unmitigated: Optional[bool] = None,
    use_wick_only: bool = False,
) -> POIGate:
    """Draw a book-defined zone from the candle immediately before momentum.

    Demand standard boundaries: top of candle body down to candle low.
    Supply standard boundaries: candle high down to bottom of candle body.

    Page 27 allows using only the relevant wick when that wick is larger than
    the body. Because the book gives no numeric comparison procedure, the
    caller must explicitly select use_wick_only=True; no automatic wick/body
    threshold is invented.

    A zone requires momentum. A POI meeting both 'creates new structure' and
    'inducement intact' is labelled best by the book's stated selection criteria.
    Unmitigated state is recorded but not inferred from price history here.
    """
    err = candle_before_momentum.validate()
    if err:
        return POIGate(False, "INVALID_CANDLE", None, err)

    c = candle_before_momentum
    body_top = max(c.open, c.close)
    body_bottom = min(c.open, c.close)

    if direction == "demand" and not c.close < c.open:
        return POIGate(False, "INVALID_SOURCE_CANDLE", None,
                       "Demand must be drawn from the last down candle before bullish momentum.")
    if direction == "supply" and not c.close > c.open:
        return POIGate(False, "INVALID_SOURCE_CANDLE", None,
                       "Supply must be drawn from the last up candle before bearish momentum.")

    if direction == "demand":
        zone_low, zone_high = c.low, body_top
        if use_wick_only:
            zone_low, zone_high = c.low, body_bottom
    else:
        zone_low, zone_high = body_bottom, c.high
        if use_wick_only:
            zone_low, zone_high = body_top, c.high

    if zone_low >= zone_high:
        return POIGate(False, "INVALID_ZONE", None,
                       "The supplied candle produces a zero-width or inverted zone.")

    if not momentum_confirmed:
        return POIGate(False, "MOMENTUM_NOT_CONFIRMED", None,
                       "The book requires momentum for a supply/demand zone to qualify.")

    best = bool(creates_new_structure and inducement_intact)
    quality: POIQuality = "best_book_criteria" if best else "other_qualified_zone"
    method = "wick_only" if use_wick_only else "body_to_wick"
    explanation = (
        "Qualified source-based zone from the candle immediately before momentum. "
        + ("Meets the book's stated best-POI criteria: creates new structure and inducement remains intact."
           if best else
           "Does not meet both stated best-POI criteria; do not label it a best POI.")
    )
    result = POIResult(
        direction=direction,
        zone_low=float(zone_low),
        zone_high=float(zone_high),
        source_candle=c,
        boundary_method=method,
        momentum_confirmed=True,
        creates_new_structure=bool(creates_new_structure),
        inducement_intact=bool(inducement_intact),
        unmitigated=unmitigated,
        quality=quality,
        qualified=True,
        explanation=explanation,
    )
    return POIGate(True, "QUALIFIED_ZONE", result, explanation)


def is_book_preferred_poi(result: POIResult) -> bool:
    """True only when both book-stated best-POI properties are explicitly met."""
    return (
        result.qualified
        and result.creates_new_structure
        and result.inducement_intact
    )
