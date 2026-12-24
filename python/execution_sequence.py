"""Stage 7: fail-closed 4H -> 15M -> 1M execution sequence.

The book's worked example is bullish. This module validates explicitly
identified chart facts in that order; it does not detect candles, POIs,
CHoCH, flips, sessions, or targets from raw market data.
"""
from dataclasses import dataclass
from typing import Optional, Literal

@dataclass(frozen=True)
class ExecutionPlan:
    status: str
    next_step: str
    can_execute: bool
    target_type: Optional[str]
    target_price: Optional[float]
    completed_steps: tuple[str, ...]
    missing_steps: tuple[str, ...]
    explanation: str


def evaluate_bullish_execution_sequence(
    *,
    four_h_trend_bullish: bool,
    four_h_price_in_discount: bool,
    four_h_demand_poi_identified: bool,
    price_tapped_four_h_demand: bool,
    fifteen_m_price_in_discount: bool,
    fifteen_m_choch_completed_at_four_h_demand: bool,
    fifteen_m_demand_causing_choch_identified: bool,
    one_m_choch_completed: bool,
    one_m_flip_confirmed: bool,
    weak_fifteen_m_high_identified: bool,
    weak_fifteen_m_high_price: Optional[float] = None,
    london_or_new_york_killzone_confirmed: Optional[bool] = None,
) -> ExecutionPlan:
    """Validate the book's bullish example in its stated sequence.

    The kill-zone is recorded as context, not made a hard gate: the book's
    example occurs in London Killzone, but does not state that every valid
    execution must occur only in a kill-zone.
    """
    checks = [
        ("4H bullish trend", four_h_trend_bullish),
        ("4H price in discount", four_h_price_in_discount),
        ("4H demand POI identified", four_h_demand_poi_identified),
        ("Price tapped 4H demand", price_tapped_four_h_demand),
        ("15M price in discount", fifteen_m_price_in_discount),
        ("15M CHoCH completed at 4H demand", fifteen_m_choch_completed_at_four_h_demand),
        ("15M demand causing CHoCH identified", fifteen_m_demand_causing_choch_identified),
        ("1M CHoCH completed", one_m_choch_completed),
        ("1M flip confirmed", one_m_flip_confirmed),
        ("Weak 15M high identified as target", weak_fifteen_m_high_identified),
    ]
    completed = tuple(label for label, ok in checks if ok)
    missing = tuple(label for label, ok in checks if not ok)

    if missing:
        first_missing = missing[0]
        return ExecutionPlan(
            status="NO TRADE — SEQUENCE INCOMPLETE",
            next_step=first_missing,
            can_execute=False,
            target_type=None,
            target_price=None,
            completed_steps=completed,
            missing_steps=missing,
            explanation="The book's bullish execution sequence is incomplete. Wait for the missing condition; do not skip steps or force an entry."
        )

    if weak_fifteen_m_high_price is None:
        return ExecutionPlan(
            status="NO TRADE — TARGET PRICE NOT PROVIDED",
            next_step="Record the identified weak 15M high price",
            can_execute=False,
            target_type="weak_15M_high",
            target_price=None,
            completed_steps=completed,
            missing_steps=("Weak 15M high price",),
            explanation="A weak 15M high is identified, but its actual price is required to record the target."
        )

    kz_note = (
        "Kill-zone context confirmed."
        if london_or_new_york_killzone_confirmed is True
        else "Kill-zone context not confirmed or not supplied; the book's worked example uses London Killzone, but does not state it as a universal mandatory gate."
    )
    return ExecutionPlan(
        status="SEQUENCE COMPLETE — EXECUTION CONDITIONS RECORDED",
        next_step="Execution may be considered under the book's plan and risk-management rules",
        can_execute=True,
        target_type="weak_15M_high",
        target_price=float(weak_fifteen_m_high_price),
        completed_steps=completed,
        missing_steps=(),
        explanation="All stated components of the book's bullish example have been confirmed. This validates the sequence only; it does not place an order or calculate position size. " + kz_note
    )
