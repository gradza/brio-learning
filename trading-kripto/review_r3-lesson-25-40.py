"""Ronde 3 (review round 2) Hari-3 Trading Kripto — latihan BARU, slice berbeda dari Ronde 2.
Data: klines Binance s.d. 19 Nov 2026 (crash 20-21 Nov dikecualikan). Stdlib saja.
"""
import json, os, datetime

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
def load(sym, tf):
    with open(os.path.join(D, f"{sym.lower()}_{tf}.json")) as f:
        raw = json.load(f)
    return [{"t": int(c[0]), "o": float(c[1]), "h": float(c[2]), "l": float(c[3]),
             "c": float(c[4]), "v": float(c[5])} for c in raw]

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

def macd(closes):
    e12, e26 = ema(closes, 12), ema(closes, 26)
    line = [a - b for a, b in zip(e12, e26)]
    sig = ema(line, 9)
    return line, sig, [a - b for a, b in zip(line, sig)]

def atr(candles, n=14):
    trs = []
    for i, c in enumerate(candles):
        if i == 0:
            trs.append(c["h"] - c["l"])
        else:
            p = candles[i - 1]["c"]
            trs.append(max(c["h"] - c["l"], abs(c["h"] - p), abs(c["l"] - p)))
    return sma(trs, n)

def is_hammer(c):
    body = abs(c["c"] - c["o"]); rng = c["h"] - c["l"]
    if rng == 0 or body == 0:
        return False
    lower = min(c["o"], c["c"]) - c["l"]; upper = c["h"] - max(c["o"], c["c"])
    return lower >= 2 * body and upper <= body * 0.5 and body / rng <= 0.45

def is_inv_hammer(c):
    body = abs(c["c"] - c["o"]); rng = c["h"] - c["l"]
    if rng == 0 or body == 0:
        return False
    upper = c["h"] - max(c["o"], c["c"]); lower = min(c["o"], c["c"]) - c["l"]
    return upper >= 2 * body and lower <= body * 0.5 and body / rng <= 0.45

def swing_highs(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["h"] == max(c["h"] for c in candles[i - w:i + w + 1])]

def swing_lows(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["l"] == min(c["l"] for c in candles[i - w:i + w + 1])]

SOL1d = load("SOLUSDT", "1d"); SOL4h = load("SOLUSDT", "4h"); SOL1h = load("SOLUSDT", "1h")
SOL15 = load("SOLUSDT", "15m"); SOL5 = load("SOLUSDT", "5m")
BTC1d = load("BTCUSDT", "1d"); BTC4h = load("BTCUSDT", "4h"); BTC1h = load("BTCUSDT", "1h")
ETH1d = load("ETHUSDT", "1d")
OUT = {}
print("DATA OK")

# ---- R3-L25: hammer/inv-hammer SOL 4h (TF baru) + 1 palsu tanpa zona ----
def r3_l25():
    closes = [c["c"] for c in SOL4h]; e50 = ema(closes, 50)
    sl = swing_lows(SOL4h)
    res = {"hammer": [], "inv_hammer": [], "palsu": []}
    for i, c in enumerate(SOL4h):
        if i < 50 or i + 3 >= len(SOL4h):
            continue
        down = closes[i] < e50[i]
        near_sup = any(abs(c["l"] - SOL4h[j]["l"]) / c["l"] <= 0.01 for j in sl if j < i)
        stop = c["l"] * 0.999; risk = c["c"] - stop
        nxt = SOL4h[i + 1:i + 4]
        hit_s = any(x["l"] <= stop for x in nxt)
        hit_t = any(x["h"] >= c["c"] + 2 * risk for x in nxt)
        rec = {"date": dt(c["t"]), "downtrend": down, "near_support": near_sup,
               "confirm": SOL4h[i + 1]["c"] > c["c"],
               "R": 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0)}
        if is_hammer(c) and down and near_sup and len(res["hammer"]) < 2:
            res["hammer"].append(rec)
        elif is_inv_hammer(c) and down and near_sup and len(res["inv_hammer"]) < 2:
            res["inv_hammer"].append(rec)
        elif is_hammer(c) and not near_sup and len(res["palsu"]) < 1:
            res["palsu"].append(rec)
        if len(res["hammer"]) == 2 and len(res["inv_hammer"]) == 2 and res["palsu"]:
            break
    print("R3-L25 SOL 4h:", json.dumps(res))
    return res
OUT["R3_L25"] = r3_l25()

# ---- R3-L26: SOL 4h — 1 level menahan + 1 level gagal (Fib window penuh) ----
def r3_l26():
    hi = max(c["h"] for c in SOL4h); lo = min(c["l"] for c in SOL4h)
    fib = {"swing_high": round(hi, 2), "swing_low": round(lo, 2),
           "fib_50": round(hi - 0.5 * (hi - lo), 2), "fib_618": round(hi - 0.618 * (hi - lo), 2)}
    res = {"fib": fib, "contoh": []}
    for lv in [90, 75]:
        touches = [i for i, c in enumerate(SOL4h) if c["l"] <= lv <= c["h"]]
        # contoh menahan: candle menyentuh lalu close di atas level + candle berikut naik
        # contoh gagal: close di bawah level lalu tidak kembali dalam 3 candle
        menahan = gagal = None
        for i in touches:
            if i + 3 >= len(SOL4h):
                continue
            if menahan is None and SOL4h[i]["c"] > lv and SOL4h[i + 1]["c"] > SOL4h[i]["c"]:
                menahan = {"date": dt(SOL4h[i]["t"]), "close": round(SOL4h[i]["c"], 2)}
            if gagal is None and SOL4h[i]["c"] < lv and all(SOL4h[j]["c"] < lv for j in range(i + 1, i + 4)):
                gagal = {"date": dt(SOL4h[i]["t"]), "close": round(SOL4h[i]["c"], 2)}
            if menahan and gagal:
                break
        res["contoh"].append({"level": lv, "touches": len(touches),
                              "menahan": menahan, "gagal": gagal,
                              "jarak_fib618_pct": round(abs(lv - fib["fib_618"]) / lv * 100, 2)})
    print("R3-L26 SOL 4h:", json.dumps(res))
    return res
OUT["R3_L26"] = r3_l26()

# ---- R3-L27: sweep SOL 15m (TF baru) — 1 up + 1 down ----
def r3_l27():
    sh, sl = swing_highs(SOL15), swing_lows(SOL15)
    out = {"sweep_up": None, "sweep_down": None}
    for a in sh:
        lvl = SOL15[a]["h"]
        for k in range(a + 1, min(a + 20, len(SOL15))):
            c = SOL15[k]
            if c["h"] > lvl and c["c"] < lvl:
                out["sweep_up"] = {"level": round(lvl, 2), "date": dt(c["t"]),
                    "sweep_pct": round((c["h"] - lvl) / lvl * 100, 2),
                    "reversal_3c": SOL15[k + 3]["c"] < c["c"] if k + 3 < len(SOL15) else None}
                break
        if out["sweep_up"]:
            break
    for a in sl:
        lvl = SOL15[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL15))):
            c = SOL15[k]
            if c["l"] < lvl and c["c"] > lvl:
                out["sweep_down"] = {"level": round(lvl, 2), "date": dt(c["t"]),
                    "sweep_pct": round((lvl - c["l"]) / lvl * 100, 2),
                    "reversal_3c": SOL15[k + 3]["c"] > c["c"] if k + 3 < len(SOL15) else None}
                break
        if out["sweep_down"]:
            break
    print("R3-L27 SOL 15m:", json.dumps(out))
    return out
OUT["R3_L27"] = r3_l27()

# ---- R3-L28: RSI SOL 4h — 2x >70 lanjut naik + 2x <30 lanjut turun ----
def r3_l28():
    closes = [c["c"] for c in SOL4h]
    r = rsi(closes)
    over = [i for i, x in enumerate(r) if x is not None and x > 70]
    under = [i for i, x in enumerate(r) if x is not None and x < 30]
    def runs(idxs):
        out = []
        for i in idxs:
            if out and i - out[-1][-1] <= 2:
                out[-1].append(i)
            else:
                out.append([i])
        return out
    res = {"over70": [], "under30": []}
    for g in runs(over)[:2]:
        s = g[0]
        chg = (closes[min(s + 5, len(closes) - 1)] - closes[s]) / closes[s] * 100
        res["over70"].append({"start": dt(SOL4h[s]["t"]), "durasi": len(g),
                              "rsi": round(r[s], 1), "chg_5c_pct": round(chg, 2)})
    for g in runs(under)[:2]:
        s = g[0]
        chg = (closes[min(s + 5, len(closes) - 1)] - closes[s]) / closes[s] * 100
        res["under30"].append({"start": dt(SOL4h[s]["t"]), "durasi": len(g),
                               "rsi": round(r[s], 1), "chg_5c_pct": round(chg, 2)})
    print("R3-L28 SOL 4h:", json.dumps(res))
    return res
OUT["R3_L28"] = r3_l28()

# ---- R3-L29: 2 setup SOL 1h arah berlawanan (awal Nov) + biaya geser SL ----
def r3_l29():
    a = atr(SOL1h)
    sh, sl = swing_highs(SOL1h), swing_lows(SOL1h)
    # ambil swing di awal window (awal Nov) — slice baru vs Ronde 2 (19 Nov)
    setups = []
    for idx, typ in [(sl[0], "long"), (sh[0], "short")]:
        c = SOL1h[idx]
        buf = 0.5 * a[idx]
        if typ == "long":
            entry = c["c"]; stop = c["l"] - buf; risk = entry - stop
            nxt = SOL1h[idx + 1:idx + 6]
            hit_s = any(x["l"] <= stop for x in nxt)
            hit_t = any(x["h"] >= entry + 2 * risk for x in nxt)
        else:
            entry = c["c"]; stop = c["h"] + buf; risk = stop - entry
            nxt = SOL1h[idx + 1:idx + 6]
            hit_s = any(x["h"] >= stop for x in nxt)
            hit_t = any(x["l"] <= entry - 2 * risk for x in nxt)
        qty = 50 / risk
        setups.append({"type": typ, "date": dt(c["t"]), "entry": round(entry, 2),
            "stop": round(stop, 2), "risk_usd_per_unit": round(risk, 2),
            "qty_0_5pct": round(qty, 2),
            "R_5candle": 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0),
            "rugi_jika_sl_digeser_1atr_usd": round(50 * (risk + a[idx]) / risk, 2)})
    print("R3-L29 SOL 1h:", json.dumps(setups))
    return setups
OUT["R3_L29"] = r3_l29()

# ---- R3-L30: zona H4 SOL + M15, 4 contoh ----
def r3_l30():
    sh4, sl4 = swing_highs(SOL4h), swing_lows(SOL4h)
    # 4 contoh: 2 demand + 2 supply dari H4, cek konfirmasi M15 di dekatnya
    out = []
    for lvl, kind in [(SOL4h[i]["l"], "demand") for i in sl4[-2:]] + \
                     [(SOL4h[i]["h"], "supply") for i in sh4[-2:]]:
        rej = sum(1 for c in SOL15 if abs(c["l"] - lvl) / lvl <= 0.005 and c["c"] > c["o"]) if kind == "demand" \
            else sum(1 for c in SOL15 if abs(c["h"] - lvl) / lvl <= 0.005 and c["c"] < c["o"])
        brk = sum(1 for c in SOL15 if (c["c"] < lvl * 0.995 if kind == "demand" else c["c"] > lvl * 1.005))
        out.append({"kind": kind, "level": round(lvl, 2), "m15_rejection": rej, "m15_break_close": brk})
    print("R3-L30 SOL H4/M15:", json.dumps(out))
    return out
OUT["R3_L30"] = r3_l30()

# ---- R3-L31: EMA 20/50 vs 12/34, SOL 1h, 5 sinyal, kotor vs bersih ----
def r3_l31():
    closes = [c["c"] for c in SOL1h]
    a = atr(SOL1h)
    def backtest(fast, slow):
        ef, es = ema(closes, fast), ema(closes, slow)
        trades = []
        for i in range(1, len(closes) - 1):
            if ef[i - 1] <= es[i - 1] and ef[i] > es[i]:
                entry = closes[i]
                # keluar saat cross balik atau 10 candle
                out_i, res = None, None
                for k in range(i + 1, min(i + 11, len(closes))):
                    if ef[k] < es[k]:
                        out_i, res = k, (closes[k] - entry) / entry * 100
                        break
                if out_i is None:
                    out_i = min(i + 10, len(closes) - 1)
                    res = (closes[out_i] - entry) / entry * 100
                hold_h = out_i - i
                # biaya: fee 0.06+0.06 + slippage 0.05+0.05 + funding 0.01%/8h
                cost_pct = 0.0006 + 0.0006 + 0.0005 + 0.0005 + 0.0001 * (hold_h / 8)
                # R dihitung terhadap risiko 0,5% modal per trade -> R = (return% - cost%) / 0,5%
                gross_R = res / 0.5
                net_R = (res - cost_pct * 100) / 0.5
                trades.append({"date": dt(SOL1h[i]["t"]), "gross_R": round(gross_R, 2),
                               "net_R": round(net_R, 2), "hold_h": hold_h})
            if len(trades) >= 5:
                break
        return trades
    t2050 = backtest(20, 50)
    t1234 = backtest(12, 34)
    tot = lambda ts: round(sum(t["net_R"] for t in ts), 2)
    print("R3-L31 SOL 1h EMA20/50 total net R:", tot(t2050), "| EMA12/34:", tot(t1234))
    for t in t2050:
        print("   20/50:", t)
    for t in t1234:
        print("   12/34:", t)
    return {"EMA20_50": t2050, "EMA12_34": t1234,
            "total_net_R_20_50": tot(t2050), "total_net_R_12_34": tot(t1234)}
OUT["R3_L31"] = r3_l31()

# ---- R3-L32: 3 setup SOL 1h — Analyst + Risk, >=1 veto + >=1 lolos ----
def r3_l32():
    a = atr(SOL1h)
    closes = [c["c"] for c in SOL1h]; e50 = ema(closes, 50)
    i = len(SOL1h) - 1
    c = SOL1h[i]
    # 3 kandidat di sekitar harga akhir (19 Nov): long demand, short supply, long breakout
    kands = [
        {"nama": "Long demand 72.10", "side": "long", "entry": 73.5, "stop": 71.9, "target": 77.0},
        {"nama": "Short supply 75.65", "side": "short", "entry": 74.8, "stop": 76.2, "target": 71.5},
        {"nama": "Long breakout 75.65", "side": "long", "entry": 75.8, "stop": 74.6, "target": 76.5},
    ]
    res = []
    for s in kands:
        risk = abs(s["entry"] - s["stop"]); rr = abs(s["target"] - s["entry"]) / risk
        qty = 50 / risk
        veto = []
        if rr < 2.0:
            veto.append(f"R:R {rr:.2f} < 1:2")
        if risk / s["entry"] > 0.02:
            veto.append("jarak stop > 2% harga")
        if s["side"] == "long" and closes[i] < e50[i]:
            veto.append("long melawan tren 1h (di bawah EMA50)")
        res.append({**s, "rr": round(rr, 2), "qty_0_5pct": round(qty, 2),
                    "keputusan": "VETO" if veto else "LOLOS", "alasan": veto})
    print("R3-L32 SOL 1h:", json.dumps(res))
    return res
OUT["R3_L32"] = r3_l32()

# ---- R3-L33: shooting star + hanging man SOL 4h ----
def r3_l33():
    closes = [c["c"] for c in SOL4h]; e50 = ema(closes, 50)
    sh = swing_highs(SOL4h)
    valid, ditolak = [], []
    for i, c in enumerate(SOL4h):
        if not is_inv_hammer(c) or i < 50 or i + 2 >= len(SOL4h):
            continue
        up = closes[i] > e50[i]
        near_res = any(abs(c["h"] - SOL4h[j]["h"]) / c["h"] <= 0.01 for j in sh if j < i)
        conf = SOL4h[i + 1]["c"] < c["c"]
        rec = {"date": dt(c["t"]), "uptrend": up, "near_resistance": near_res, "confirm": conf}
        if up and near_res and len(valid) < 2:
            valid.append(rec)
        elif len(ditolak) < 2:
            ditolak.append(rec)
        if len(valid) == 2 and len(ditolak) == 2:
            break
    print("R3-L33 SOL 4h valid:", json.dumps(valid), "ditolak:", json.dumps(ditolak))
    return {"valid": valid, "ditolak": ditolak}
OUT["R3_L33"] = r3_l33()

# ---- R3-L34: flip BTC 1d + ETH 1d — 2 berhasil + 1 gagal ----
def r3_l34():
    out = {"berhasil": [], "gagal": []}
    for candles, sym in [(BTC1d, "BTC"), (ETH1d, "ETH")]:
        sh, sl = swing_highs(candles), swing_lows(candles)
        for a in sh:
            lvl = candles[a]["h"]
            for b in sl:
                if b <= a:
                    continue
                if abs(candles[b]["l"] - lvl) / lvl <= 0.004:
                    retest = any(candles[k]["l"] <= lvl * 1.002 and candles[k]["c"] > lvl
                                 for k in range(b + 1, min(b + 6, len(candles))))
                    rec = {"simbol": sym, "resistance": dt(candles[a]["t"]),
                           "level": round(lvl, 2), "support": dt(candles[b]["t"]),
                           "retest_bounce": retest}
                    (out["berhasil"] if retest else out["gagal"]).append(rec)
                    break
            if len(out["berhasil"]) >= 2 and len(out["gagal"]) >= 1:
                break
        if len(out["berhasil"]) >= 2 and len(out["gagal"]) >= 1:
            break
    print("R3-L34 BTC/ETH 1d:", json.dumps(out))
    return out
OUT["R3_L34"] = r3_l34()

# ---- R3-L35: sweep SOL 15m — 1 berhasil + 1 gagal ----
def r3_l35():
    sl = swing_lows(SOL15)
    berhasil = gagal = None
    for a in sl:
        lvl = SOL15[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL15))):
            c = SOL15[k]
            if c["l"] < lvl and c["c"] > lvl:
                nxt = SOL15[k + 1:k + 4]
                naik = any(x["c"] > c["c"] for x in nxt)
                rec = {"level": round(lvl, 2), "date": dt(c["t"]),
                       "wick_low": round(c["l"], 2), "close": round(c["c"], 2)}
                if naik and berhasil is None:
                    berhasil = rec
                break
        if berhasil:
            break
    for a in sl:
        lvl = SOL15[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL15))):
            c = SOL15[k]
            if c["l"] < lvl and c["c"] < lvl and k + 3 < len(SOL15) and SOL15[k + 3]["c"] < lvl:
                gagal = {"level": round(lvl, 2), "date": dt(c["t"]),
                         "wick_low": round(c["l"], 2), "close": round(c["c"], 2)}
                break
        if gagal:
            break
    print("R3-L35 SOL 15m berhasil:", json.dumps(berhasil), "gagal:", json.dumps(gagal))
    return {"berhasil": berhasil, "gagal": gagal}
OUT["R3_L35"] = r3_l35()

# ---- R3-L36: MACD SOL 1h — 2 bullish + 2 bearish, incl. 1 palsu sideways ----
def r3_l36():
    closes = [c["c"] for c in SOL1h]
    line, sig, hist = macd(closes)
    e50 = ema(closes, 50)
    bull, bear = [], []
    for i in range(1, len(closes)):
        rng20 = (max(closes[max(0, i - 20):i]) - min(closes[max(0, i - 20):i])) / closes[i] * 100
        if line[i - 1] <= sig[i - 1] and line[i] > sig[i] and len(bull) < 2:
            bull.append({"date": dt(SOL1h[i]["t"]), "hist": round(hist[i], 2),
                         "di_atas_EMA50": closes[i] > e50[i], "range20_pct": round(rng20, 2)})
        if line[i - 1] >= sig[i - 1] and line[i] < sig[i] and len(bear) < 2:
            bear.append({"date": dt(SOL1h[i]["t"]), "hist": round(hist[i], 2),
                         "di_atas_EMA50": closes[i] > e50[i], "range20_pct": round(rng20, 2)})
        if len(bull) == 2 and len(bear) == 2:
            break
    print("R3-L36 SOL 1h bull:", json.dumps(bull), "bear:", json.dumps(bear))
    return {"bullish": bull, "bearish": bear}
OUT["R3_L36"] = r3_l36()

# ---- R3-L37: ladder SOL 1h — 2 gerakan >=2R, skenario A vs B ----
def r3_l37():
    a = atr(SOL1h)
    sh = swing_highs(SOL1h)
    out = []
    for s in sh:
        lvl = SOL1h[s]["h"]
        for k in range(s + 1, min(s + 30, len(SOL1h))):
            if SOL1h[k]["c"] > lvl:
                entry = SOL1h[k]["c"]; stop = entry - 1.5 * a[k]; risk = entry - stop
                tp1, tp2 = entry + risk, entry + 2 * risk
                hit1 = hit2 = None; peak = None; be_hit = None
                for j in range(k + 1, min(k + 30, len(SOL1h))):
                    if hit1 is None and SOL1h[j]["h"] >= tp1:
                        hit1 = j
                    if hit1 is not None and hit2 is None and SOL1h[j]["h"] >= tp2:
                        hit2 = j
                        peak = max(x["h"] for x in SOL1h[j:min(j + 10, len(SOL1h))])
                    if hit1 is not None and hit2 is None and SOL1h[j]["l"] <= entry:
                        be_hit = j
                if hit1 is None:
                    continue
                if hit2 is not None:
                    cont = (peak - tp2) / risk if peak else 0
                    res = {"date": dt(SOL1h[k]["t"]), "entry": round(entry, 2),
                           "tp1": round(tp1, 2), "tp2": round(tp2, 2),
                           "skenario": "A_mencapai_TP2",
                           "all_out_tp2_R": 2.0,
                           "ladder_R": round(0.5 * 1 + 0.3 * 2 + 0.2 * min(cont, 2.0), 2),
                           "no_partial_R": round(min(cont, 2.0), 2)}
                else:
                    res = {"date": dt(SOL1h[k]["t"]), "entry": round(entry, 2),
                           "tp1": round(tp1, 2), "tp2": round(tp2, 2),
                           "skenario": "B_hanya_TP1_lalu_BE",
                           "all_out_tp2_R": 0.0,
                           "ladder_R": 0.5,
                           "no_partial_R": 0.0}
                out.append(res)
                break
        if len(out) >= 2:
            break
    print("R3-L37 SOL 1h ladder:", json.dumps(out))
    return out
OUT["R3_L37"] = r3_l37()

# ---- R3-L38: CHoCH SOL M5 — 2 long + 2 short, >=1 ditolak ----
def r3_l38():
    closes = [c["c"] for c in SOL5]
    vols = [c["v"] for c in SOL5]
    va20 = sma(vols, 20)
    sh, sl = swing_highs(SOL5), swing_lows(SOL5)
    longs, shorts, ditolak = [], [], []
    for b in sh:
        lvl = SOL5[b]["h"]
        for k in range(b + 1, min(b + 12, len(SOL5))):
            if SOL5[k]["c"] > lvl:
                engulf = SOL5[k]["c"] > SOL5[k]["o"] and SOL5[k]["c"] > SOL5[k - 1]["o"]
                vol_ok = SOL5[k]["v"] > va20[k]
                rec = {"date": dt(SOL5[k]["t"]), "broke": round(lvl, 2),
                       "engulfing": engulf, "vol_ok": vol_ok,
                       "vol": round(SOL5[k]["v"], 1), "vol_avg20": round(va20[k], 1)}
                if engulf and vol_ok and len(longs) < 2:
                    longs.append(rec)
                elif len(ditolak) < 1:
                    ditolak.append(rec)
                break
        if len(longs) >= 2 and ditolak:
            break
    for b in sl:
        lvl = SOL5[b]["l"]
        for k in range(b + 1, min(b + 12, len(SOL5))):
            if SOL5[k]["c"] < lvl:
                engulf = SOL5[k]["c"] < SOL5[k]["o"] and SOL5[k]["c"] < SOL5[k - 1]["o"]
                vol_ok = SOL5[k]["v"] > va20[k]
                rec = {"date": dt(SOL5[k]["t"]), "broke": round(lvl, 2),
                       "engulfing_bearish": engulf, "vol_ok": vol_ok,
                       "vol": round(SOL5[k]["v"], 1), "vol_avg20": round(va20[k], 1)}
                if engulf and vol_ok and len(shorts) < 2:
                    shorts.append(rec)
                break
        if len(shorts) >= 2:
            break
    print("R3-L38 SOL M5 long:", json.dumps(longs), "short:", json.dumps(shorts), "ditolak:", json.dumps(ditolak))
    return {"long": longs, "short": shorts, "ditolak": ditolak}
OUT["R3_L38"] = r3_l38()

# ---- R3-L39: Bar Replay SOL 4h — 2 sinyal, valid vs look-ahead ----
def r3_l39():
    # Sinyal A: breakout swing high yang baru diketahui setelah close (valid).
    # Sinyal B: sinyal "Zigzag-like" — titik terendah yang baru terbentuk setelah harga naik
    # (repaint): di chart lengkap terlihat sempurna, tapi di Replay tidak bisa diketahui saat itu.
    sh, sl = swing_highs(SOL4h), swing_lows(SOL4h)
    out = []
    for s in sh:
        lvl = SOL4h[s]["h"]
        for k in range(s + 1, min(s + 15, len(SOL4h))):
            if SOL4h[k]["c"] > lvl:
                out.append({"sinyal": "A_breakout_close", "date": dt(SOL4h[k]["t"]),
                            "level": round(lvl, 2), "close": round(SOL4h[k]["c"], 2),
                            "diketahui_saat_close": True,
                            "penilaian": "VALID — sinyal ada pada candle yang sudah tertutup"})
                break
        if out:
            break
    # sinyal B: swing low yang "terlihat" sebagai titik balik sempurna di chart lengkap,
    # tapi swing low baru terkonfirmasi 2 candle kemudian (w=2) — entry di low itu sendiri
    # adalah look-ahead karena saat low terbentuk, belum ada yang tahu itu low.
    for s in sl:
        lo = SOL4h[s]["l"]
        # entry "sempurna" di low, target 2R dengan stop 1 ATR — hitung hasil jika entry di low
        # vs jika entry setelah konfirmasi swing (2 candle kemudian, close lebih tinggi)
        a = atr(SOL4h)
        entry_naif = lo
        entry_benar = SOL4h[s + 2]["c"] if s + 2 < len(SOL4h) else lo
        out.append({"sinyal": "B_entry_di_swing_low", "date": dt(SOL4h[s]["t"]),
                    "low": round(lo, 2),
                    "entry_naif_di_low": round(entry_naif, 2),
                    "entry_setelah_konfirmasi_2c": round(entry_benar, 2),
                    "selisih_pct": round((entry_benar - entry_naif) / entry_naif * 100, 2),
                    "penilaian": "LOOK-AHEAD — swing low baru terkonfirmasi 2 candle kemudian; entry di low memakai info masa depan"})
        break
    print("R3-L39 SOL 4h:", json.dumps(out))
    return out
OUT["R3_L39"] = r3_l39()

# ---- R3-L40: GrokBot JSON x2 SOL 1h — breakout + rejection, engine kaku ----
def r3_l40():
    def engine(sig, harga_saat_ini):
        alasan = []
        for f in ["pair", "side", "entry", "stop_loss", "take_profit", "timeframe", "valid_until", "reason", "confidence"]:
            if sig.get(f) in (None, ""):
                alasan.append(f"field {f} kosong")
        if sig.get("stop_loss") and sig.get("take_profit"):
            rr = abs(sig["take_profit"] - sig["entry"]) / abs(sig["entry"] - sig["stop_loss"])
            if rr < 2.0:
                alasan.append(f"R:R {rr:.2f} < 2")
        if sig.get("entry") and abs(harga_saat_ini - sig["entry"]) / sig["entry"] > 0.008:
            alasan.append(f"harga sudah bergerak {abs(harga_saat_ini - sig['entry']) / sig['entry'] * 100:.2f}% dari entry (>0,8%)")
        if sig.get("stop_loss") and abs(sig["entry"] - sig["stop_loss"]) / sig["entry"] > 0.015:
            alasan.append("stop loss lebih lebar dari 1,5% entry")
        qty = 0.0
        if not alasan:
            qty = 50 / abs(sig["entry"] - sig["stop_loss"])
        return {"keputusan": "EKSEKUSI" if not alasan else "TOLAK",
                "alasan": alasan, "qty": round(qty, 2)}
    # momen 1: breakout supply 75,65 (SOL 1h, 19 Nov) — harga sudah bergerak jauh saat dievaluasi
    # momen 2: rejection di demand 72,10 — harga masih dekat entry
    sigs = [
        {"id": "A_breakout", "pair": "SOLUSDT", "side": "long", "entry": 75.8,
         "stop_loss": 74.6, "take_profit": 78.2, "timeframe": "1h",
         "valid_until": "2026-11-19T20:00:00Z", "reason": "breakout supply H1",
         "confidence": 0.88},
        {"id": "B_rejection", "pair": "SOLUSDT", "side": "long", "entry": 73.5,
         "stop_loss": 71.9, "take_profit": 77.0, "timeframe": "1h",
         "valid_until": "2026-11-19T23:00:00Z", "reason": "rejection demand H1 72.10",
         "confidence": 0.78},
    ]
    harga = {"A_breakout": 76.9, "B_rejection": 73.6}
    res = []
    for s in sigs:
        e = engine(s, harga[s["id"]])
        res.append({**s, **e, "harga_saat_evaluasi": harga[s["id"]]})
    print("R3-L40 SOL 1h GrokBot:", json.dumps(res))
    return res
OUT["R3_L40"] = r3_l40()

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_r3.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("REVIEW R3 SELESAI -> review_r3.json")
