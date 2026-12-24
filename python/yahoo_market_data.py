"Yahoo Finance OHLC downloader for Stage 10. Market data only; no setup detection."
import pandas as pd

SYMBOLS = {"EURUSD": "EURUSD=X", "GOLD_FUTURES": "GC=F"}
ANNOTATION_COLUMNS = ["trade_id","timeframe","timestamp","annotation_type","price","zone_low","zone_high","zone_start","zone_end","direction","label","notes"]

def _clean(data):
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    data = data.rename_axis("timestamp").reset_index()
    data.columns = [str(c).lower().replace(" ", "_") for c in data.columns]
    if "datetime" in data and "timestamp" not in data:
        data = data.rename(columns={"datetime":"timestamp"})
    required = ["timestamp","open","high","low","close"]
    missing = set(required) - set(data.columns)
    if missing:
        raise ValueError("Yahoo response missing: " + ", ".join(sorted(missing)))
    data = data[required].dropna().copy()
    ts = pd.to_datetime(data.timestamp, errors="coerce")
    if ts.dt.tz is not None:
        data["timestamp"] = ts.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    else:
        data["timestamp"] = ts
    for c in ["open","high","low","close"]:
        data[c] = pd.to_numeric(data[c], errors="coerce")
    return data.dropna().sort_values("timestamp").drop_duplicates("timestamp").reset_index(drop=True)

def download_yahoo_timeframes(asset):
    if asset not in SYMBOLS:
        raise ValueError("Unsupported Yahoo instrument.")
    try:
        import yfinance as yf
    except ImportError as exc:
        raise ImportError("Install yfinance: pip install yfinance") from exc
    result, info = {}, {}
    for label, interval, period in [("1M","1m","7d"),("15M","15m","60d"),("1H","1h","730d")]:
        try:
            data = yf.download(SYMBOLS[asset], period=period, interval=interval, auto_adjust=False, progress=False, threads=False)
            if data is None or data.empty:
                raise ValueError("Yahoo returned no candles.")
            result[label] = _clean(data)
            info[label] = f"{interval}, requested {period}, received {len(result[label])} candles"
        except Exception as exc:
            raise RuntimeError(f"{label} download for {SYMBOLS[asset]} failed: {exc}") from exc
    hourly = result["1H"].set_index("timestamp")
    four = hourly.resample("4h", origin="start_day", label="left", closed="left").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna().reset_index()
    result["4H"] = four[["timestamp","open","high","low","close"]]
    info["4H"] = f"Derived from 1H candles, {len(result['4H'])} bars"
    return {"4H":result["4H"],"15M":result["15M"],"1M":result["1M"]}, info

def empty_annotations():
    return pd.DataFrame(columns=ANNOTATION_COLUMNS)
