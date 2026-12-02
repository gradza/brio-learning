"""Ronde 2 (review round) Hari-3 Trading Kripto — latihan baru di SOLUSDT.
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

def is_shooting_star(c):
    return is_inv_hammer(c)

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

# ---- R2-L25: 2 hammer + 2 inverted hammer SOL 1h, >=2 gagal ----
def r2_l25():
    res = {"hammer": [], "inv_hammer": []}
    closes = [c["c"] for c in SOL1h]; e50 = ema(closes, 50)
    for i, c in enumerate(SOL1h):
        if i < 50 or i + 3 >= len(SOL1h):
            continue
        down = closes[i] < e50[i]
        if is_hammer(c) and len(res["hammer"]) < 2:
            conf = SOL1h[i + 1]["c"] > c["c"]
            stop = c["l"] * 0.999; risk = c["c"] - stop
            nxt = SOL1h[i + 1:i + 4]
            hit_s = any(x["l"] <= stop for x in nxt)
            hit_t = any(x["h"] >= c["c"] + 2 * risk for x in nxt)
            res["hammer"].append({"date": dt(c["t"]), "downtrend": down,
                "confirm": conf, "R": 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0)})
        if is_inv_hammer(c) and len(res["inv_hammer"]) < 2:
            conf = SOL1h[i + 1]["c"] > c["c"]
            stop = c["l"] * 0.999; risk = c["c"] - stop
            nxt = SOL1h[i + 1:i + 4]
            hit_s = any(x["l"] <= stop for x in nxt)
            hit_t = any(x["h"] >= c["c"] + 2 * risk for x in nxt)
            res["inv_hammer"].append({"date": dt(c["t"]), "downtrend": down,
                "confirm": conf, "R": 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0)})
        if len(res["hammer"]) == 2 and len(res["inv_hammer"]) == 2:
            break
    print("R2-L25 SOL 1h:", json.dumps(res))
    return res
OUT["R2_L25"] = r2_l25()

# ---- R2-L26: level psikologis SOL 4h $150/$200/$250 + Fib confluence ----
def fib_levels(candles):
    hi = max(c["h"] for c in candles[-60:]); lo = min(c["l"] for c in candles[-60:])
    return {"swing_high": round(hi, 2), "swing_low": round(lo, 2),
            "fib_618": round(hi - 0.618 * (hi - lo), 2), "fib_786": round(hi - 0.786 * (hi - lo), 2)}
def r2_l26():
    fb = fib_levels(SOL4h)
    res = {"fib": fb, "moments": []}
    for lv in [150, 200, 250]:
        touches = [i for i, c in enumerate(SOL4h) if c["l"] <= lv <= c["h"]]
        near_fib = min(abs(lv - fb["fib_618"]), abs(lv - fb["fib_786"])) / lv * 100
        res["moments"].append({"level": lv, "touches": len(touches),
            "first_touch": dt(SOL4h[touches[0]]["t"]) if touches else None,
            "last_touch": dt(SOL4h[touches[-1]]["t"]) if touches else None,
            "dist_to_fib_pct": round(near_fib, 2)})
    print("R2-L26 SOL 4h:", json.dumps(res))
    return res
OUT["R2_L26"] = r2_l26()

# ---- R2-L27: sweep SOL 1h: 2 up + 2 down + 1 gagal (breakout valid) ----
def r2_l27():
    sh, sl = swing_highs(SOL1h), swing_lows(SOL1h)
    sweeps, failed = [], []
    for a in sh:
        lvl = SOL1h[a]["h"]
        for k in range(a + 1, min(a + 20, len(SOL1h))):
            c = SOL1h[k]
            if c["h"] > lvl and c["c"] < lvl:
                sweeps.append({"type": "up", "level": round(lvl, 2),
                    "date": dt(c["t"]), "sweep_pct": round((c["h"] - lvl) / lvl * 100, 2)})
                break
            if c["c"] > lvl and k > a + 3:
                failed.append({"type": "breakout_bukan_sweep", "level": round(lvl, 2),
                    "date": dt(c["t"])})
                break
        if len([s for s in sweeps if s["type"] == "up"]) >= 2 and failed:
            break
    for a in sl:
        lvl = SOL1h[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL1h))):
            c = SOL1h[k]
            if c["l"] < lvl and c["c"] > lvl:
                sweeps.append({"type": "down", "level": round(lvl, 2),
                    "date": dt(c["t"]), "sweep_pct": round((lvl - c["l"]) / lvl * 100, 2)})
                break
        if len([s for s in sweeps if s["type"] == "down"]) >= 2:
            break
    print("R2-L27 SOL 1h sweeps:", json.dumps(sweeps), "gagal:", json.dumps(failed[:1]))
    return {"sweeps": sweeps, "failed_breakout": failed[:1]}
OUT["R2_L27"] = r2_l27()

# ---- R2-L28: RSI SOL 1h: 2x >70, 2x <30; skenario lawan vs ikut momentum ----
def r2_l28():
    closes = [c["c"] for c in SOL1h]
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
        return [(g[0], g[-1], len(g)) for g in out]
    ro, ru = runs(over), runs(under)
    ex = []
    for s, e, n in ro[:2] + ru[:2]:
        # skenario: (a) melawan momentum saat RSI sentuh ekstrem, (b) ikut momentum setelah pullback
        # ukur hasil 10 candle kemudian (paper, arah berlawanan vs searah tren)
        i = s
        chg10 = (closes[min(i + 10, len(closes) - 1)] - closes[i]) / closes[i] * 100
        ex.append({"start": dt(SOL1h[s]["t"]), "durasi_candle": n,
                   "rsi_start": round(r[s], 1), "zona": ">70" if r[s] > 70 else "<30",
                   "chg_10c_pct": round(chg10, 2)})
    print("R2-L28 SOL 1h RSI runs >70:", ro[:3], "<30:", ru[:3])
    print("   contoh:", json.dumps(ex))
    return {"runs_over70": ro[:3], "runs_under30": ru[:3], "contoh": ex}
OUT["R2_L28"] = r2_l28()

# ---- R2-L29: 3 swing SOL 1h (2 long 1 short), SL luar swing + 0.5 ATR, risiko 0,5% ----
def r2_l29():
    a = atr(SOL1h)
    sh, sl = swing_highs(SOL1h), swing_lows(SOL1h)
    setups = []
    for idx, typ in [(sl[-2], "long"), (sl[-1], "long"), (sh[-1], "short")]:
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
        # godaan: geser SL 1 ATR menjauh -> risiko baru
        risk_geser = risk + a[idx]
        setups.append({"type": typ, "date": dt(c["t"]), "entry": round(entry, 2),
            "stop": round(stop, 2), "risk_usd_per_unit": round(risk, 2),
            "qty_0_5pct": round(qty, 2), "R_5candle": 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0),
            "risiko_jika_sl_digeser_1atr_usd": round(50 * risk_geser / risk, 2)})
    print("R2-L29 SOL 1h:", json.dumps(setups))
    return setups
OUT["R2_L29"] = r2_l29()

# ---- R2-L30: zona H1 SOL + konfirmasi M5 ----
def r2_l30():
    sh1, sl1 = swing_highs(SOL1h)[-2:], swing_lows(SOL1h)[-2:]
    zones = {"demand_H1": [round(SOL1h[i]["l"], 2) for i in sl1],
             "supply_H1": [round(SOL1h[i]["h"], 2) for i in sh1]}
    # konfirmasi M5: rejection wick / breakout+retest di dekat zona demand terakhir
    lvl = zones["demand_H1"][-1]
    rej = [i for i, c in enumerate(SOL5) if abs(c["l"] - lvl) / lvl <= 0.01 and c["c"] > c["o"]]
    brk = [i for i, c in enumerate(SOL5) if c["c"] < lvl * 0.995]
    print("R2-L30 SOL: zona H1", zones, "| M5 rejection dekat demand:", len(rej),
          "| M5 close di bawah demand:", len(brk))
    return {"zones_H1": zones, "m5_rejection_count": len(rej), "m5_break_count": len(brk)}
OUT["R2_L30"] = r2_l30()

# ---- R2-L26 tambahan: level bulat yang RELEVAN untuk SOL (harga 67-90) ----
def r2_l26b():
    res = []
    for lv in [70, 75, 80, 85, 90]:
        touches = [i for i, c in enumerate(SOL4h) if c["l"] <= lv <= c["h"]]
        res.append({"level": lv, "touches": len(touches),
                    "first": dt(SOL4h[touches[0]]["t"]) if touches else None,
                    "last": dt(SOL4h[touches[-1]]["t"]) if touches else None})
    print("R2-L26b SOL 4h level relevan:", json.dumps(res))
    return res
OUT["R2_L26b"] = r2_l26b()

# ---- R2-L31: sweep parameter breakout SOL 1h, 5 trade terakhir, biaya jujur ----
def r2_l31():
    closes = [c["c"] for c in SOL1h]
    a = atr(SOL1h)
    # ambil 5 trade TERAKHIR (breakout di atas high 20 candle)
    all_tr = []
    for i in range(20, len(SOL1h) - 1):
        if closes[i] > max(c["h"] for c in SOL1h[i - 20:i]):
            all_tr.append(i)
    last5 = all_tr[-5:]
    out = []
    for i in last5:
        entry = SOL1h[i + 1]["o"] if i + 1 < len(SOL1h) else closes[i]
        sl_low = min(c["l"] for c in SOL1h[max(0, i - 10):i + 1])
        variants = {}
        for name, sl_mult, tp_mult in [("A_1xATR_2R", 1.0, 2.0), ("B_1.5xATR_3R", 1.5, 3.0), ("C_0.75xATR_1.5R", 0.75, 1.5)]:
            sl = entry - sl_mult * a[i]
            tp = entry + tp_mult * (entry - sl)
            # jalankan 30 candle ke depan
            res, hold_h = None, 0
            for k in range(i + 1, min(i + 31, len(SOL1h))):
                hold_h += 1
                if SOL1h[k]["l"] <= sl:
                    res = -1.0; break
                if SOL1h[k]["h"] >= tp:
                    res = tp_mult; break
            if res is None:
                res = (SOL1h[min(i + 30, len(SOL1h) - 1)]["c"] - entry) / (entry - sl)
            # biaya: fee 0.06% buka + 0.06% tutup + slippage 0.10% + funding 0.01%/8jam
            cost_pct = 0.0006 + 0.0006 + 0.0010 + 0.0001 * (hold_h / 8)
            risk_pct = (entry - sl) / entry
            net_R = res - cost_pct / risk_pct
            variants[name] = {"gross_R": round(res, 2), "net_R": round(net_R, 2),
                              "cost_R": round(cost_pct / risk_pct, 2), "hold_h": hold_h}
        out.append({"date": dt(SOL1h[i]["t"]), "entry": round(entry, 2), "variants": variants})
    tot = {v: round(sum(t["variants"][v]["net_R"] for t in out), 2) for v in ["A_1xATR_2R", "B_1.5xATR_3R", "C_0.75xATR_1.5R"]}
    print("R2-L31 SOL 1h 5 trade breakout, total net R:", tot)
    for t in out:
        print("   ", t["date"], t["variants"])
    return {"trades": out, "total_net_R": tot}
OUT["R2_L31"] = r2_l31()

# ---- R2-L32: audit veto RISK SOL 4h (long + short) ----
def r2_l32():
    a = atr(SOL4h)
    i = len(SOL4h) - 1
    c = SOL4h[i]
    setups = [
        {"nama": "SOL long demand 72.10", "side": "long", "entry": 73.5,
         "stop": 71.9, "target": 77.0},
        {"nama": "SOL short supply 75.65", "side": "short", "entry": 74.8,
         "stop": 76.2, "target": 71.5},
    ]
    res = []
    for s in setups:
        risk = abs(s["entry"] - s["stop"]); rr = abs(s["target"] - s["entry"]) / risk
        qty = 50 / risk
        veto = []
        if rr < 2.0:
            veto.append("R:R < 1:2")
        if risk / s["entry"] > 0.03:
            veto.append("jarak stop > 3% (ukuran posisi terlalu kecil / tidak efisien)")
        res.append({**s, "risk_pct_harga": round(risk / s["entry"] * 100, 2),
                    "rr": round(rr, 2), "qty_0_5pct": round(qty, 2),
                    "keputusan": "VETO" if veto else "LOLOS", "alasan_veto": veto})
    print("R2-L32 SOL 4h:", json.dumps(res))
    return res
OUT["R2_L32"] = r2_l32()

# ---- R2-L33: shooting star / hanging man SOL 1h: 2 valid + 2 tidak valid ----
def r2_l33():
    closes = [c["c"] for c in SOL1h]; e50 = ema(closes, 50)
    valid, invalid = [], []
    for i, c in enumerate(SOL1h):
        if not is_shooting_star(c) or i < 50 or i + 2 >= len(SOL1h):
            continue
        up = closes[i] > e50[i]
        near_res = any(abs(c["h"] - SOL1h[j]["h"]) / c["h"] <= 0.01 for j in swing_highs(SOL1h) if j < i)
        conf = SOL1h[i + 1]["c"] < c["c"]
        rec = {"date": dt(c["t"]), "uptrend": up, "near_resistance": near_res, "confirm": conf}
        if up and near_res and len(valid) < 2:
            valid.append(rec)
        elif len(invalid) < 2:
            invalid.append(rec)
        if len(valid) == 2 and len(invalid) == 2:
            break
    print("R2-L33 SOL 1h valid:", json.dumps(valid), "tidak valid:", json.dumps(invalid))
    return {"valid": valid, "invalid": invalid}
OUT["R2_L33"] = r2_l33()

# ---- R2-L34: S/R flip SOL 4h: 2 berhasil + 1 gagal ----
def r2_l34():
    sh, sl = swing_highs(SOL4h), swing_lows(SOL4h)
    ok, fail = [], []
    for a in sh:
        lvl = SOL4h[a]["h"]
        for b in sl:
            if b <= a:
                continue
            if abs(SOL4h[b]["l"] - lvl) / lvl <= 0.004:
                retest = any(SOL4h[k]["l"] <= lvl * 1.002 and SOL4h[k]["c"] > lvl
                             for k in range(b + 1, min(b + 6, len(SOL4h))))
                rec = {"resistance": dt(SOL4h[a]["t"]), "level": round(lvl, 2),
                       "support": dt(SOL4h[b]["t"]), "retest_bounce": retest}
                (ok if retest else fail).append(rec)
                break
        if len(ok) >= 2 and len(fail) >= 1:
            break
    print("R2-L34 SOL 4h flip berhasil:", json.dumps(ok), "gagal:", json.dumps(fail))
    return {"berhasil": ok, "gagal": fail}
OUT["R2_L34"] = r2_l34()

# ---- R2-L35: sweep + reclaim SOL 1h/15m ----
def r2_l35():
    sh, sl = swing_highs(SOL1h), swing_lows(SOL1h)
    sukses, gagal = None, None
    for a in sl:
        lvl = SOL1h[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL1h))):
            c = SOL1h[k]
            if c["l"] < lvl and c["c"] > lvl:
                # reclaim + struktur naik setelahnya?
                nxt = SOL1h[k + 1:k + 4]
                hh = any(x["c"] > c["c"] for x in nxt)
                sukses = {"level": round(lvl, 2), "sweep_date": dt(c["t"]),
                          "wick_low": round(c["l"], 2), "close_reclaim": round(c["c"], 2),
                          "lanjut_naik_3c": hh}
                break
        if sukses:
            break
    for a in sl:
        lvl = SOL1h[a]["l"]
        for k in range(a + 1, min(a + 20, len(SOL1h))):
            c = SOL1h[k]
            if c["l"] < lvl and c["c"] < lvl and k + 3 < len(SOL1h) and SOL1h[k + 3]["c"] < lvl:
                gagal = {"level": round(lvl, 2), "sweep_date": dt(c["t"]),
                         "wick_low": round(c["l"], 2), "close": round(c["c"], 2),
                         "terus_turun": True}
                break
        if gagal:
            break
    print("R2-L35 SOL 1h sweep berhasil:", json.dumps(sukses), "| gagal:", json.dumps(gagal))
    return {"berhasil": sukses, "gagal": gagal}
OUT["R2_L35"] = r2_l35()

# ---- R2-L36: MACD SOL 1h: 3 momen ----
def r2_l36():
    closes = [c["c"] for c in SOL1h]
    line, sig, hist = macd(closes)
    e50 = ema(closes, 50)
    moments = []
    for i in range(1, len(closes)):
        if line[i - 1] <= sig[i - 1] and line[i] > sig[i]:
            growing = hist[i] > hist[i - 1] > 0 or (hist[i - 1] <= 0 < hist[i])
            shrinking = hist[i] > 0 and hist[i] < hist[i - 1]
            kind = "cross_hist_mulai_membesar" if growing else ("cross_hist_mengecil" if shrinking else "cross_biasa")
            moments.append({"date": dt(SOL1h[i]["t"]), "kind": kind,
                            "tren_4h_up": closes[i] > e50[i], "hist": round(hist[i], 2)})
        if line[i - 1] >= sig[i - 1] and line[i] < sig[i]:
            moments.append({"date": dt(SOL1h[i]["t"]), "kind": "cross_bearish",
                            "tren_4h_up": closes[i] > e50[i], "hist": round(hist[i], 2)})
    # pilih 1 dari tiap jenis
    pick = {}
    for m in moments:
        pick.setdefault(m["kind"], m)
    print("R2-L36 SOL 1h MACD:", json.dumps(pick))
    return pick
OUT["R2_L36"] = r2_l36()

# ---- R2-L37: ladder SOL 4h — 2 contoh berlawanan ----
def r2_l37():
    # cari breakout swing high di SOL 4h, lalu amati 2R tercapai atau tidak + kelanjutan
    sh = swing_highs(SOL4h)
    a = atr(SOL4h)
    out = []
    for s in sh:
        lvl = SOL4h[s]["h"]
        for k in range(s + 1, min(s + 30, len(SOL4h))):
            if SOL4h[k]["c"] > lvl:
                entry = SOL4h[k]["c"]
                stop = entry - 1.5 * a[k]
                risk = entry - stop
                tp1, tp2 = entry + risk, entry + 2 * risk
                # skenario: (a) keluar semua di TP2, (b) ladder, (c) tahan sampai trailing/BE
                res = {"date": dt(SOL4h[k]["t"]), "entry": round(entry, 2),
                       "tp1": round(tp1, 2), "tp2": round(tp2, 2)}
                hit1 = hit2 = None
                peak_after_tp2 = None
                for j in range(k + 1, min(k + 30, len(SOL4h))):
                    if hit1 is None and SOL4h[j]["h"] >= tp1:
                        hit1 = j
                    if hit1 is not None and hit2 is None and SOL4h[j]["h"] >= tp2:
                        hit2 = j
                        peak_after_tp2 = max(x["h"] for x in SOL4h[j:min(j + 10, len(SOL4h))])
                    if hit1 is not None and hit2 is not None:
                        break
                if hit1 is None:
                    res["hasil"] = "tidak pernah sampai TP1 (-1R)"
                    res["skenario_R"] = {"all_out_tp2": 0.0, "ladder": -1.0, "hold": -1.0}
                elif hit2 is None:
                    res["hasil"] = "sampai TP1 lalu berbalik (ladder: +0.5R, hold: BE 0R)"
                    res["skenario_R"] = {"all_out_tp2": 0.0, "ladder": 0.5, "hold": 0.0}
                else:
                    cont = (peak_after_tp2 - tp2) / risk if peak_after_tp2 else 0
                    res["hasil"] = f"sampai TP2, lanjut ke +{cont:.1f}R di atas TP2"
                    res["skenario_R"] = {"all_out_tp2": 2.0,
                                         "ladder": round(0.5 * 1 + 0.3 * 2 + 0.2 * min(cont, 2.0), 2),
                                         "hold_trailing": round(min(cont, 2.0), 2)}
                out.append(res)
                break
        if len(out) >= 2:
            break
    print("R2-L37 SOL 4h ladder:", json.dumps(out))
    return out
OUT["R2_L37"] = r2_l37()

# ---- R2-L38: CHoCH SOL M5 — 2 valid + 2 palsu ----
def r2_l38():
    closes = [c["c"] for c in SOL5]
    vols = [c["v"] for c in SOL5]
    va20 = sma(vols, 20)
    sh, sl = swing_highs(SOL5), swing_lows(SOL5)
    valid, fake = [], []
    for b in sh:
        lvl = SOL5[b]["h"]
        for k in range(b + 1, min(b + 12, len(SOL5))):
            if SOL5[k]["c"] > lvl:
                engulf = SOL5[k]["c"] > SOL5[k]["o"] and SOL5[k]["c"] > SOL5[k - 1]["o"]
                vol_ok = SOL5[k]["v"] > va20[k]
                rec = {"date": dt(SOL5[k]["t"]), "broke": round(lvl, 2),
                       "close": round(SOL5[k]["c"], 2), "engulfing": engulf,
                       "vol_above_avg20": vol_ok, "vol": round(SOL5[k]["v"], 1),
                       "vol_avg20": round(va20[k], 1)}
                (valid if (engulf and vol_ok) else fake).append(rec)
                break
        if len(valid) >= 2 and len(fake) >= 2:
            break
    print("R2-L38 SOL M5 valid:", json.dumps(valid), "palsu:", json.dumps(fake))
    return {"valid": valid, "palsu": fake}
OUT["R2_L38"] = r2_l38()

# ---- R2-L39: look-ahead SOL 1h — 2 breakout, naif vs terkoreksi ----
def r2_l39():
    sh = swing_highs(SOL1h)
    out = []
    for s in sh:
        lvl = SOL1h[s]["h"]
        for k in range(s + 1, min(s + 15, len(SOL1h))):
            if SOL1h[k]["c"] > lvl:
                # naif: entry di close bar k (harga yang dipakai seolah diketahui sebelum close)
                # terkoreksi: entry di open bar k+1
                naive_px = SOL1h[k]["c"]; ok_px = SOL1h[k + 1]["o"] if k + 1 < len(SOL1h) else naive_px
                a = atr(SOL1h)
                for px, name in [(naive_px, "naif"), (ok_px, "terkoreksi")]:
                    stop = px - 1.5 * a[k]; target = px + 2 * (px - stop)
                    res = None
                    for j in range(k + 1, min(k + 20, len(SOL1h))):
                        if SOL1h[j]["l"] <= stop:
                            res = -1.0; break
                        if SOL1h[j]["h"] >= target:
                            res = 2.0; break
                    if res is None:
                        res = 0.0
                    out.append({"date": dt(SOL1h[k]["t"]), "versi": name,
                                "entry": round(px, 2), "R": res})
                break
        if len(out) >= 4:
            break
    print("R2-L39 SOL 1h naif vs terkoreksi:", json.dumps(out))
    return out
OUT["R2_L39"] = r2_l39()

# ---- R2-L40: GrokBot JSON x3 di SOL (momen pantul zona demand 72.10) ----
def r2_l40():
    # momen: SOL memantul dari demand H1 72.10 (lihat R2-L30)
    def engine(sig, max_risk_pct=0.5):
        alasan = []
        if sig.get("stop") is None:
            alasan.append("tanpa stop-loss")
        elif sig["risk_pct"] > max_risk_pct:
            alasan.append(f"risiko {sig['risk_pct']}% > {max_risk_pct}%")
        if sig.get("stop") is not None and sig["rr"] < 2.0:
            alasan.append("R:R < 1:2")
        if sig.get("confidence", 0) < 0.6:
            alasan.append("confidence < 0.6")
        qty = 0.0
        if not alasan:
            qty = (10000 * max_risk_pct / 100) / abs(sig["entry"] - sig["stop"])
        return {"keputusan": "EKSEKUSI" if not alasan else "TOLAK",
                "alasan": alasan, "qty": round(qty, 2)}
    base = {"side": "long", "entry": 73.5, "stop": 71.9, "tp": 77.0,
            "confidence": 0.78, "rr": 2.19, "risk_pct": 0.5}
    sigs = [
        {**base, "id": "A_lengkap"},
        {**base, "id": "B_tanpa_SL", "stop": None, "rr": 2.19},
        {**base, "id": "C_risiko_2pct", "risk_pct": 2.0},
    ]
    res = []
    for s in sigs:
        e = engine(s)
        # bila lolos tapi risiko perlu disesuaikan: hitung ulang qty ke 0,5%
        res.append({**{k: v for k, v in s.items()}, **e})
    print("R2-L40 SOL GrokBot:", json.dumps(res))
    return res
OUT["R2_L40"] = r2_l40()

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_r2.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("REVIEW R2 SELESAI -> review_r2.json")
