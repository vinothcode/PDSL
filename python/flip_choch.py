"""Stage 6: Flip Zones and CHoCH — source-faithful assessment primitives.

This module distinguishes a flip from CHoCH. It accepts explicitly identified
chart events and does not discover flips, sweeps, structure changes, or POIs
from raw candles because the book supplies no mechanical algorithms.
"""
from dataclasses import dataclass
from typing import Literal, Optional

FlipType = Literal["S2D", "D2S"]
TrendRelation = Literal["pro_trend", "counter_trend", "unknown"]

@dataclass(frozen=True)
class FlipAssessment:
    flip_type: FlipType
    trend_relation: TrendRelation
    followed_departure_from_poi: bool
    liquidity_swept_as_part_of_flip: bool
    valid_as_standalone_entry: bool
    usable_as_continuation_context: bool
    status: str
    explanation: str

@dataclass(frozen=True)
class CHoCHAssessment:
    direction: Literal["bullish", "bearish"]
    liquidity_swept: bool
    opposite_direction_movement: bool
    htf_poi_present: bool
    htf_poi_timeframe: Optional[str]
    htf_poi_timeframe_qualifies: bool
    trend_relation: TrendRelation
    valid_book_conditions: bool
    status: str
    explanation: str


def assess_flip(*, flip_type: FlipType, trend_relation: TrendRelation,
                followed_departure_from_poi: bool,
                liquidity_swept_as_part_of_flip: bool = False) -> FlipAssessment:
    """A flip can be continuation; by itself it is never an entry signal."""
    if liquidity_swept_as_part_of_flip:
        # The book distinguishes flip from CHoCH by the absence of a sweep.
        explanation = ("The supplied event includes a liquidity sweep, so it does not match "
                       "the book's described flip-only distinction. Assess it separately as a possible CHoCH.")
        return FlipAssessment(flip_type, trend_relation, followed_departure_from_poi,
                              True, False, False, "NOT_A_FLIP_ONLY_EVENT", explanation)
    if trend_relation == "pro_trend" and followed_departure_from_poi:
        status = "CONTINUATION_CONTEXT"
        explanation = ("Flip may be used as a pro-trend continuation context after price has left a POI. "
                       "A flip alone is not enough to enter.")
        usable = True
    elif trend_relation == "counter_trend":
        status = "CHoCH_AND_HTF_POI_REQUIRED"
        explanation = ("A countertrend flip alone is insufficient. The book requires CHoCH paired with a higher-timeframe POI.")
        usable = False
    else:
        status = "INSUFFICIENT_CONTEXT"
        explanation = ("Trend relation or POI departure is not established. No trade inference is made.")
        usable = False
    return FlipAssessment(flip_type, trend_relation, followed_departure_from_poi,
                          False, False, usable, status, explanation)


def _is_15m_or_higher(timeframe: Optional[str]) -> bool:
    if timeframe is None:
        return False
    tf = timeframe.strip().upper().replace(" ", "")
    ranks = {"M15": 15, "M30": 30, "H1": 60, "H4": 240, "D1": 1440, "W1": 10080, "MN1": 43200}
    return tf in ranks and ranks[tf] >= 15


def assess_choch(*, direction: Literal["bullish", "bearish"],
                 liquidity_swept: bool,
                 opposite_direction_movement: bool,
                 htf_poi_present: bool,
                 htf_poi_timeframe: Optional[str],
                 trend_relation: TrendRelation) -> CHoCHAssessment:
    """CHoCH requires sweep, opposite movement, and a 15M-or-higher POI."""
    timeframe_qualifies = bool(htf_poi_present and _is_15m_or_higher(htf_poi_timeframe))
    valid = bool(liquidity_swept and opposite_direction_movement and timeframe_qualifies)
    if not liquidity_swept:
        status = "LIQUIDITY_SWEEP_MISSING"
        explanation = "The book distinguishes CHoCH from a flip because CHoCH sweeps liquidity."
    elif not opposite_direction_movement:
        status = "OPPOSITE_MOVEMENT_MISSING"
        explanation = "A liquidity sweep without opposite-direction movement does not meet the book's CHoCH description."
    elif not timeframe_qualifies:
        status = "HTF_POI_REQUIRED"
        explanation = "CHoCH must be paired with a higher-timeframe POI on 15M or above."
    elif trend_relation == "counter_trend":
        status = "COUNTERTREND_CHoCH_WITH_HTF_POI"
        explanation = "The book's countertrend condition is met at the stated component level: CHoCH plus a 15M-or-higher POI. This is not an entry signal."
    else:
        status = "CHOCH_COMPONENTS_CONFIRMED"
        explanation = "Sweep, opposite-direction movement and 15M-or-higher POI are recorded. This is not by itself an entry signal."
    return CHoCHAssessment(direction, bool(liquidity_swept),
        bool(opposite_direction_movement), bool(htf_poi_present), htf_poi_timeframe,
        timeframe_qualifies, trend_relation, valid, status, explanation)
