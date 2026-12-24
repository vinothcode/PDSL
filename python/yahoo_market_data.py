"""Yahoo Finance OHLC downloader for Stage 9/10. Market data only; no setup detection."""
from itertools import permutations
import re
import pandas as pd

# Yahoo FX ticker convention: BASEQUOTE=X. This is a broad candidate catalogue;
# each symbol is checked against Yahoo when a download is requested.
FIAT_CURRENCIES = [
    "USD", "EUR", "GBP", "JPY", "CHF", "CNY", "CNH", "HKD", "AUD", "NZD",
    "CAD", "KRW", "INR", "SGD", "SEK", "NOK", "DKK", "MXN", "BRL", "ZAR",
    "TRY", "RUB", "PLN", "THB", "MYR", "IDR", "PHP", "VND", "ILS", "AED",
    "SAR", "EGP", "CZK", "HUF", "RON", "CLP", "COP", "PEN", "TWD", "BGN",
]
POPULAR_FX_PAIRS = [
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD",
    "EURGBP", "EURJPY", "EURCHF", "EURCAD", "EURAUD", "EURNZD",
    "GBPJPY", "GBPCHF", "GBPCAD", "GBPAUD", "GBPNZD", "AUDJPY", "AUDCAD",
    "AUDCHF", "AUDNZD", "CADJPY", "CADCHF", "CHFJPY", "NZDJPY", "NZDCAD",
    "NZDCHF", "USDSGD", "USDHKD", "USDCNH", "USDINR", "USDMXN", "USDZAR",
    "USDTRY", "USDPLN", "USDNOK", "USDSEK", "USDDKK", "USDTHB", "USDIDR",
]
FX_PAIRS = sorted(set(POPULAR_FX_PAIRS) | {
    base + quote for base, quote in permutations(FIAT_CURRENCIES, 2)
})
SYMBOLS = {"GOLD_FUTURES": "GC=F"}
ANNOTATION_COLUMNS = ["trade_id","timeframe","timestamp","annotation_type","price","zone_low","zone_high","zone_start","zone_end","direction","label","notes"]

def fx_symbol(value):
    """Normalize EURUSD, EUR/USD or EURUSD=X to Yahoo's EURUSD=X form."""
    raw = str(value or "").strip().upper()
    if raw.endswith("=X"):
        raw = raw[:-2]
    raw = raw.replace("/", "").replace(" ", "")
    if not re.fullmatch(r"[A-Z]{6}", raw):
        raise ValueError("Enter a six-letter fiat pair, e.g. EURUSD or EUR/USD.")
    base, quote = raw[:3], raw[3:]
    if base not in FIAT_CURRENCIES or quote not in FIAT_CURRENCIES or base == quote:
        raise ValueError("Both currency codes must be in the supported currency catalogue and must differ.")
    return raw + "=X"

def yahoo_instrument_label(pair):
    return f"{pair[:3]}/{pair[3:]} ({pair}=X)"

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
    if asset == "EURUSD":
        symbol = "EURUSD=X"
    elif asset in SYMBOLS:
        symbol = SYMBOLS[asset]
    else:
        symbol = fx_symbol(asset)
    try:
        import yfinance as yf
    except ImportError as exc:
        raise ImportError("Install yfinance: pip install yfinance") from exc
    result, info = {}, {}
    for label, interval, period in [("1M","1m","7d"),("15M","15m","60d"),("1H","1h","730d")]:
        try:
            data = yf.download(symbol, period=period, interval=interval, auto_adjust=False, progress=False, threads=False)
            if data is None or data.empty:
                raise ValueError("Yahoo returned no candles for this symbol/interval.")
            result[label] = _clean(data)
            info[label] = f"{symbol} · {interval}, requested {period}, received {len(result[label])} candles"
        except Exception as exc:
            raise RuntimeError(f"{label} download for {symbol} failed: {exc}") from exc
    hourly = result["1H"].set_index("timestamp")
    four = hourly.resample("4h", origin="start_day", label="left", closed="left").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna().reset_index()
    result["4H"] = four[["timestamp","open","high","low","close"]]
    info["4H"] = f"Derived from {symbol} 1H candles, {len(result['4H'])} bars"
    return {"4H":result["4H"],"15M":result["15M"],"1M":result["1M"]}, info

def empty_annotations():
    return pd.DataFrame(columns=ANNOTATION_COLUMNS)
