"""Stage 5: Protected and Targeted Highs/Lows — book-derived primitives.

Swing identity and the sequence of successive highs/lows must be supplied by
the caller. The book does not specify a mechanical pivot-discovery algorithm.
"""
from dataclasses import dataclass
from typing import Literal, Optional

SwingKind = Literal["high", "low"]
SwingStatus = Literal["protected", "targeted", "unclassified"]
BreakMethod = Literal["body_close", "wick"]

@dataclass(frozen=True)
class SwingClassification:
    kind: SwingKind
    price: float
    status: SwingStatus
    reason: str

@dataclass(frozen=True)
class SwingBreak:
    broken: bool
    method: Optional[BreakMethod]
    timeframe: str
    level: float
    direction: Literal["above", "below"]
    explanation: str

def classify_low(*, price: float, made_new_high: bool,
                 preceding_highs_consistently_advanced: bool = False,
                 latest_high_failed_to_advance: bool = False) -> SwingClassification:
    if made_new_high:
        return SwingClassification("low", float(price), "protected", "This low produced a new high; the book classifies it as strong/protected.")
    if preceding_highs_consistently_advanced and latest_high_failed_to_advance:
        return SwingClassification("low", float(price), "targeted", "After successive new highs, the next high failed to advance; this low becomes weak/targeted.")
    return SwingClassification("low", float(price), "unclassified", "The required sequence is not fully confirmed; no classification is inferred.")

def classify_high(*, price: float, made_new_low: bool,
                  preceding_lows_consistently_declined: bool = False,
                  latest_low_failed_to_decline: bool = False) -> SwingClassification:
    if made_new_low:
        return SwingClassification("high", float(price), "protected", "This high produced a new low; the book classifies it as strong/protected.")
    if preceding_lows_consistently_declined and latest_low_failed_to_decline:
        return SwingClassification("high", float(price), "targeted", "After successive new lows, the next low failed to decline; this high becomes weak/targeted.")
    return SwingClassification("high", float(price), "unclassified", "The required sequence is not fully confirmed; no classification is inferred.")

def _break_method(timeframe: str) -> Optional[BreakMethod]:
    tf = timeframe.strip().upper().replace(" ", "")
    if tf in {"D1", "H4", "H1", "M30", "M15"}:
        return "body_close"
    if tf == "M1" or tf.startswith("S"):
        return "wick"
    return None

def evaluate_protected_swing_break(*, swing: SwingClassification, timeframe: str,
                                   candle_open: float, candle_high: float,
                                   candle_low: float, candle_close: float) -> SwingBreak:
    method = _break_method(timeframe)
    direction = "below" if swing.kind == "low" else "above"
    if swing.status != "protected":
        return SwingBreak(False, method, timeframe, swing.price, direction, "Only a protected/strong swing is evaluated as the protected point.")
    if method is None:
        return SwingBreak(False, None, timeframe, swing.price, direction, "UNSPECIFIED — DO NOT GUESS: the book does not define the break method for this timeframe.")
    if method == "body_close":
        broken = candle_close < swing.price if swing.kind == "low" else candle_close > swing.price
        explanation = "Protected swing broken by candle-body close." if broken else "No body-close break; a wick-only excursion does not break this protected swing on 15M or above."
    else:
        broken = candle_low < swing.price if swing.kind == "low" else candle_high > swing.price
        explanation = "Protected swing broken by wick." if broken else "No wick break of the protected swing."
    return SwingBreak(bool(broken), method, timeframe, float(swing.price), direction, explanation)

def profit_target_note(swing: SwingClassification) -> str:
    if swing.status == "targeted":
        return "Book context: weak/targeted swing is a potential profit-taking location."
    if swing.status == "protected":
        return "Book context: strong/protected swing is a point from which orders are taken, not the weak-point profit target."
    return "Swing is unclassified; no target or order-taking inference is made."
