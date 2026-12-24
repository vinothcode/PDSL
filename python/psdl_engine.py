#!/usr/bin/env python3
"""
PSDL research backtester.
Input: MT4-exported M1 OHLC CSV. No look-ahead: HTF bars are available only
after their close; confirmed pivots require right-hand confirmation bars.
"""
from __future__ import annotations
import argparse, json
from dataclasses import dataclass, asdict
from pathlib import Path
import numpy as np
import pandas as pd


YF_TICKERS = {
    "EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X", "USDJPY": "JPY=X",
    "AUDUSD": "AUDUSD=X", "USDCAD": "CAD=X", "USDCHF": "CHF=X",
    # GC=F is COMEX Gold futures, not broker-specific XAUUSD spot.
    "XAUUSD": "GC=F", "GOLD": "GC=F",
}

def fetch_yfinance(symbol, period="7d", interval="1m", ticker_override=None):
    """Download Yahoo Finance OHLC data. Yahoo intraday history is limited."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("yfinance is not installed. Run: pip install yfinance") from exc
    ticker = ticker_override or YF_TICKERS.get(symbol.upper())
    if not ticker:
        raise ValueError(f"Unknown Yahoo ticker for {symbol}. Pass --ticker explicitly.")
    if interval == "1m" and period not in ("1d", "5d", "7d"):
        raise ValueError("Yahoo 1-minute data is limited to about 7 days. Use --period 7d --interval 1m, or a larger interval for longer history.")
    if interval in ("2m", "5m", "15m", "30m") and period not in ("1d", "5d", "7d", "1mo", "60d"):
        raise ValueError("Yahoo 2m–30m intraday history is generally limited to about 60 days. Use --period 60d or less.")
    raw = yf.download(ticker, period=period, interval=interval, auto_adjust=False, progress=False, threads=False)
    if raw is None or raw.empty:
        raise RuntimeError(f"No Yahoo Finance data returned for {ticker} ({period}, {interval}). Try another period/interval or ticker.")
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    raw = raw.rename(columns={c: str(c).lower() for c in raw.columns})
    missing = [c for c in ("open", "high", "low", "close") if c not in raw.columns]
    if missing:
        raise RuntimeError(f"Yahoo Finance response missing columns: {missing}")
    raw.index = pd.to_datetime(raw.index, utc=True)
    raw.index.name = "time"
    if "volume" not in raw.columns:
        raw["volume"] = 0
    return raw[["open", "high", "low", "close", "volume"]].dropna()

@dataclass
class Config:
    risk_percent: float = 0.5
    min_rr: float = 3.0
    fallback_rr: float = 3.0
    max_trades_per_day: int = 3
    max_daily_loss_pct: float = 2.0
    max_spread_points: float = 25.0
    point: float = 0.00001
    sl_buffer_points: float = 3.0
    swing_left: int = 3
    swing_right: int = 3
    displacement_atr_mult: float = 1.2
    zone_expiry_bars: int = 120
    max_hold_bars: int = 360
    start_balance: float = 10000.0
    london_start_hour_utc: int = 7
    london_end_hour_utc: int = 16
    session_filter: bool = True
    assumed_spread_points: float = 12.0
    slippage_points: float = 1.0

def load_data(path):
    df = pd.read_csv(path)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[x] for x in ("time","datetime","date") if x in cols), None)
    if tcol is None: raise ValueError("CSV needs a Time/Datetime/Date column")
    rename={}
    for k in ("open","high","low","close"):
        if k not in cols: raise ValueError(f"Missing {k} column")
        rename[cols[k]]=k
    vcol=cols.get("volume")
    if vcol: rename[vcol]="volume"
    df=df.rename(columns=rename)
    df["time"]=pd.to_datetime(df[tcol] if tcol in df else df.index, utc=True, errors="coerce")
    df=df.dropna(subset=["time"]).set_index("time").sort_index()
    df=df[~df.index.duplicated(keep="last")]
    for c in ("open","high","low","close"): df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=["open","high","low","close"])
    if "volume" not in df: df["volume"]=0
    return df[["open","high","low","close","volume"]]

def resample_ohlc(df, rule):
    x=df.resample(rule, label="right", closed="right").agg(
        open=("open","first"),high=("high","max"),low=("low","min"),
        close=("close","last"),volume=("volume","sum"))
    return x.dropna(subset=["open","high","low","close"])

def atr(df,n=14):
    tr=pd.concat([(df.high-df.low),(df.high-df.close.shift()).abs(),
                  (df.low-df.close.shift()).abs()],axis=1).max(axis=1)
    return tr.rolling(n,min_periods=n).mean()

def confirmed_swings(df,left=3,right=3):
    """At row i, expose pivot from i-right only after right bars have closed."""
    h=df.high.to_numpy(); l=df.low.to_numpy()
    sh=np.full(len(df),np.nan); sl=np.full(len(df),np.nan)
    for i in range(left+right,len(df)):
        p=i-right
        if h[p] == np.max(h[p-left:p+right+1]) and np.sum(h[p-left:p+right+1]==h[p])==1: sh[i]=h[p]
        if l[p] == np.min(l[p-left:p+right+1]) and np.sum(l[p-left:p+right+1]==l[p])==1: sl[i]=l[p]
    out=df.copy(); out["swing_high"]=sh; out["swing_low"]=sl
    out["last_high"]=pd.Series(sh,index=df.index).ffill()
    out["last_low"]=pd.Series(sl,index=df.index).ffill()
    return out

def structure_frame(df,cfg):
    x=confirmed_swings(df,cfg.swing_left,cfg.swing_right)
    x["atr"]=atr(x)
    x["bos_up"]=(x.close>x.last_high.shift()) & x.last_high.notna()
    x["bos_dn"]=(x.close<x.last_low.shift()) & x.last_low.notna()
    bias=[]; cur=0
    for up,dn in zip(x.bos_up.fillna(False),x.bos_dn.fillna(False)):
        if up: cur=1
        elif dn: cur=-1
        bias.append(cur)
    x["bias"]=bias
    # Range equilibrium from latest confirmed swing extremes.
    x["mid"]=(x.last_high+x.last_low)/2
    x["discount"]=x.close<x.mid
    x["premium"]=x.close>x.mid
    return x

def zones_from_structure(df,cfg):
    """Build demand/supply zones from final opposite candle before displacement BOS."""
    x=structure_frame(df,cfg)
    av=x.atr
    demand=[]; supply=[]
    for i in range(20,len(x)):
        if not np.isfinite(av.iloc[i]): continue
        body=abs(x.close.iloc[i]-x.open.iloc[i])
        if body < cfg.displacement_atr_mult*av.iloc[i]: continue
        if x.bos_up.iloc[i]:
            # final down candle in preceding 1..5 candles
            for j in range(i-1,max(-1,i-6),-1):
                if x.close.iloc[j] < x.open.iloc[j]:
                    demand.append((x.index[i],x.low.iloc[j],x.open.iloc[j],"demand",i)); break
        if x.bos_dn.iloc[i]:
            for j in range(i-1,max(-1,i-6),-1):
                if x.close.iloc[j] > x.open.iloc[j]:
                    supply.append((x.index[i],x.open.iloc[j],x.high.iloc[j],"supply",i)); break
    return x,demand,supply

def latest_zone(zones, now, max_age):
    valid=[z for z in zones if z[0] <= now and (now-z[0]).total_seconds() <= max_age]
    return valid[-1] if valid else None

def detect_m15_setup(m15,cfg):
    """Sweep + opposite internal break (body close) + return POI."""
    x=confirmed_swings(m15,cfg.swing_left,cfg.swing_right)
    x["atr"]=atr(x)
    setups=[]
    for i in range(30,len(x)):
        # Buy: sweep prior sell-side swing and close back above; then bullish break.
        prev_low=x.last_low.iloc[i-1]; prev_high=x.last_high.iloc[i-1]
        if np.isfinite(prev_low) and x.low.iloc[i] < prev_low and x.close.iloc[i] > prev_low:
            # CHoCH is a body close above latest confirmed internal high in next 1-6 bars
            for k in range(i+1,min(i+7,len(x))):
                ih=x.last_high.iloc[k-1]
                if np.isfinite(ih) and x.close.iloc[k] > ih:
                    j=next((q for q in range(k-1,max(-1,k-6),-1) if x.close.iloc[q]<x.open.iloc[q]),None)
                    if j is not None:
                        setups.append((x.index[k],1,x.low.iloc[i],x.low.iloc[j],x.open.iloc[j],x.index[j]))
                    break
        # Sell: sweep buy-side swing and close back below; then bearish break.
        if np.isfinite(prev_high) and x.high.iloc[i] > prev_high and x.close.iloc[i] < prev_high:
            for k in range(i+1,min(i+7,len(x))):
                il=x.last_low.iloc[k-1]
                if np.isfinite(il) and x.close.iloc[k] < il:
                    j=next((q for q in range(k-1,max(-1,k-6),-1) if x.close.iloc[q]>x.open.iloc[q]),None)
                    if j is not None:
                        setups.append((x.index[k],-1,x.high.iloc[i],x.open.iloc[j],x.high.iloc[j],x.index[j]))
                    break
    return sorted(setups,key=lambda z:z[0])

def in_session(ts,cfg):
    return (not cfg.session_filter) or (cfg.london_start_hour_utc <= ts.hour < cfg.london_end_hour_utc)

def run_backtest(m1,cfg):
    m15=resample_ohlc(m1,"15min"); h4=resample_ohlc(m1,"4h"); d1=resample_ohlc(m1,"1D")
    h4s,h4dem,h4sup=zones_from_structure(h4,cfg)
    d1s,_,_=zones_from_structure(d1,cfg)
    setups=detect_m15_setup(m15,cfg)
    # Setup list consumed only after M15 close; maintain most recent directional POI.
    balance=cfg.start_balance; equity=[]; trades=[]; position=None
    day=None; day_start=balance; day_trades=0
    m1s=confirmed_swings(m1,cfg.swing_left,cfg.swing_right)
    setup_idx=0; active=None; spread=cfg.assumed_spread_points*cfg.point
    for i in range(40,len(m1)-1):
        ts=m1.index[i]; bar=m1.iloc[i]
        if day != ts.date():
            day=ts.date(); day_start=balance; day_trades=0
        while setup_idx<len(setups) and setups[setup_idx][0] <= ts:
            active=setups[setup_idx]; setup_idx+=1
        # Update open position using bar extremes; conservative stop-first if both touched.
        if position:
            side=position["side"]; hit_sl=(bar.low<=position["sl"] if side==1 else bar.high>=position["sl"])
            hit_tp=(bar.high>=position["tp"] if side==1 else bar.low<=position["tp"])
            timed=(i-position["entry_i"]>=cfg.max_hold_bars)
            if hit_sl or hit_tp or timed:
                if hit_sl: exit_price=position["sl"]; reason="SL"
                elif hit_tp: exit_price=position["tp"]; reason="TP"
                else: exit_price=bar.close; reason="TIME"
                # approximate price P/L in price units, normalized by risk; 1R = risk distance
                r=(exit_price-position["entry"])*side/position["risk_dist"]
                pnl=position["risk_cash"]*r
                balance+=pnl
                trades.append({**position,"exit_time":ts,"exit_price":exit_price,"exit_reason":reason,"r_multiple":r,"pnl":pnl,"balance":balance})
                position=None
        daily_dd = 100.0 * (day_start - balance) / day_start if day_start > 0 else 0.0
        if not position and active and day_trades<cfg.max_trades_per_day and daily_dd < cfg.max_daily_loss_pct:
            t0,side,sweep_ext,zone_lo,zone_hi,zone_time=active
            # H4 direction and zone alignment, only closed H4 bars.
            h4closed=h4s.loc[h4s.index<=ts]
            if len(h4closed)<10: continue
            hb=int(h4closed.bias.iloc[-1])
            h4zone=latest_zone(h4dem if side==1 else h4sup,ts,4*24*3600*5)
            # D1 is contextual, not mandatory for intraday: penalize counter-D1 by requiring HTF POI.
            dclosed=d1s.loc[d1s.index<=ts]
            db=int(dclosed.bias.iloc[-1]) if len(dclosed) else 0
            if hb!=side or h4zone is None or (db not in (0,side)): continue
            # Price must be in/near M15 POI, then 1M confirms a local flip by closing through prior swing.
            in_poi=(bar.low<=max(zone_lo,zone_hi) and bar.high>=min(zone_lo,zone_hi))
            if not in_poi or not in_session(ts,cfg): continue
            if cfg.assumed_spread_points>cfg.max_spread_points: continue
            prior_hi=m1s.last_high.iloc[i-1]; prior_lo=m1s.last_low.iloc[i-1]
            flip=(side==1 and np.isfinite(prior_hi) and bar.close>prior_hi) or (side==-1 and np.isfinite(prior_lo) and bar.close<prior_lo)
            if not flip: continue
            entry=bar.close + (spread/2 if side==1 else -spread/2)
            sl=(min(sweep_ext,bar.low)-cfg.sl_buffer_points*cfg.point if side==1 else max(sweep_ext,bar.high)+cfg.sl_buffer_points*cfg.point)
            risk_dist=abs(entry-sl)
            if risk_dist<=0: continue
            # Prefer the nearest opposing confirmed M15 swing (weak-side liquidity proxy).
            # If it is too close or unavailable, use the configured fixed-R fallback.
            m15closed=confirmed_swings(m15.loc[m15.index<=ts],cfg.swing_left,cfg.swing_right)
            candidates = (m15closed.last_high.dropna() if side==1 else m15closed.last_low.dropna())
            candidates = candidates[candidates.index < ts]
            beyond = candidates[candidates > entry] if side==1 else candidates[candidates < entry]
            target = (float(beyond.iloc[-1]) if len(beyond) else entry+side*cfg.fallback_rr*risk_dist)
            rr = abs(target-entry)/risk_dist
            if rr < cfg.min_rr:
                target=entry+side*cfg.fallback_rr*risk_dist
            if abs(target-entry)/risk_dist < cfg.min_rr: continue
            risk_cash=balance*cfg.risk_percent/100
            position={"side":side,"entry_time":ts,"entry":entry,"sl":sl,"tp":target,
                      "risk_dist":risk_dist,"risk_cash":risk_cash,"entry_i":i,
                      "zone_time":zone_time,"h4_bias":hb,"d1_bias":db}
            day_trades+=1
        equity.append({"time":ts,"balance":balance})
    if position:
        ts=m1.index[-1]; px=m1.close.iloc[-1]
        r=(px-position["entry"])*position["side"]/position["risk_dist"]
        pnl=position["risk_cash"]*r; balance+=pnl
        trades.append({**position,"exit_time":ts,"exit_price":px,"exit_reason":"END","r_multiple":r,"pnl":pnl,"balance":balance})
    return pd.DataFrame(trades),pd.DataFrame(equity),balance

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input", help="Optional local OHLC CSV; omitted means download from Yahoo Finance."); ap.add_argument("--symbol",default="EURUSD", help="EURUSD, GBPUSD, USDJPY, XAUUSD/GOLD, etc.")
    ap.add_argument("--ticker", help="Override Yahoo ticker, e.g. EURUSD=X or GC=F")
    ap.add_argument("--period",default="7d", help="Yahoo period; default 7d for 1-minute candles")
    ap.add_argument("--interval",default="1m", help="Yahoo interval; default 1m")
    ap.add_argument("--outdir",default="results"); ap.add_argument("--point",type=float,default=0.00001)
    ap.add_argument("--spread-points",type=float,default=12); ap.add_argument("--risk-percent",type=float,default=.5)
    ap.add_argument("--min-rr",type=float,default=3); ap.add_argument("--start-balance",type=float,default=10000)
    ap.add_argument("--disable-session-filter",action="store_true")
    a=ap.parse_args()
    cfg=Config(point=a.point,assumed_spread_points=a.spread_points,risk_percent=a.risk_percent,
               min_rr=a.min_rr,start_balance=a.start_balance,session_filter=not a.disable_session_filter)
    if a.input:
        data=load_data(a.input)
        source=f"CSV: {a.input}"
    else:
        data=fetch_yfinance(a.symbol, period=a.period, interval=a.interval, ticker_override=a.ticker)
        source=f"Yahoo Finance: {a.ticker or YF_TICKERS.get(a.symbol.upper(), a.symbol)} ({a.period}, {a.interval})"
    print(f"Loaded {len(data):,} candles | {data.index.min()} to {data.index.max()} | {source}")
    trades,equity,final=run_backtest(data,cfg)
    out=Path(a.outdir); out.mkdir(parents=True,exist_ok=True)
    trades.to_csv(out/f"{a.symbol}_trades.csv",index=False)
    equity.to_csv(out/f"{a.symbol}_equity.csv",index=False)
    if len(trades):
        wins=trades[trades.r_multiple>0]; losses=trades[trades.r_multiple<=0]
        gross_profit=wins.pnl.sum(); gross_loss=abs(losses.pnl.sum())
        summary={"symbol":a.symbol,"data_source":source,"candles":len(data),"trades":len(trades),"win_rate_pct":100*len(wins)/len(trades),
          "profit_factor":float(gross_profit/gross_loss) if gross_loss else None,
          "net_pnl":float(trades.pnl.sum()),"final_balance":float(final),
          "avg_r":float(trades.r_multiple.mean()),"max_drawdown_pct":float(
              ((equity.balance.cummax()-equity.balance)/equity.balance.cummax()).max()*100) if len(equity) else 0}
    else: summary={"symbol":a.symbol,"data_source":source,"candles":len(data),"trades":0,"message":"No qualifying trades. Check data length, spread, session and symbol settings."}
    (out/f"{a.symbol}_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
