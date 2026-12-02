"""Helper bersama untuk analisis Hari-4 (Ronde 1-3). Stdlib saja.
Data klines berakhir 19 Nov 2026 — jendela crash 20-21 Nov DIKECUALIKAN.
"""
import json, os, math, datetime

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def load(fname):
    with open(os.path.join(D, fname)) as f:
        raw = json.load(f)
    return [{"t": int(c[0]), "o": float(c[1]), "h": float(c[2]),
             "l": float(c[3]), "c": float(c[4]), "v": float(c[5])} for c in raw]

def dt(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

def ema(vals, n):
    k = 2 / (n + 1); out = []; e = None
    for v in vals:
        e = v if e is None else v * k + e * (1 - k)
        out.append(e)
    return out

def sma(vals, n):
    return [sum(vals[max(0, i - n + 1):i + 1]) / len(vals[max(0, i - n + 1):i + 1]) for i in range(len(vals))]

def rsi(closes, n=14):
    out = [None] * len(closes)
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0)); losses.append(max(-d, 0))
    for i in range(n, len(closes)):
        ag = sum(gains[i - n:i]) / n; al = sum(losses[i - n:i]) / n
        out[i] = 100 - 100 / (1 + ag / al) if al else 100.0
    return out

def atr(candles, n=14):
    trs = []
    for i, c in enumerate(candles):
        if i == 0:
            trs.append(c["h"] - c["l"])
        else:
            p = candles[i - 1]["c"]
            trs.append(max(c["h"] - c["l"], abs(c["h"] - p), abs(c["l"] - p)))
    return sma(trs, n)

def body(c):
    return c["c"] - c["o"]

def swing_highs(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["h"] == max(x["h"] for x in candles[i - w:i + w + 1])]

def swing_lows(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["l"] == min(x["l"] for x in candles[i - w:i + w + 1])]

def backtest_ema_cross(candles, fast, slow, fee=0.001, slip=0.0005, start=None, end=None):
    closes = [c["c"] for c in candles]
    ef, es = ema(closes, fast), ema(closes, slow)
    trades = []
    pos = None
    lo = start or slow + 1
    hi = end or len(candles)
    for i in range(lo, hi):
        if ef[i - 1] <= es[i - 1] and ef[i] > es[i] and pos is None:
            pos = {"entry": closes[i], "i": i}
        elif ef[i - 1] >= es[i - 1] and ef[i] < es[i] and pos is not None:
            ex = closes[i]
            net = (ex - pos["entry"]) / pos["entry"] - 2 * (fee + slip)
            trades.append(round(net * 100, 2)); pos = None
    if pos is not None:
        net = (closes[hi - 1] - pos["entry"]) / pos["entry"] - 2 * (fee + slip)
        trades.append(round(net * 100, 2))
    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]
    eq, peak, mdd = 0.0, 0.0, 0.0
    for t in trades:
        eq += t; peak = max(peak, eq); mdd = max(mdd, peak - eq)
    return {"trades": len(trades), "wins": len(wins),
            "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(trades), 2),
            "profit_factor": (round(sum(wins) / abs(sum(losses)), 2) if losses
                              else ("inf (tanpa loss)" if wins else 0)),
            "max_dd_pct": round(mdd, 2)}

def rsi_mr_backtest(candles, n, start=None, end=None):
    closes = [c["c"] for c in candles]
    r = rsi(closes, n)
    trades = []
    pos = None
    lo = start or n + 2
    hi = end or len(candles)
    for i in range(lo, hi):
        if r[i - 1] is not None and r[i] is not None:
            if r[i - 1] <= 30 < r[i] and pos is None:
                pos = {"entry": closes[i], "i": i}
            elif r[i - 1] < 70 <= r[i] and pos is not None:
                net = (closes[i] - pos["entry"]) / pos["entry"] - 2 * 0.0015
                trades.append(round(net * 100, 2)); pos = None
    if pos is not None:
        net = (closes[hi - 1] - pos["entry"]) / pos["entry"] - 2 * 0.0015
        trades.append(round(net * 100, 2))
    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]
    return {"n": len(trades), "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(trades), 2),
            "profit_factor": (round(sum(wins) / abs(sum(losses)), 2) if losses
                              else ("inf (tanpa loss)" if wins else 0))}

def donchian_backtest(candles, n=20, fee=0.001, slip=0.0005, start=None, end=None):
    highs = [c["h"] for c in candles]; lows = [c["l"] for c in candles]; closes = [c["c"] for c in candles]
    trades = []; pos = None
    lo = start or n + 1; hi = end or len(candles)
    for i in range(lo, hi):
        if pos is None and closes[i] > max(highs[i - n:i]):
            pos = {"entry": closes[i], "i": i}
        elif pos is not None and closes[i] < min(lows[i - n:i]):
            net = (closes[i] - pos["entry"]) / pos["entry"] - 2 * (fee + slip)
            trades.append(round(net * 100, 2)); pos = None
    if pos is not None:
        trades.append(round(((closes[hi - 1] - pos["entry"]) / pos["entry"] - 2 * (fee + slip)) * 100, 2))
    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]
    return {"n": len(trades), "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(trades), 2),
            "profit_factor": (round(sum(wins) / abs(sum(losses)), 2) if losses
                              else ("inf (tanpa loss)" if wins else 0))}

def year_idx(candles, year):
    idx = [i for i, c in enumerate(candles)
           if datetime.datetime.fromtimestamp(c["t"] / 1000, datetime.timezone.utc).year == year]
    return (min(idx), max(idx) + 1) if idx else (None, None)

def corr(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 3) if den else 0
