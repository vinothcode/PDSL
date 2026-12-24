"""Stage 9: integrated historical chart analyzer.

This is an annotation-driven analyzer. It does not infer chart events from OHLC
because the book does not specify the required automatic detection algorithms.
The analyst records source-derived facts; this module validates Stage 7's
sequence and applies Stage 8's management rules.
"""
from __future__ import annotations
import csv
from pathlib import Path
from typing import Any
from python.execution_sequence import evaluate_bullish_execution_sequence
from python.trade_management import apply_management_event

REQUIRED_COLUMNS = (
    "trade_id", "date", "instrument", "direction",
    "daily_context_reviewed", "four_h_structure_reviewed",
    "fifteen_m_structure_reviewed", "liquidity_inducement_reviewed",
    "protected_targeted_reviewed", "choch_flip_reviewed",
    "four_h_trend_bullish", "four_h_price_in_discount",
    "four_h_demand_poi_identified", "price_tapped_four_h_demand",
    "fifteen_m_price_in_discount", "fifteen_m_choch_completed_at_four_h_demand",
    "fifteen_m_demand_causing_choch_identified", "one_m_choch_completed",
    "one_m_flip_confirmed", "weak_fifteen_m_high_identified",
    "weak_fifteen_m_high_price", "stop_loss_pips", "achieved_r",
    "first_opposing_1m_zone_broken", "sequence_complete",
)
BOOL_COLUMNS = {
    "daily_context_reviewed", "four_h_structure_reviewed",
    "fifteen_m_structure_reviewed", "liquidity_inducement_reviewed",
    "protected_targeted_reviewed", "choch_flip_reviewed",
    "four_h_trend_bullish", "four_h_price_in_discount",
    "four_h_demand_poi_identified", "price_tapped_four_h_demand",
    "fifteen_m_price_in_discount", "fifteen_m_choch_completed_at_four_h_demand",
    "fifteen_m_demand_causing_choch_identified", "one_m_choch_completed",
    "one_m_flip_confirmed", "weak_fifteen_m_high_identified",
    "first_opposing_1m_zone_broken", "sequence_complete",
}
REVIEW_COLUMNS = (
    "daily_context_reviewed", "four_h_structure_reviewed",
    "fifteen_m_structure_reviewed", "liquidity_inducement_reviewed",
    "protected_targeted_reviewed", "choch_flip_reviewed",
)

def _as_bool(value: Any, field: str) -> bool:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "1", "yes", "y"}:
        return True
    if text in {"false", "0", "no", "n"}:
        return False
    raise ValueError(f"{field}: expected true/false, got {value!r}")

def _as_float(value: Any, field: str, optional: bool = False):
    if optional and (value is None or str(value).strip() == ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field}: expected numeric value, got {value!r}")

def analyze_annotated_trade(row: dict[str, Any]) -> dict[str, Any]:
    """Analyze one human-reviewed historical trade annotation."""
    missing = [c for c in REQUIRED_COLUMNS if c not in row]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    trade_id = str(row["trade_id"]).strip()
    if not trade_id:
        raise ValueError("trade_id cannot be empty")

    review_missing = [c for c in REVIEW_COLUMNS if not _as_bool(row[c], c)]
    if str(row["direction"]).strip().lower() != "buy":
        return {
            "trade_id": trade_id, "date": row["date"], "instrument": row["instrument"],
            "status": "UNSPECIFIED — DO NOT GUESS",
            "sequence_status": "NO AUTOMATIC BEARISH MIRROR",
            "management_status": "NOT EVALUATED",
            "decision": "MANUAL REVIEW",
            "review_items_missing": "; ".join(review_missing),
            "missing_sequence_steps": "Bearish sequence is not defined by Stage 7",
            "target_type": "", "target_price": "", "management_action": "",
            "close_fraction_of_original": 0.0, "move_stop_to_entry": False,
            "notes": "The documented worked execution sequence in Stage 7 is bullish only.",
        }

    seq = evaluate_bullish_execution_sequence(
        four_h_trend_bullish=_as_bool(row["four_h_trend_bullish"], "four_h_trend_bullish"),
        four_h_price_in_discount=_as_bool(row["four_h_price_in_discount"], "four_h_price_in_discount"),
        four_h_demand_poi_identified=_as_bool(row["four_h_demand_poi_identified"], "four_h_demand_poi_identified"),
        price_tapped_four_h_demand=_as_bool(row["price_tapped_four_h_demand"], "price_tapped_four_h_demand"),
        fifteen_m_price_in_discount=_as_bool(row["fifteen_m_price_in_discount"], "fifteen_m_price_in_discount"),
        fifteen_m_choch_completed_at_four_h_demand=_as_bool(row["fifteen_m_choch_completed_at_four_h_demand"], "fifteen_m_choch_completed_at_four_h_demand"),
        fifteen_m_demand_causing_choch_identified=_as_bool(row["fifteen_m_demand_causing_choch_identified"], "fifteen_m_demand_causing_choch_identified"),
        one_m_choch_completed=_as_bool(row["one_m_choch_completed"], "one_m_choch_completed"),
        one_m_flip_confirmed=_as_bool(row["one_m_flip_confirmed"], "one_m_flip_confirmed"),
        weak_fifteen_m_high_identified=_as_bool(row["weak_fifteen_m_high_identified"], "weak_fifteen_m_high_identified"),
        weak_fifteen_m_high_price=_as_float(row["weak_fifteen_m_high_price"], "weak_fifteen_m_high_price", optional=True),
    )
    # Stage 8 is evaluated only after the Stage 7 sequence is complete.
    management = None
    if seq.can_execute:
        management = apply_management_event(
            instrument=str(row["instrument"]),
            stop_loss_pips=_as_float(row["stop_loss_pips"], "stop_loss_pips"),
            achieved_r=_as_float(row["achieved_r"], "achieved_r"),
            first_opposing_1m_zone_broken=_as_bool(row["first_opposing_1m_zone_broken"], "first_opposing_1m_zone_broken"),
            high_impact_news_approaching=_as_bool(row.get("high_impact_news_approaching", False), "high_impact_news_approaching"),
            already_partialled_or_at_breakeven=_as_bool(row.get("already_partialled_or_at_breakeven", False), "already_partialled_or_at_breakeven"),
        )
    status = seq.status if seq.can_execute else "NO TRADE — SEQUENCE INCOMPLETE"
    decision = "SEQUENCE COMPLETE — REVIEW MANAGEMENT" if seq.can_execute else "NO TRADE"
    notes = seq.explanation
    if review_missing:
        notes += " Manual review register incomplete: " + ", ".join(review_missing) + "."
    return {
        "trade_id": trade_id, "date": row["date"], "instrument": row["instrument"],
        "status": status, "sequence_status": seq.status,
        "management_status": management.status if management else "NOT EVALUATED",
        "decision": decision,
        "review_items_missing": "; ".join(review_missing),
        "missing_sequence_steps": "; ".join(seq.missing_steps),
        "target_type": seq.target_type or "",
        "target_price": seq.target_price if seq.target_price is not None else "",
        "management_action": management.action if management else "",
        "close_fraction_of_original": management.close_fraction_of_original if management else 0.0,
        "move_stop_to_entry": management.move_stop_to_entry if management else False,
        "notes": notes + ((" " + management.explanation) if management else ""),
    }

def analyze_csv(input_path: str | Path) -> list[dict[str, Any]]:
    """Load analyst-annotated CSV and return one audit row per trade."""
    path = Path(input_path)
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header row")
        missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise ValueError("CSV missing required columns: " + ", ".join(missing))
        results = []
        for line_number, row in enumerate(reader, start=2):
            try:
                results.append(analyze_annotated_trade(row))
            except Exception as exc:
                results.append({
                    "trade_id": row.get("trade_id", f"line-{line_number}"),
                    "date": row.get("date", ""), "instrument": row.get("instrument", ""),
                    "status": "INVALID ANNOTATION — MANUAL REVIEW",
                    "sequence_status": "NOT EVALUATED", "management_status": "NOT EVALUATED",
                    "decision": "NO TRADE", "review_items_missing": "",
                    "missing_sequence_steps": "", "target_type": "", "target_price": "",
                    "management_action": "", "close_fraction_of_original": 0.0,
                    "move_stop_to_entry": False, "notes": str(exc),
                })
    return results

def summarize_results(results: list[dict[str, Any]]) -> dict[str, int]:
    summary = {"total": len(results), "sequence_complete": 0, "no_trade": 0,
               "unspecified_or_manual": 0, "invalid": 0}
    for r in results:
        status = str(r.get("status", ""))
        if status.startswith("SEQUENCE COMPLETE"):
            summary["sequence_complete"] += 1
        elif status.startswith("NO TRADE"):
            summary["no_trade"] += 1
        elif status.startswith("INVALID"):
            summary["invalid"] += 1
        else:
            summary["unspecified_or_manual"] += 1
    return summary

def write_results_csv(results: list[dict[str, Any]], output_path: str | Path) -> None:
    path = Path(output_path)
    fields = list(results[0].keys()) if results else [
        "trade_id", "date", "instrument", "status", "sequence_status",
        "management_status", "decision", "review_items_missing",
        "missing_sequence_steps", "target_type", "target_price",
        "management_action", "close_fraction_of_original",
        "move_stop_to_entry", "notes"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
