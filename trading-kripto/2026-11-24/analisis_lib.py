"""L57-L60, L62 — analisis candle nyata dari kline Binance 15m (Jan-Okt 2025).
Sumber: ~/workspace/brio-belajar/trading-kripto/mk-method/data/klines/
Data crash 20-21 Nov 2026 TIDAK dipakai (data ini 2025, jauh sebelum crash).
Resample 15m -> 4H / 1D. Semua angka dihitung, bukan diinventarisasi.
"""
import zipfile, glob, os, json
import pandas as pd
import numpy as np

KL = "/home/hatch/workspace/brio-belajar/trading-kripto/mk-method/data/klines"
OUT = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-24"

def load(symbol, months):
    frames = []
    for m in months:
        for z in glob.glob(f"{KL}/{symbol}USDT-15m-2025-{m:02d}.zip"):
            with zipfile.ZipFile(z) as zf:
                name = zf.namelist()[0]
                df = pd.read_csv(zf.open(name), header=0)
                df = df.iloc[:, :6]
                df.columns = ["ts","o","h","l","c","v"]
                frames.append(df)
    df = pd.concat(frames).sort_values("ts").drop_duplicates("ts")
    df["dt"] = pd.to_datetime(df["ts"], unit="ms", utc=True)
    df = df.set_index("dt")
    return df[["o","h","l","c","v"]].astype(float)

def resample(df, rule):
    return df.resample(rule).agg({"o":"first","h":"max","l":"min","c":"last","v":"sum"}).dropna()

def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()

def is_hammer(r):
    body = abs(r.c - r.o); rng = r.h - r.l
    if rng == 0: return False
    lower = min(r.o, r.c) - r.l
    upper = r.h - max(r.o, r.c)
    return lower >= 2*body and upper <= 0.3*rng and rng > 0

def is_bull_engulf(prev, cur):
    return prev.c < prev.o and cur.c > cur.o and cur.o <= prev.c and cur.c >= prev.o

def is_bear_engulf(prev, cur):
    return prev.c > prev.o and cur.c < cur.o and cur.o >= prev.c and cur.c <= prev.o

def swing_levels(df4, i, lookback=20):
    w = df4.iloc[max(0,i-lookback):i]
    return w["h"].max(), w["l"].min()

def scan_patterns(df4, symbol, n_want=10):
    """Cari hammer + engulfing; nilai tren (close vs EMA20), jarak ke S/R, hasil candle berikut + vol relatif."""
    df4 = df4.copy()
    df4["ema20"] = ema(df4["c"], 20)
    df4["vol_avg20"] = df4["v"].rolling(20).mean()
    out = []
    for i in range(21, len(df4)-1):
        r, prev = df4.iloc[i], df4.iloc[i-1]
        pat = None
        if is_hammer(r) and r.c > r.o: pat = "hammer (bullish)"
        elif is_hammer(r) and r.c < r.o: pat = "hammer/inverted-ish (bearish close)"
        elif is_bull_engulf(prev, r): pat = "bullish engulfing"
        elif is_bear_engulf(prev, r): pat = "bearish engulfing"
        if not pat: continue
        trend = "uptrend" if r.c > df4["ema20"].iloc[i] else "downtrend"
        sh, sl = swing_levels(df4, i)
        # jarak ke S/R terdekat dalam %
        d_sup = abs(r.c - sl)/r.c*100; d_res = abs(r.c - sh)/r.c*100
        near, dist = ("support", d_sup) if d_sup <= d_res else ("resistance", d_res)
        nxt = df4.iloc[i+1]
        nxt_ret = (nxt.c - r.c)/r.c*100
        vol_rel = r.v / df4["vol_avg20"].iloc[i]
        # checklist 3 syarat: searah tren, di S/R kuat (jarak <=1.5%), konfirmasi close berikut + volume
        searah = (pat.startswith("hammer (bullish)") or pat=="bullish engulfing") and trend=="uptrend" or \
                 (pat.startswith("bearish") or "bearish close" in pat) and trend=="downtrend"
        di_sr = dist <= 1.5
        konfirm = (nxt_ret > 0) if ("bullish" in pat) else (nxt_ret < 0)
        lolos = searah and di_sr and konfirm
        out.append(dict(dt=str(df4.index[i]), pola=pat, close=round(r.c,2), trend=trend,
                        sr_terdekat=near, jarak_sr_pct=round(dist,2), vol_rel=round(vol_rel,2),
                        next_close_ret_pct=round(nxt_ret,2), searah_tren=bool(searah),
                        di_sr=bool(di_sr), konfirmasi=bool(konfirm), lolos=bool(lolos)))
        if len(out) >= n_want: break
    return out

def fib_extension(low, high, pullback):
    rng = high - low
    return {f"{p}%": round(pullback + p/100*rng, 2) for p in (127.2, 161.8, 261.8)}

def ote_zones(low, high):
    rng = high - low
    return {"equilibrium_50%": round(high - 0.5*rng, 2),
            "OTE_61.8%": round(high - 0.618*rng, 2),
            "OTE_78.6%": round(high - 0.786*rng, 2),
            "premium_zone": f"> {round(high-0.5*rng,2)}",
            "discount_zone": f"< {round(high-0.5*rng,2)}"}

def volume_profile(df4):
    """POC, VAH, VAL dari volume-by-price (20 bin), value area 70%."""
    lo, hi = df4["l"].min(), df4["h"].max()
    bins = np.linspace(lo, hi, 21)
    idx = np.clip(np.digitize((df4["h"]+df4["l"])/2, bins)-1, 0, 19)
    vol = np.zeros(20)
    for j, v in zip(idx, df4["v"]): vol[j] += v
    poc_i = int(np.argmax(vol))
    total = vol.sum(); target = 0.70*total
    a = b = poc_i; acc = vol[poc_i]
    while acc < target and (a > 0 or b < 19):
        if a > 0 and (b >= 19 or vol[a-1] >= vol[b+1]): a -= 1; acc += vol[a]
        elif b < 19: b += 1; acc += vol[b]
        else: break
    return {"POC": round((bins[poc_i]+bins[poc_i+1])/2, 2),
            "VAH": round(bins[b+1], 2), "VAL": round(bins[a], 2),
            "poc_volume_share_pct": round(100*vol[poc_i]/total, 1),
            "range_low": round(lo,2), "range_high": round(hi,2)}

def find_breakouts(df4, vp, label):
    """1 breakout berhasil + 1 false breakout vs VAH: close di atas VAH lalu close berikut."""
    res = []
    vah = vp["VAH"]
    for i in range(21, len(df4)-1):
        r, nxt = df4.iloc[i], df4.iloc[i+1]
        prev_close_below = df4["c"].iloc[i-1] < vah
        if r.c > vah and prev_close_below:
            vol_rel = r.v / df4["v"].rolling(20).mean().iloc[i]
            follow = (nxt.c - r.c)/r.c*100
            ok = nxt.c > r.c  # bertahan di atas VAH
            res.append(dict(dt=str(df4.index[i]), close=round(r.c,2), VAH=vah,
                            vol_rel=round(vol_rel,2), next_ret_pct=round(follow,2),
                            bertahan_di_atas_VAH=bool(ok),
                            verdict="BREAKOUT BERHASIL" if ok else "FALSE BREAKOUT"))
    return res

if __name__ == "__main__":
    print("loader ok")
