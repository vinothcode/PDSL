"""Stage 2: Premium/Discount pricing from the Precision Markets book.

The caller must supply the already-identified impulse start/end and confirm
that the impulse broke structure and confirmed trend continuation. This module
does not discover impulses, swings, or structure breaks.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

Trend = Literal["bullish", "bearish"]
PricingSide = Literal["premium", "equilibrium", "discount"]

@dataclass(frozen=True)
class PricingResult:
    trend: Trend
    impulse_start: float
    impulse_end: float
    midpoint_50: float
    current_price: float
    pricing: PricingSide
    lower_boundary: float
    upper_boundary: float
    explanation: str

@dataclass(frozen=True)
class PricingGate:
    ready: bool
    status: str
    result: Optional[PricingResult]
    explanation: str


def calculate_premium_discount(
    *,
    trend: Trend,
    impulse_start: float,
    impulse_end: float,
    current_price: float,
    structure_break_confirmed: bool,
) -> PricingGate:
    """Calculate the book's 0/50/100 impulse pricing range.

    Bullish: start is the beginning/low of the bullish impulse; end is its
    structure-breaking continuation high.
    Bearish: start is the beginning/high of the bearish impulse; end is its
    structure-breaking continuation low.

    The 50% midpoint divides the range into lower discount and upper premium.
    Equality is equilibrium. No fib levels other than 0/50/100 are used.
    """
    values = (impulse_start, impulse_end, current_price)
    if not all(isinstance(v, (int, float)) for v in values):
        return PricingGate(False, "UNSPECIFIED — DO NOT GUESS", None,
                           "Impulse prices and current price must be numeric.")
    if not all(__import__("math").isfinite(float(v)) for v in values):
        return PricingGate(False, "UNSPECIFIED — DO NOT GUESS", None,
                           "Non-finite prices are not valid inputs.")
    if impulse_start == impulse_end:
        return PricingGate(False, "UNSPECIFIED — DO NOT GUESS", None,
                           "Impulse start and end cannot be equal.")
    if trend == "bullish" and impulse_end <= impulse_start:
        return PricingGate(False, "UNSPECIFIED — DO NOT GUESS", None,
                           "For a bullish impulse, the supplied end must be above its start.")
    if trend == "bearish" and impulse_end >= impulse_start:
        return PricingGate(False, "UNSPECIFIED — DO NOT GUESS", None,
                           "For a bearish impulse, the supplied end must be below its start.")
    if not structure_break_confirmed:
        return PricingGate(False, "NO PRICING RANGE — STRUCTURE BREAK NOT CONFIRMED",
                           None,
                           "The book requires the impulse to break structure and confirm trend continuation.")

    lower = min(float(impulse_start), float(impulse_end))
    upper = max(float(impulse_start), float(impulse_end))
    midpoint = (float(impulse_start) + float(impulse_end)) / 2.0
    if current_price > midpoint:
        side: PricingSide = "premium"
    elif current_price < midpoint:
        side = "discount"
    else:
        side = "equilibrium"

    result = PricingResult(
        trend=trend,
        impulse_start=float(impulse_start),
        impulse_end=float(impulse_end),
        midpoint_50=midpoint,
        current_price=float(current_price),
        pricing=side,
        lower_boundary=lower,
        upper_boundary=upper,
        explanation=(
            f"Price is in {side} relative to the 50% midpoint of the supplied "
            f"{trend} impulse. The impulse endpoints were supplied by the caller."
        ),
    )
    return PricingGate(True, "READY", result, result.explanation)


def book_pricing_context(trend: Trend, pricing: PricingSide) -> str:
    """Return the book's directional pricing note; this is not an entry signal."""
    if trend == "bullish":
        if pricing == "discount":
            return "Book context: bullish 4H impulse is at discount; wait for the book's separate setup/execution conditions."
        if pricing == "premium":
            return "Book context: bullish 4H impulse is at premium; shorts beyond 50% are described as lower probability."
        return "Book context: price is at the 50% equilibrium line."
    if pricing == "premium":
        return "Book context: bearish impulse has returned to premium pricing; the book says not to seek another sell before this return."
    if pricing == "discount":
        return "Book context: bearish impulse is at discount; the book does not define this as a fresh sell location."
    return "Book context: price is at the 50% equilibrium line."
