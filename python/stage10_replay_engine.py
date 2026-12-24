"Stage 10 replay and historical execution ledger. Explicit annotations only; no setup or fill detection."
from __future__ import annotations
from typing import Any
import pandas as pd

IST = "Asia/Kolkata"
EXECUTION_COLUMNS = {"trade_id", "timestamp", "event_type", "direction", "price", "quantity", "fees"}

def to_ist_series(values: Any) -> pd.Series:
    parsed = pd.to_datetime(values, errors="coerce")
    if isinstance(parsed.dtype, pd.DatetimeTZDtype):
        return parsed.dt.tz_convert(IST).dt.tz_localize(None)
    if parsed.dtype == object:
        def convert(value):
            if pd.isna(value): return pd.NaT
            stamp = pd.Timestamp(value)
            return stamp if stamp.tzinfo is None else stamp.tz_convert(IST).tz_localize(None)
        return parsed.map(convert)
    return parsed

def normalize_candles_ist(candles: pd.DataFrame) -> pd.DataFrame:
    frame = candles.copy()
    frame["timestamp"] = to_ist_series(frame["timestamp"])
    return frame.sort_values("timestamp").reset_index(drop=True)

def normalize_annotations_ist(annotations: pd.DataFrame) -> pd.DataFrame:
    frame = annotations.copy()
    frame["timestamp"] = to_ist_series(frame["timestamp"])
    for col in ("zone_start", "zone_end"):
        if col in frame: frame[col] = to_ist_series(frame[col])
    return frame

def synchronized_snapshot(candles_by_timeframe: dict[str, pd.DataFrame], annotations: pd.DataFrame, cursor: Any):
    point = pd.Timestamp(cursor)
    if point.tzinfo is not None: point = point.tz_convert(IST).tz_localize(None)
    result = {}
    for timeframe, raw in candles_by_timeframe.items():
        frame = normalize_candles_ist(raw)
        result[timeframe] = frame[frame.timestamp <= point].copy()
    ann = normalize_annotations_ist(annotations)
    return result, ann[ann.timestamp <= point].copy()

def simulate_execution_ledger(source: Any) -> pd.DataFrame:
    """Calculate realized results from explicit fills; no fills are inferred."""
    frame = source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing = EXECUTION_COLUMNS - set(frame.columns)
    if missing: raise ValueError("Execution ledger missing columns: " + ", ".join(sorted(missing)))
    frame = frame.copy()
    frame["timestamp"] = to_ist_series(frame["timestamp"])
    for col in ("price", "quantity", "fees"): frame[col] = pd.to_numeric(frame[col], errors="coerce")
    if frame[list(EXECUTION_COLUMNS)].isna().any().any(): raise ValueError("Ledger contains blank or invalid required values.")
    frame["event_type"] = frame.event_type.astype(str).str.upper().str.strip()
    frame["direction"] = frame.direction.astype(str).str.lower().str.strip()
    if not frame.event_type.isin(["ENTRY", "EXIT"]).all(): raise ValueError("event_type must be ENTRY or EXIT.")
    if not frame.direction.isin(["buy", "sell"]).all(): raise ValueError("direction must be buy or sell.")
    if (frame[["price", "quantity", "fees"]] < 0).any().any() or (frame.quantity == 0).any():
        raise ValueError("Prices/fees cannot be negative and quantity must be positive.")
    results = []
    for trade_id, rows in frame.sort_values("timestamp").groupby("trade_id", sort=False):
        entries, exits = rows[rows.event_type == "ENTRY"], rows[rows.event_type == "EXIT"]
        if len(set(rows.direction)) != 1 or entries.empty or exits.empty:
            results.append({"trade_id":trade_id,"status":"INCOMPLETE_OR_CONFLICTING","gross_pnl":None,
                            "fees":float(rows.fees.sum()),"net_pnl":None,"closed_quantity":None})
            continue
        direction = rows.direction.iloc[0]
        entry_qty, exit_qty = float(entries.quantity.sum()), float(exits.quantity.sum())
        if exit_qty > entry_qty:
            results.append({"trade_id":trade_id,"status":"EXIT_EXCEEDS_ENTRY","gross_pnl":None,
                            "fees":float(rows.fees.sum()),"net_pnl":None,"closed_quantity":exit_qty})
            continue
        avg_entry = float((entries.price * entries.quantity).sum() / entry_qty)
        avg_exit = float((exits.price * exits.quantity).sum() / exit_qty)
        gross = (avg_exit - avg_entry) * exit_qty * (1 if direction == "buy" else -1)
        fees = float(rows.fees.sum())
        results.append({"trade_id":trade_id,"status":"CLOSED" if abs(exit_qty-entry_qty)<1e-10 else "PARTIALLY_CLOSED",
            "direction":direction,"entry_quantity":entry_qty,"closed_quantity":exit_qty,
            "average_entry":avg_entry,"average_exit":avg_exit,"gross_pnl":gross,"fees":fees,"net_pnl":gross-fees})
    return pd.DataFrame(results)

def performance_report(results: pd.DataFrame) -> dict:
    if results.empty or "net_pnl" not in results:
        return {"trades":0,"wins":0,"losses":0,"win_rate_pct":None,"gross_pnl":0.0,"fees":0.0,
                "net_pnl":0.0,"profit_factor":None,"max_drawdown":None}
    valid = results[pd.to_numeric(results.net_pnl, errors="coerce").notna()].copy()
    if valid.empty:
        return {"trades":0,"wins":0,"losses":0,"win_rate_pct":None,"gross_pnl":0.0,"fees":0.0,
                "net_pnl":0.0,"profit_factor":None,"max_drawdown":None}
    pnl = valid.net_pnl.astype(float)
    wins, losses = pnl[pnl > 0], pnl[pnl < 0]
    gross_profit, gross_loss = float(wins.sum()), float(-losses.sum())
    equity = pnl.cumsum()
    drawdown = equity - equity.cummax().clip(lower=0)
    return {"trades":len(valid),"wins":int((pnl>0).sum()),"losses":int((pnl<0).sum()),
        "win_rate_pct":float((pnl>0).mean()*100),"gross_pnl":float(valid.gross_pnl.sum()),
        "fees":float(valid.fees.sum()),"net_pnl":float(pnl.sum()),
        "profit_factor":gross_profit/gross_loss if gross_loss>0 else None,"max_drawdown":float(drawdown.min())}
