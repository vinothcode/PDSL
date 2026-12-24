"""Stage 4: book-based liquidity and inducement primitives.

Equal-level tolerance, swing discovery, wick/close sweep convention, and
inducement discovery are not specified mechanically by the book. Supply
those chart facts explicitly; this module does not guess them.
"""
from dataclasses import dataclass
from typing import Literal, Optional, Sequence

LiquiditySide = Literal["buyside", "sellside"]
InducementState = Literal["intact", "swept_without_poi_touch", "not_present", "uncertain"]

@dataclass(frozen=True)
class EqualLiquidity:
    side: LiquiditySide
    level: float
    member_prices: tuple[float, ...]
    manually_grouped: bool = False

@dataclass(frozen=True)
class SweepResult:
    side: LiquiditySide
    level: float
    sweep_price: float
    swept: bool
    opposite_impulse_confirmed: bool
    sweep_count_in_range: Optional[int]
    stronger_orderblock_confluence: bool
    explanation: str

@dataclass(frozen=True)
class InducementResult:
    state: InducementState
    poi_direction: Literal["demand", "supply"]
    liquidity_level: Optional[float]
    poi_low: float
    poi_high: float
    inducement_preceded_poi: bool
    inducement_swept: bool
    new_extreme_created: bool
    poi_touched_before_new_extreme: Optional[bool]
    poi_strength_note: str
    explanation: str

def mark_equal_liquidity(*, side: LiquiditySide, level: float,
                         member_prices: Sequence[float],
                         manually_grouped: bool = False) -> EqualLiquidity:
    """Record equal highs/lows. Approximate equality needs explicit manual grouping."""
    if len(member_prices) < 2:
        raise ValueError("At least two explicitly identified highs/lows are required.")
    if not all(isinstance(p, (int, float)) for p in member_prices) or not isinstance(level, (int, float)):
        raise ValueError("Liquidity prices must be numeric.")
    if manually_grouped:
        return EqualLiquidity(side, float(level), tuple(float(p) for p in member_prices), True)
    if any(float(p) != float(level) for p in member_prices):
        raise ValueError("Prices are not exactly equal. Manually group visual equal highs/lows; the book gives no numeric tolerance.")
    return EqualLiquidity(side, float(level), tuple(float(p) for p in member_prices), False)

def evaluate_liquidity_sweep(*, liquidity: EqualLiquidity, observed_sweep_price: float,
                             opposite_impulse_confirmed: bool,
                             sweep_count_in_range: Optional[int] = None) -> SweepResult:
    """Use caller-supplied observed extreme; book does not specify wick vs close."""
    if not isinstance(observed_sweep_price, (int, float)):
        raise ValueError("Observed sweep price must be numeric.")
    if sweep_count_in_range is not None and sweep_count_in_range < 0:
        raise ValueError("Sweep count cannot be negative.")
    swept = observed_sweep_price > liquidity.level if liquidity.side == "buyside" else observed_sweep_price < liquidity.level
    confluence = bool(swept and opposite_impulse_confirmed)
    note = ("Liquidity sweep plus opposite-direction impulse is a potential confluence only when with trend and supported by other confluences."
            if confluence else "No complete sweep-plus-opposite-impulse confluence is confirmed; this is not an entry signal.")
    return SweepResult(liquidity.side, float(liquidity.level), float(observed_sweep_price),
                       bool(swept), bool(opposite_impulse_confirmed), sweep_count_in_range,
                       confluence, note)

def assess_inducement(*, poi_direction: Literal["demand", "supply"],
                      poi_low: float, poi_high: float, liquidity_level: Optional[float],
                      inducement_preceded_poi: bool, inducement_swept: bool,
                      new_extreme_created: bool,
                      poi_touched_before_new_extreme: Optional[bool]) -> InducementResult:
    """Assess the book's intact/swept inducement sequence using explicit chart facts."""
    if poi_low >= poi_high:
        raise ValueError("POI low must be below POI high.")
    if not inducement_preceded_poi:
        state = "not_present"
        note = "No preceding inducement confirmed; the book describes aggressive impulses without inducement as lower probability."
    elif not inducement_swept:
        state = "intact"
        note = "Inducement remains intact; the book says this increases the POI's chance of holding."
    elif new_extreme_created and poi_touched_before_new_extreme is False:
        state = "swept_without_poi_touch"
        note = "Inducement was swept and a new extreme formed without touching the POI; the book says its chance of holding is much lower."
    else:
        state = "uncertain"
        note = "The book's weakening sequence is not fully confirmed; do not guess the inducement state."
    return InducementResult(state, poi_direction, None if liquidity_level is None else float(liquidity_level),
        float(poi_low), float(poi_high), bool(inducement_preceded_poi), bool(inducement_swept),
        bool(new_extreme_created), poi_touched_before_new_extreme, note, note)

def range_expansion_note(sweep_count: Optional[int]) -> str:
    if sweep_count is None:
        return "Sweep count not supplied."
    if 2 <= sweep_count <= 4:
        return "Within the book's illustrated 2–4 liquidity-sweep range-expansion observation; not a prediction or standalone trade signal."
    return "Outside the book's stated 2–4 example range, or no sweeps recorded; no inference is made."
