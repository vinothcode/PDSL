"""Stage 10: historical candlestick visualization and annotated trade replay.

Candles and annotations are user-supplied. No chart events are inferred.
"""
from __future__ import annotations
from pathlib import Path
from typing import Any
import pandas as pd
import plotly.graph_objects as go

OHLC_COLUMNS = {"timestamp", "open", "high", "low", "close"}
ANNOTATION_COLUMNS = {
    "trade_id", "timeframe", "timestamp", "annotation_type", "price",
    "zone_low", "zone_high", "zone_start", "zone_end", "direction",
    "label", "notes",
}
POINT_TYPES = {
    "bos", "choch", "flip", "liquidity_sweep", "inducement",
    "entry", "exit", "stop_loss", "target", "management_event",
    "protected_high", "protected_low", "targeted_high", "targeted_low",
}
ZONE_TYPES = {"supply_zone", "demand_zone", "poi"}
LEVEL_TYPES = {"structure_level", "premium_discount_midpoint"}

def load_candles(source: Any) -> pd.DataFrame:
    """Load and validate uploaded OHLC CSV/DataFrame."""
    df = source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing = OHLC_COLUMNS - set(df.columns)
    if missing:
        raise ValueError("OHLC file missing columns: " + ", ".join(sorted(missing)))
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for col in ("open", "high", "low", "close"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df[list(OHLC_COLUMNS)].isna().any().any():
        raise ValueError("OHLC file contains invalid or empty timestamp/price values.")
    if (df["high"] < df[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("Each candle high must be >= open, close and low.")
    if (df["low"] > df[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Each candle low must be <= open, close and high.")
    return df.sort_values("timestamp").reset_index(drop=True)

def load_annotations(source: Any) -> pd.DataFrame:
    """Load annotation CSV. Blank prices/zones are allowed when not relevant."""
    df = source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing = ANNOTATION_COLUMNS - set(df.columns)
    if missing:
        raise ValueError("Annotation file missing columns: " + ", ".join(sorted(missing)))
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for col in ("price", "zone_low", "zone_high"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("zone_start", "zone_end"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["timeframe"] = df["timeframe"].astype(str).str.upper().str.strip()
    df["annotation_type"] = df["annotation_type"].astype(str).str.lower().str.strip()
    return df

def build_replay_figure(candles: pd.DataFrame, annotations: pd.DataFrame,
                        timeframe: str, trade_id: str | None = None) -> go.Figure:
    """Build one timeframe's candlestick chart with supplied annotations."""
    tf = timeframe.upper()
    c = load_candles(candles)
    a = annotations.copy()
    if not {"timeframe", "annotation_type", "timestamp"}.issubset(a.columns):
        raise ValueError("Annotations must be loaded with load_annotations().")
    a = a[a["timeframe"].astype(str).str.upper() == tf]
    if trade_id and trade_id != "ALL":
        a = a[a["trade_id"].astype(str) == str(trade_id)]
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=c["timestamp"], open=c["open"], high=c["high"],
        low=c["low"], close=c["close"], name=f"{tf} candles"
    ))
    colors = {
        "bos": "#2563eb", "choch": "#7c3aed", "flip": "#a855f7",
        "liquidity_sweep": "#d97706", "inducement": "#0d9488",
        "entry": "#16a34a", "exit": "#0f766e", "stop_loss": "#dc2626", "target": "#0891b2",
        "management_event": "#ca8a04", "protected_high": "#2563eb",
        "protected_low": "#2563eb", "targeted_high": "#64748b",
        "targeted_low": "#64748b", "supply_zone": "#ef4444",
        "demand_zone": "#22c55e", "poi": "#8b5cf6",
        "structure_level": "#64748b", "premium_discount_midpoint": "#a16207",
    }
    symbols = {"entry":"triangle-up","exit":"triangle-down","stop_loss":"x","target":"star",
               "choch":"diamond","flip":"square","liquidity_sweep":"circle",
               "management_event":"hexagon"}
    for _, row in a.iterrows():
        kind = str(row.get("annotation_type", "")).lower()
        label = str(row.get("label", "") or kind.replace("_", " ").title())
        note = str(row.get("notes", "") or "")
        hover = f"{label}<br>{row.get('timestamp')}<br>{note}"
        color = colors.get(kind, "#475569")
        if kind in ZONE_TYPES:
            if pd.notna(row.get("zone_low")) and pd.notna(row.get("zone_high")):
                x0 = row.get("zone_start")
                x1 = row.get("zone_end")
                if pd.isna(x0): x0 = row["timestamp"]
                if pd.isna(x1): x1 = c["timestamp"].max()
                fig.add_shape(type="rect", xref="x", yref="y",
                    x0=x0, x1=x1, y0=float(row["zone_low"]), y1=float(row["zone_high"]),
                    fillcolor=color, opacity=0.16, line=dict(color=color, width=1))
                fig.add_annotation(x=x0, y=float(row["zone_high"]), text=label,
                    showarrow=False, xanchor="left", font=dict(color=color, size=10))
            continue
        if kind in LEVEL_TYPES:
            if pd.notna(row.get("price")):
                fig.add_hline(y=float(row["price"]), line_dash="dash",
                    line_color=color, annotation_text=label,
                    annotation_position="top left")
            continue
        if kind in POINT_TYPES and pd.notna(row.get("price")):
            fig.add_trace(go.Scatter(
                x=[row["timestamp"]], y=[float(row["price"])], mode="markers+text",
                name=label, text=[label], textposition="top center",
                marker=dict(color=color, size=11, symbol=symbols.get(kind, "circle")),
                hovertext=[hover], hoverinfo="text",
            ))
    fig.update_layout(
        title=f"{tf} Historical Chart Replay",
        xaxis_title="Historical time", yaxis_title="Price",
        xaxis_rangeslider_visible=False, height=680,
        hovermode="x unified", legend=dict(orientation="h", y=1.02),
        margin=dict(l=20,r=20,t=80,b=30),
    )
    return fig

def available_trade_ids(annotations: pd.DataFrame) -> list[str]:
    if "trade_id" not in annotations.columns:
        return []
    return sorted(annotations["trade_id"].dropna().astype(str).unique().tolist())
