"""Stage 8: book-specific trade management and annotated backtest replay.

No candle-pattern or market-event detection is performed here. All chart facts
and backtest outcomes must be supplied from the user's reviewed chart history.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class ManagementDecision:
    status: str
    action: str
    close_fraction_of_original: float
    move_stop_to_entry: bool
    explanation: str

def management_rule_for_trade(*, instrument: str, stop_loss_pips: float) -> ManagementDecision:
    """Apply only the book's stated EURUSD cases."""
    if instrument.strip().upper() not in {"EURUSD", "EUR/USD"}:
        return ManagementDecision("UNSPECIFIED — DO NOT GUESS", "No automatic management rule", 0.0, False,
            "The 2.5-pip examples are stated for EURUSD. The book does not authorize applying them to other instruments.")
    if stop_loss_pips < 2.5:
        return ManagementDecision("RULE_SELECTED", "At 4R close 20% of original position; leave remaining 80% and stop open", 0.20, False,
            "EURUSD stop below 2.5 pips: the book's example takes 20% at 4R.")
    if stop_loss_pips > 2.5:
        return ManagementDecision("RULE_SELECTED", "Move stop to entry when the first opposing 1M supply/demand is broken", 0.0, True,
            "EURUSD stop above 2.5 pips: the book specifies breakeven at the first opposing 1M supply/demand break.")
    return ManagementDecision("UNSPECIFIED — DO NOT GUESS", "Manual review required", 0.0, False,
        "The book does not specify management for a stop loss of exactly 2.5 pips.")

def apply_management_event(*, instrument: str, stop_loss_pips: float, achieved_r: float = 0.0,
                           first_opposing_1m_zone_broken: bool = False,
                           high_impact_news_approaching: bool = False,
                           already_partialled_or_at_breakeven: bool = False) -> ManagementDecision:
    """Evaluate one observed event; event detection is external/manual."""
    rule = management_rule_for_trade(instrument=instrument, stop_loss_pips=stop_loss_pips)
    if rule.status != "RULE_SELECTED":
        return rule
    if high_impact_news_approaching and not already_partialled_or_at_breakeven:
        return ManagementDecision("RISK_REDUCTION_REQUIRED", "Before high-impact news, take partials OR move stop to breakeven; trader must choose",
            0.0, False, "The book advises risk off before high-impact news but does not prescribe which of the two actions to choose.")
    if stop_loss_pips < 2.5 and achieved_r >= 4.0:
        return ManagementDecision("MANAGEMENT_TRIGGERED", "Close 20% of original position; leave 80% running with stop open",
            0.20, False, "The EURUSD below-2.5-pip case has reached 4R.")
    if stop_loss_pips > 2.5 and first_opposing_1m_zone_broken:
        return ManagementDecision("MANAGEMENT_TRIGGERED", "Move stop loss to entry",
            0.0, True, "The first opposing 1M supply/demand has been reported broken.")
    return ManagementDecision("WAIT", "Keep following the selected book management plan", 0.0, False,
        "The specified management trigger has not yet been reported.")

def spread_handling_instruction(*, side: str, spread_pips: float) -> str:
    """Return source-faithful instruction without inventing a numeric buffer."""
    s = side.strip().lower()
    if s not in {"buy", "sell"}:
        raise ValueError("side must be 'buy' or 'sell'")
    if spread_pips < 0:
        raise ValueError("spread_pips cannot be negative")
    if s == "sell":
        return "Account for spread by adding the spread difference to the stop loss."
    return "Account for spread by front-running the buy entry slightly; the book gives no numeric offset."

def replay_annotated_backtest(records):
    """Replay user-annotated trades; never infer entries/exits from raw candles.

    Each record requires instrument, stop_loss_pips, achieved_r,
    first_opposing_1m_zone_broken, and sequence_complete. The supplied
    achieved_r is an observed/backtest annotation, not calculated here.
    """
    results = []
    for index, trade in enumerate(records, start=1):
        required = {"instrument", "stop_loss_pips", "achieved_r",
                    "first_opposing_1m_zone_broken", "sequence_complete"}
        missing = sorted(required - set(trade))
        if missing:
            results.append({"trade_number": index, "status": "INVALID_RECORD",
                            "missing_fields": missing, "decision": "NO TRADE"})
            continue
        if not bool(trade["sequence_complete"]):
            results.append({"trade_number": index, "status": "SEQUENCE_INCOMPLETE",
                            "decision": "NO TRADE"})
            continue
        decision = apply_management_event(
            instrument=str(trade["instrument"]),
            stop_loss_pips=float(trade["stop_loss_pips"]),
            achieved_r=float(trade["achieved_r"]),
            first_opposing_1m_zone_broken=bool(trade["first_opposing_1m_zone_broken"]),
            high_impact_news_approaching=bool(trade.get("high_impact_news_approaching", False)),
            already_partialled_or_at_breakeven=bool(trade.get("already_partialled_or_at_breakeven", False)))
        results.append({"trade_number": index, "status": decision.status,
                        "decision": decision.action,
                        "close_fraction_of_original": decision.close_fraction_of_original,
                        "move_stop_to_entry": decision.move_stop_to_entry,
                        "explanation": decision.explanation})
    return results
