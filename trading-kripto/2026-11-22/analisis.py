"""Analisis Hari-3 Trading Kripto (2026-11-22) — semua pelajaran topik 4+5.
Data: klines publik Binance, berakhir 19 Nov 2026 (jendela crash 20-21 Nov
DIKECUALIKAN dari semua analisis). Stdlib saja. Output: analisis.json + teks.
"""
import json, os, math, datetime

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OUT = {}
def load(sym, tf):
    with open(os.path.join(D, f"{sym.lower()}_{tf}.json")) as f:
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

def is_shooting_star(c):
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

BTC1d = load("BTCUSDT", "1d"); BTC4h = load("BTCUSDT", "4h"); BTC1h = load("BTCUSDT", "1h")
BTC15 = load("BTCUSDT", "15m"); BTC5 = load("BTCUSDT", "5m"); BTC1w = load("BTCUSDT", "1w")
ETH1d = load("ETHUSDT", "1d"); ETH4h = load("ETHUSDT", "4h"); ETH1h = load("ETHUSDT", "1h")
ETH15 = load("ETHUSDT", "15m"); SOL1d = load("SOLUSDT", "1d"); SOL4h = load("SOLUSDT", "4h")

print("DATA OK:", {k: len(v) for k, v in
      [("BTC1d", BTC1d), ("BTC4h", BTC4h), ("BTC1h", BTC1h), ("ETH1d", ETH1d), ("SOL1d", SOL1d)]})
print("Terakhir BTC 1d:", dt(BTC1d[-1]["t"]), "close", BTC1d[-1]["c"])

# ---------------- L25: Hammer & inverted hammer di dasar tren turun ----------------
def downtrend(candles, i, n=10):
    closes = [c["c"] for c in candles]
    e50 = ema(closes, 50)
    return closes[i] < e50[i] and closes[i] < closes[max(0, i - n)]

def hammer_examples(candles, label, n=3):
    ex = []
    for i, c in enumerate(candles):
        if not is_hammer(c):
            continue
        if i < 50 or i + 3 >= len(candles):
            continue
        if not downtrend(candles, i):
            continue
        conf = candles[i + 1]["c"] > c["c"]  # close candle berikut di atas close hammer
        r = None
        stop = c["l"] * 0.999
        risk = c["c"] - stop
        target = c["c"] + 2 * risk
        nxt = candles[i + 1:i + 4]
        hit_t = any(x["h"] >= target for x in nxt)
        hit_s = any(x["l"] <= stop for x in nxt)
        r = 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0)
        ex.append({"date": dt(c["t"]), "o": c["o"], "h": c["h"], "l": c["l"], "c": c["c"],
                   "lower_wick_pct": round((min(c["o"], c["c"]) - c["l"]) / (c["h"] - c["l"]) * 100, 1),
                   "confirm_next_close_above": conf, "R_3candle": r})
        if len(ex) >= n:
            break
    print(f"L25 {label}: {len(ex)} hammer di dasar downtrend")
    for e in ex:
        print("   ", e)
    return ex

OUT["L25_btc_1d"] = hammer_examples(BTC1d, "BTC 1d")
OUT["L25_eth_1d"] = hammer_examples(ETH1d, "ETH 1d")
OUT["L25_btc_4h"] = hammer_examples(BTC4h, "BTC 4h")

# ---------------- L26: Level psikologis & angka bulat ----------------
def round_level_reactions(candles, levels, label):
    res = []
    for lv in levels:
        touches = 0; reactions = 0
        for i, c in enumerate(candles):
            if c["l"] <= lv <= c["h"]:
                touches += 1
                # reaksi: close menjauhi level (>=0.5% ke arah berlawanan dari sentuhan)
                if i + 2 < len(candles):
                    if c["c"] < lv and candles[i + 2]["c"] > lv * 1.005:
                        reactions += 1
                    elif c["c"] > lv and candles[i + 2]["c"] < lv * 0.995:
                        reactions += 1
        res.append({"level": lv, "touches": touches, "reactions_2candle": reactions})
    print(f"L26 {label}:", res)
    return res

OUT["L26_btc"] = round_level_reactions(BTC1d, [100000, 90000, 80000, 110000, 70000], "BTC 1d")
OUT["L26_eth"] = round_level_reactions(ETH1d, [3000, 2500, 2000, 4000, 3500], "ETH 1d")

# ---------------- L27: Liquidity — di mana stop-loss berkumpul ----------------
def liquidity_clusters(candles, label, tol=0.003):
    sh, sl = swing_highs(candles), swing_lows(candles)
    clusters_h, clusters_l = [], []
    for i, a in enumerate(sh):
        for b in sh[i + 1:]:
            if abs(candles[a]["h"] - candles[b]["h"]) / candles[a]["h"] <= tol:
                clusters_h.append((dt(candles[a]["t"]), dt(candles[b]["t"]),
                                   round(candles[a]["h"], 2), round(candles[b]["h"], 2)))
    for i, a in enumerate(sl):
        for b in sl[i + 1:]:
            if abs(candles[a]["l"] - candles[b]["l"]) / candles[a]["l"] <= tol:
                clusters_l.append((dt(candles[a]["t"]), dt(candles[b]["t"]),
                                   round(candles[a]["l"], 2), round(candles[b]["l"], 2)))
    print(f"L27 {label}: cluster high sama (stop buy di atas)={len(clusters_h)}, "
          f"cluster low sama (stop sell di bawah)={len(clusters_l)}")
    for c in clusters_h[:3] + clusters_l[:3]:
        print("   ", c)
    return {"eq_highs": clusters_h[:5], "eq_lows": clusters_l[:5]}

OUT["L27_btc_4h"] = liquidity_clusters(BTC4h, "BTC 4h")
OUT["L27_eth_4h"] = liquidity_clusters(ETH4h, "ETH 4h")

# ---------------- L28: RSI(14) momentum, bukan sinyal jenuh mutlak ----------------
def rsi_study(candles, label):
    closes = [c["c"] for c in candles]
    r = rsi(closes)
    over70 = [i for i, x in enumerate(r) if x is not None and x > 70]
    under30 = [i for i, x in enumerate(r) if x is not None and x < 30]
    # berapa % RSI>70 diikuti higher close 5 candle kemudian (bukan reversal otomatis)
    cont70 = sum(1 for i in over70 if i + 5 < len(closes) and closes[i + 5] > closes[i])
    rev70 = sum(1 for i in over70 if i + 5 < len(closes) and closes[i + 5] < closes[i] * 0.98)
    cont30 = sum(1 for i in under30 if i + 5 < len(closes) and closes[i + 5] < closes[i])
    rev30 = sum(1 for i in under30 if i + 5 < len(closes) and closes[i + 5] > closes[i] * 1.02)
    # divergensi reguler: harga lower low tapi RSI higher low
    divs = []
    sl = swing_lows(candles)
    for a, b in zip(sl, sl[1:]):
        if (candles[b]["l"] < candles[a]["l"] and r[a] is not None and r[b] is not None
                and r[b] > r[a] and b - a <= 30):
            divs.append((dt(candles[a]["t"]), dt(candles[b]["t"]),
                         round(candles[a]["l"], 1), round(candles[b]["l"], 1),
                         round(r[a], 1), round(r[b], 1)))
    print(f"L28 {label}: RSI>70 n={len(over70)} lanjut naik 5 candle={cont70} "
          f"turun>2%={rev70}; RSI<30 n={len(under30)} lanjut turun={cont30} naik>2%={rev30}; "
          f"divergensi bullish={len(divs)}")
    for d in divs[:3]:
        print("    div:", d)
    return {"rsi_over70": len(over70), "rsi_over70_continue_up_5c": cont70,
            "rsi_over70_down2pct_5c": rev70, "rsi_under30": len(under30),
            "rsi_under30_continue_down_5c": cont30, "rsi_under30_up2pct_5c": rev30,
            "bullish_divergences": divs[:3], "rsi_last": round(r[-1], 1)}

OUT["L28_btc_1d"] = rsi_study(BTC1d, "BTC 1d")
OUT["L28_eth_1d"] = rsi_study(ETH1d, "ETH 1d")

# ---------------- L29: Stop loss di level logis ----------------
def stop_loss_study(candles, label):
    a = atr(candles)
    i = len(candles) - 1
    c = candles[i]
    sl_low = swing_lows(candles)[-1]
    stop = candles[sl_low]["l"] * 0.999
    entry = c["c"]
    risk = entry - stop
    acc = 10000.0
    risk_usd = acc * 0.01
    qty = risk_usd / risk if risk > 0 else 0
    atr_stop = entry - 1.5 * a[i]
    print(f"L29 {label}: harga {entry:.2f} | swing-low terakhir {candles[sl_low]['l']:.2f} "
          f"({dt(candles[sl_low]['t'])}) | stop logis {stop:.2f} (jarak {risk:.2f} = "
          f"{risk / entry * 100:.2f}%) | ATR14 {a[i]:.2f} | stop 1.5xATR {atr_stop:.2f} | "
          f"qty 1% akun $10k = {qty:.4f} {label.split()[0]} (risiko $100)")
    return {"entry": round(entry, 2), "stop_logis": round(stop, 2),
            "risk_pct": round(risk / entry * 100, 2), "atr14": round(a[i], 2),
            "stop_1_5atr": round(atr_stop, 2), "qty_1pct_10k": round(qty, 4)}

OUT["L29_btc_1d"] = stop_loss_study(BTC1d, "BTC 1d")
OUT["L29_eth_1d"] = stop_loss_study(ETH1d, "ETH 1d")

# ---------------- L30: Memetakan zona di MTF (H1/M15) ----------------
def mtf_map(label):
    d1 = BTC1d if label.startswith("BTC") else ETH1d
    h1 = BTC1h if label.startswith("BTC") else ETH1h
    m15 = BTC15 if label.startswith("BTC") else ETH15
    closes_d = [c["c"] for c in d1]
    e50, e200 = ema(closes_d, 50), ema(closes_d, 200)
    bias = "BEARISH (di bawah EMA50 & EMA200)" if closes_d[-1] < e50[-1] and closes_d[-1] < e200[-1] else \
           ("BULLISH" if closes_d[-1] > e50[-1] and closes_d[-1] > e200[-1] else "MIXED")
    sh_h1, sl_h1 = swing_highs(h1)[-3:], swing_lows(h1)[-3:]
    zones_h1 = {"resistance": [round(h1[i]["h"], 1) for i in sh_h1],
                "support": [round(h1[i]["l"], 1) for i in sl_h1]}
    sh_m15, sl_m15 = swing_highs(m15)[-3:], swing_lows(m15)[-3:]
    zones_m15 = {"resistance": [round(m15[i]["h"], 1) for i in sh_m15],
                 "support": [round(m15[i]["l"], 1) for i in sl_m15]}
    print(f"L30 {label}: bias D1 {bias} (close {closes_d[-1]:.0f} vs EMA50 {e50[-1]:.0f} / EMA200 {e200[-1]:.0f})")
    print(f"     zona H1: {zones_h1}")
    print(f"     zona M15: {zones_m15}")
    return {"bias_d1": bias, "close_d1": round(closes_d[-1], 1),
            "ema50_d1": round(e50[-1], 1), "ema200_d1": round(e200[-1], 1),
            "zones_h1": zones_h1, "zones_m15": zones_m15}

OUT["L30_btc"] = mtf_map("BTC")
OUT["L30_eth"] = mtf_map("ETH")

# ---------------- L33: Shooting star & hanging man di puncak tren naik ----------------
def shooting_star_examples(candles, label, n=3):
    ex = []
    closes = [c["c"] for c in candles]
    e50 = ema(closes, 50)
    for i, c in enumerate(candles):
        if not is_shooting_star(c):
            continue
        if i < 50 or i + 3 >= len(candles):
            continue
        if not (closes[i] > e50[i] and closes[i] > closes[max(0, i - 10)]):
            continue
        conf = candles[i + 1]["c"] < c["c"]
        stop = c["h"] * 1.001
        risk = stop - c["c"]
        target = c["c"] - 2 * risk
        nxt = candles[i + 1:i + 4]
        hit_t = any(x["l"] <= target for x in nxt)
        hit_s = any(x["h"] >= stop for x in nxt)
        r = 2.0 if hit_t and not hit_s else (-1.0 if hit_s else 0.0)
        ex.append({"date": dt(c["t"]), "o": c["o"], "h": c["h"], "l": c["l"], "c": c["c"],
                   "upper_wick_pct": round((c["h"] - max(c["o"], c["c"])) / (c["h"] - c["l"]) * 100, 1),
                   "confirm_next_close_below": conf, "R_3candle": r})
        if len(ex) >= n:
            break
    print(f"L33 {label}: {len(ex)} shooting star di puncak uptrend")
    for e in ex:
        print("   ", e)
    return ex

OUT["L33_btc_1d"] = shooting_star_examples(BTC1d, "BTC 1d")
OUT["L33_eth_1d"] = shooting_star_examples(ETH1d, "ETH 1d")

# ---------------- L34: S/R flip — resistance jadi support + retest ----------------
def sr_flip_examples(candles, label, tol=0.004, n=3):
    sh, sl = swing_highs(candles), swing_lows(candles)
    flips = []
    for a in sh:
        lvl = candles[a]["h"]
        for b in sl:
            if b <= a:
                continue
            if abs(candles[b]["l"] - lvl) / lvl <= tol:
                # retest: harga kembali ke level lalu memantul (close di atas level dlm 5 candle)
                retest = any(candles[k]["l"] <= lvl * 1.002 and candles[k]["c"] > lvl
                             for k in range(b + 1, min(b + 6, len(candles))))
                flips.append({"resistance_date": dt(candles[a]["t"]), "level": round(lvl, 1),
                              "support_date": dt(candles[b]["t"]),
                              "support_low": round(candles[b]["l"], 1),
                              "retest_bounce_5c": retest})
                break
        if len(flips) >= n:
            break
    print(f"L34 {label}: {len(flips)} flip R->S terdeteksi")
    for f in flips:
        print("   ", f)
    return flips

OUT["L34_btc_1d"] = sr_flip_examples(BTC1d, "BTC 1d")
OUT["L34_eth_1d"] = sr_flip_examples(ETH1d, "ETH 1d")

# ---------------- L35: Liquidity sweep / grab & stop hunt ----------------
def sweep_examples(candles, label, n=3):
    sh, sl = swing_highs(candles), swing_lows(candles)
    ex = []
    for a in sh:
        lvl = candles[a]["h"]
        for k in range(a + 1, min(a + 20, len(candles))):
            c = candles[k]
            if c["h"] > lvl and c["c"] < lvl:  # sapu high lalu close kembali di bawah
                ex.append({"type": "sweep_high", "level_date": dt(candles[a]["t"]),
                           "level": round(lvl, 1), "sweep_date": dt(c["t"]),
                           "wick_high": round(c["h"], 1), "close": round(c["c"], 1),
                           "sweep_pct": round((c["h"] - lvl) / lvl * 100, 2)})
                break
        if len(ex) >= n:
            break
    for a in sl:
        lvl = candles[a]["l"]
        for k in range(a + 1, min(a + 20, len(candles))):
            c = candles[k]
            if c["l"] < lvl and c["c"] > lvl:  # sapu low lalu close kembali di atas
                ex.append({"type": "sweep_low", "level_date": dt(candles[a]["t"]),
                           "level": round(lvl, 1), "sweep_date": dt(c["t"]),
                           "wick_low": round(c["l"], 1), "close": round(c["c"], 1),
                           "sweep_pct": round((lvl - c["l"]) / lvl * 100, 2)})
                break
        if len([e for e in ex if e["type"] == "sweep_low"]) >= n:
            break
    print(f"L35 {label}: {len(ex)} sweep (high+low)")
    for e in ex:
        print("   ", e)
    return ex

OUT["L35_btc_4h"] = sweep_examples(BTC4h, "BTC 4h")
OUT["L35_eth_4h"] = sweep_examples(ETH4h, "ETH 4h")

# ---------------- L36: MACD 12,26,9 ----------------
def macd_study(candles, label):
    closes = [c["c"] for c in candles]
    line, sig, hist = macd(closes)
    cross_up = [i for i in range(1, len(closes))
                if line[i - 1] <= sig[i - 1] and line[i] > sig[i]]
    cross_dn = [i for i in range(1, len(closes))
                if line[i - 1] >= sig[i - 1] and line[i] < sig[i]]
    # whipsaw: crossover yang berbalik arah dalam 5 candle
    def whipsaw(crosses, other):
        w = 0
        for i in crosses:
            if any(i < j <= i + 5 for j in other):
                w += 1
        return w
    wu, wd = whipsaw(cross_up, cross_dn), whipsaw(cross_dn, cross_up)
    # histogram zero-cross vs harga: berapa % histogram>0 saat harga di atas EMA50
    e50 = ema(closes, 50)
    agree = sum(1 for i in range(len(closes)) if hist[i] > 0 and closes[i] > e50[i])
    print(f"L36 {label}: cross up={len(cross_up)} (whipsaw<=5c: {wu}), cross down={len(cross_dn)} "
          f"(whipsaw<=5c: {wd}); histogram>0 & harga>EMA50: {agree}/{len(closes)} candle")
    return {"cross_up": len(cross_up), "cross_up_whipsaw_5c": wu,
            "cross_down": len(cross_dn), "cross_down_whipsaw_5c": wd,
            "hist_pos_and_above_ema50": agree, "macd_last": round(line[-1], 1),
            "signal_last": round(sig[-1], 1), "hist_last": round(hist[-1], 1)}

OUT["L36_btc_1d"] = macd_study(BTC1d, "BTC 1d")
OUT["L36_btc_4h"] = macd_study(BTC4h, "BTC 4h")
OUT["L36_eth_1d"] = macd_study(ETH1d, "ETH 1d")

# ---------------- L37: Take profit bertingkat — matematika ladder ----------------
def tp_ladder(entry, stop, label, acc=10000.0, risk_pct=0.01):
    risk = abs(entry - stop)
    qty = acc * risk_pct / risk
    # rencana: 50% di 1R, 30% di 2R, 20% trailing setelah 2R (asumsi trailing kena di 1.5R)
    scen = {
        "entry": entry, "stop": stop, "risk_per_unit": round(risk, 2),
        "qty_total": round(qty, 4), "risk_usd": acc * risk_pct,
        "tp1_1R": round(entry + risk, 2), "tp2_2R": round(entry + 2 * risk, 2),
        "partial_50pct_at_1R_usd": round(0.5 * risk, 2),
        "partial_30pct_at_2R_usd": round(0.3 * 2 * risk, 2),
        "trailing_20pct_exit_1_5R_usd": round(0.2 * 1.5 * risk, 2),
        "total_if_all_targets_hit_usd": round((0.5 * 1 + 0.3 * 2 + 0.2 * 1.5) * acc * risk_pct, 2),
        "blended_R_if_all_hit": 1.4,
        "if_stopped_after_tp1_breakeven_usd": round(0.5 * risk - 0.5 * 0, 2),
    }
    print(f"L37 {label}: entry {entry} stop {stop} risk {risk:.2f}/unit qty {qty:.4f}")
    print(f"     TP1 1R={scen['tp1_1R']} (50%), TP2 2R={scen['tp2_2R']} (30%), "
          f"sisa 20% trailing -> blended 1.4R bila semua kena = ${scen['total_if_all_targets_hit_usd']}")
    return scen

OUT["L37_eth"] = tp_ladder(ETH1d[-1]["c"], 1709.37, "ETH 1d (setup L29)")
OUT["L37_btc_atr"] = tp_ladder(BTC1d[-1]["c"], 58037.46, "BTC 1d (stop 1.5xATR L29)")

# ---------------- L38: Timing LTF (M15/M5) — CHoCH + reversal + volume ----------------
def ltf_choch(candles, label, n=3):
    sh, sl = swing_highs(candles), swing_lows(candles)
    ex = []
    # CHoCH bearish->bullish: harga menembus swing high terakhir setelah lower low
    for a in sl:
        for b in sh:
            if b <= a:
                continue
            lvl = candles[b]["h"]
            for k in range(b + 1, min(b + 15, len(candles))):
                if candles[k]["c"] > lvl:
                    vol_ok = candles[k]["v"] > sum(c["v"] for c in candles[k - 5:k]) / 5
                    ex.append({"choch_date": dt(candles[k]["t"]),
                               "broke_swing_high": round(lvl, 1),
                               "close": round(candles[k]["c"], 1),
                               "volume_above_5c_avg": vol_ok,
                               "vol": round(candles[k]["v"], 1)})
                    break
            break
        if len(ex) >= n:
            break
    print(f"L38 {label}: {len(ex)} CHoCH M15 terdeteksi")
    for e in ex:
        print("   ", e)
    return ex

OUT["L38_btc_15m"] = ltf_choch(BTC15, "BTC 15m")
OUT["L38_eth_15m"] = ltf_choch(ETH15, "ETH 15m")

# ---------------- L33 tambahan: shooting star SOL 1d & BTC 4h ----------------
OUT["L33_sol_1d"] = shooting_star_examples(SOL1d, "SOL 1d")
OUT["L33_btc_4h"] = shooting_star_examples(BTC4h, "BTC 4h")
# dedup L38
for k in ("L38_btc_15m", "L38_eth_15m"):
    seen, dd = set(), []
    for e in OUT[k]:
        key = (e["choch_date"], e["broke_swing_high"])
        if key not in seen:
            seen.add(key); dd.append(e)
    OUT[k] = dd
    print(f"L38 {k} unik: {len(dd)}")

# ---------------- L31: Backtest jujur EMA 9/21, BTC 1h, fee+slippage ----------------
def backtest_ema(candles, fee=0.001, slip=0.0005, entry_next_open=True, label=""):
    closes = [c["c"] for c in candles]
    e9, e21 = ema(closes, 9), ema(closes, 21)
    equity, trades, wins = 1.0, 0, 0
    pos = None  # (entry_price, entry_idx)
    for i in range(1, len(candles)):
        bull = e9[i] > e21[i] and e9[i - 1] <= e21[i - 1]
        bear = e9[i] < e21[i] and e9[i - 1] >= e21[i - 1]
        if bull and pos is None:
            px = candles[i + 1]["o"] if (entry_next_open and i + 1 < len(candles)) else closes[i]
            pos = (px * (1 + fee + slip), i)
        elif bear and pos is not None:
            px = candles[i + 1]["o"] if (entry_next_open and i + 1 < len(candles)) else closes[i]
            exit_px = px * (1 - fee - slip)
            ret = exit_px / pos[0] - 1
            equity *= (1 + ret)
            trades += 1
            wins += 1 if ret > 0 else 0
            pos = None
    if pos is not None:
        exit_px = closes[-1] * (1 - fee - slip)
        equity *= (1 + exit_px / pos[0] - 1)
        trades += 1
        wins += 1 if exit_px > pos[0] else 0
    print(f"L31 {label}: trades={trades} winrate={wins / trades * 100:.1f}% "
          f"equity {equity:.4f} (return {(equity - 1) * 100:+.2f}%)")
    return {"trades": trades, "winrate_pct": round(wins / trades * 100, 1) if trades else 0,
            "equity": round(equity, 4), "return_pct": round((equity - 1) * 100, 2)}

# in-sample Okt (1-31 Okt), out-of-sample 1-19 Nov — BTC 4h (1h hanya 12 hari data)
BT = BTC4h
oct1 = next(i for i, c in enumerate(BT) if dt(c["t"]) >= "2026-10-01")
nov1 = next(i for i, c in enumerate(BT) if dt(c["t"]) >= "2026-11-01")
is_data, oos_data = BT[oct1:nov1], BT[nov1:]
print("L31 split: in-sample", dt(is_data[0]["t"]), "..", dt(is_data[-1]["t"]),
      "| out-of-sample", dt(oos_data[0]["t"]), "..", dt(oos_data[-1]["t"]))
OUT["L31_is_nocost"] = backtest_ema(is_data, fee=0, slip=0, label="in-sample TANPA biaya")
OUT["L31_is_cost"] = backtest_ema(is_data, label="in-sample DENGAN biaya")
OUT["L31_oos_nocost"] = backtest_ema(oos_data, fee=0, slip=0, label="out-of-sample TANPA biaya")
OUT["L31_oos_cost"] = backtest_ema(oos_data, label="out-of-sample DENGAN biaya")

# ---------------- L39: Look-ahead bias — entry di close sinyal vs open bar berikut ----------------
OUT["L39_lookahead"] = backtest_ema(oos_data, entry_next_open=False,
                                     label="out-of-sample LOOK-AHEAD (entry di close bar sinyal)")
OUT["L39_honest"] = backtest_ema(oos_data, entry_next_open=True,
                                  label="out-of-sample JUJUR (entry open bar berikut)")

# ---------------- L32: HyperGrok Trading Desk — simulasi RISK gate absolut ----------------
def risk_gate(proposal):
    checks = []
    checks.append(("risiko per trade <= 1%", proposal["risk_pct"] <= 1.0))
    checks.append(("total heat <= 5%", proposal["total_heat_pct"] <= 5.0))
    checks.append(("R:R >= 1:2", proposal["rr"] >= 2.0))
    checks.append(("stop di level logis (bukan angka asal)", proposal["stop_logis"]))
    checks.append(("bukan jendela anomali crash 20-21 Nov", not proposal["crash_window"]))
    checks.append(("likuiditas cukup (spread/slippage wajar)", proposal["likuiditas_ok"]))
    passed = all(ok for _, ok in checks)
    return {"proposal": proposal["nama"], "checks": checks, "LOLOS": passed}

desk = {"peran_7": ["Scanner (pindai setup)", "Analyst (baca struktur & konteks)",
                    "Strategist (rencana entry/exit)", "RISK (gate absolut, veto)",
                    "Execution (eksekusi deterministik)", "Monitor (kelola posisi)",
                    "Auditor (post-mortem & jurnal)"],
        "skill_17": ["candlestick", "sr-zona", "fibonacci", "bos-coc", "likuiditas",
                     "order-block", "fvg", "ema", "rsi", "macd", "atr", "volume",
                     "mtf", "risk-sizing", "backtest", "eksekusi", "jurnal"],
        "aturan": "RISK adalah gate absolut: satu check gagal = TIDAK ADA trade, "
                  "apa pun kata analis/strategist. Bukan voting, bukan skor."}
proposals = [
    {"nama": "BTC long hammer 1d + zona 62k", "risk_pct": 1.0, "total_heat_pct": 3.0,
     "rr": 2.5, "stop_logis": True, "crash_window": False, "likuiditas_ok": True},
    {"nama": "ETH long tanpa stop logis (stop 0,2%)", "risk_pct": 1.0, "total_heat_pct": 2.0,
     "rr": 3.0, "stop_logis": False, "crash_window": False, "likuiditas_ok": True},
    {"nama": "BTC long 21 Nov (jendela crash)", "risk_pct": 1.0, "total_heat_pct": 4.0,
     "rr": 2.0, "stop_logis": True, "crash_window": True, "likuiditas_ok": False},
]
OUT["L32_hypergrok"] = {"desk": desk, "simulasi_gate": [risk_gate(p) for p in proposals]}
for s in OUT["L32_hypergrok"]["simulasi_gate"]:
    print("L32 gate:", s["proposal"], "->", "LOLOS" if s["LOLOS"] else "DITOLAK",
          [c for c, ok in s["checks"] if not ok])

# ---------------- L40: joipdev/GrokBot — analis JSON -> risk engine deterministik -> eksekusi ----------------
def risk_engine(signal):
    """Deterministic risk engine: tidak ada model call, hanya aturan."""
    alasan = []
    if signal["confidence"] < 0.6:
        alasan.append("confidence < 0.6")
    if signal["rr"] < 2.0:
        alasan.append("R:R < 1:2")
    if signal["risk_pct"] > 1.0:
        alasan.append("risiko > 1%")
    if signal["setup"] not in ("hammer+zona", "sr-flip-retest", "choch-ltf"):
        alasan.append("setup tidak dikenal")
    if signal.get("crash_window"):
        alasan.append("jendela anomali crash")
    size = 0.0
    if not alasan:
        size = (10000 * 0.01) / abs(signal["entry"] - signal["stop"])
    return {"keputusan": "EKSEKUSI" if not alasan else "TOLAK",
            "alasan_tolak": alasan, "qty": round(size, 4),
            "order": ({"side": signal["side"], "entry": signal["entry"],
                       "stop": signal["stop"], "tp1": signal["entry"] + (signal["entry"] - signal["stop"]),
                       "tp2": signal["entry"] + 2 * (signal["entry"] - signal["stop"])}
                      if not alasan else None)}

signals = [
    {"id": "G1", "side": "long", "setup": "hammer+zona", "entry": 1757.32, "stop": 1709.37,
     "confidence": 0.72, "rr": 2.5, "risk_pct": 1.0, "crash_window": False},
    {"id": "G2", "side": "long", "setup": "hammer+zona", "entry": 61986.73, "stop": 61943.99,
     "confidence": 0.55, "rr": 1.2, "risk_pct": 1.0, "crash_window": False},
    {"id": "G3", "side": "short", "setup": "choch-ltf", "entry": 65010.0, "stop": 65200.0,
     "confidence": 0.81, "rr": 2.2, "risk_pct": 1.0, "crash_window": False},
]
OUT["L40_grokbot"] = {"skema_analis_json": ["id", "side", "setup", "entry", "stop",
                                            "confidence", "rr", "risk_pct", "crash_window"],
                      "aturan_engine": "deterministik: tolak bila confidence<0.6 atau R:R<1:2 "
                                       "atau risiko>1% atau setup tak dikenal atau jendela anomali; "
                                       "qty = (akun x 1%) / jarak stop.",
                      "hasil": [{**s, **risk_engine(s)} for s in signals]}
for h in OUT["L40_grokbot"]["hasil"]:
    print("L40", h["id"], h["keputusan"], h["alasan_tolak"], "qty", h["qty"])

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analisis.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("ANALISIS SELESAI -> analisis.json")

# ---------------- L39 tambahan: kuantifikasi bias look-ahead per sinyal ----------------
def lookahead_bias_stats(candles, label):
    closes = [c["c"] for c in candles]
    e9, e21 = ema(closes, 9), ema(closes, 21)
    diffs = []
    for i in range(1, len(candles) - 1):
        bull = e9[i] > e21[i] and e9[i - 1] <= e21[i - 1]
        bear = e9[i] < e21[i] and e9[i - 1] >= e21[i - 1]
        if bull:
            diffs.append(("long", (candles[i + 1]["o"] - closes[i]) / closes[i] * 100))
        elif bear:
            diffs.append(("short-exit", (closes[i] - candles[i + 1]["o"]) / closes[i] * 100))
    # diff positif = harga jujur LEBIH BURUK daripada harga yang diasumsikan look-ahead
    vals = [d for _, d in diffs]
    mean_d = sum(vals) / len(vals) if vals else 0
    worse = sum(1 for v in vals if v > 0)
    print(f"L39-bias {label}: {len(diffs)} sinyal; selisih entry jujur vs close sinyal: "
          f"rata-rata {mean_d:+.3f}% per sinyal, {worse}/{len(vals)} sinyal harga jujur lebih buruk; "
          f"total bias kumulatif {sum(vals):+.2f}%")
    return {"n_signals": len(diffs), "mean_entry_diff_pct": round(mean_d, 3),
            "worse_count": worse, "cumulative_bias_pct": round(sum(vals), 2)}

OUT["L39_bias_full"] = lookahead_bias_stats(BTC4h, "BTC 4h penuh")
OUT["L39_is_lookahead"] = backtest_ema(is_data, entry_next_open=False,
                                        label="in-sample LOOK-AHEAD")
OUT["L39_is_honest"] = backtest_ema(is_data, entry_next_open=True,
                                     label="in-sample JUJUR")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analisis.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("ANALISIS FINAL SELESAI -> analisis.json")

# ---------------- L39 demo 2: look-ahead NYATA — swing high butuh konfirmasi 2 bar ----------------
def backtest_swing_breakout(candles, fee=0.001, slip=0.0005, honest=True, label=""):
    """Beli saat harga menembus swing high terakhir. Swing high baru TERKONFIRMASI
    2 bar sesudahnya (w=2). Versi look-ahead: entry di close bar swing high itu
    sendiri (harga yang belum bisa diketahui saat itu). Versi jujur: entry di
    open bar setelah konfirmasi. Exit: 2R target atau -1R stop (ATR-based)."""
    closes = [c["c"] for c in candles]
    a = atr(candles)
    sh = set(swing_highs(candles, w=2))
    equity, trades, wins = 1.0, 0, 0
    pos = None
    pending = None  # (level, confirm_idx) — swing high terkonfirmasi, tunggu break max 5 bar
    for i in range(2, len(candles) - 1):
        if (i - 2) in sh:
            pending = (candles[i - 2]["h"], i)
        if pending is not None and i - pending[1] > 5:
            pending = None
        if pending is not None and pos is None and closes[i] > pending[0]:
            lvl, ci = pending
            if honest:
                px = candles[i + 1]["o"] if i + 1 < len(candles) else closes[i]
            else:
                px = candles[ci - 2]["c"]  # harga masa lalu yang dipakai seolah-olah bisa dieksekusi
            stop = px - 1.5 * a[i]
            target = px + 2 * (px - stop)
            pos = (px * (1 + fee + slip), stop, target, i)
            pending = None
        if pos is not None:
            ep, stop, target, ei = pos
            c = candles[i]
            if c["l"] <= stop:
                exit_px = stop * (1 - fee - slip)
                ret = exit_px / ep - 1
                equity *= (1 + ret); trades += 1
                wins += 1 if ret > 0 else 0
                pos = None
            elif c["h"] >= target:
                exit_px = target * (1 - fee - slip)
                ret = exit_px / ep - 1
                equity *= (1 + ret); trades += 1
                wins += 1 if ret > 0 else 0
                pos = None
    if pos is not None:
        exit_px = closes[-1] * (1 - fee - slip)
        ret = exit_px / pos[0] - 1
        equity *= (1 + ret); trades += 1
        wins += 1 if ret > 0 else 0
    wr = (wins / trades * 100) if trades else 0.0
    print(f"L39-swing {label}: trades={trades} winrate={wr:.1f}% "
          f"equity {equity:.4f} (return {(equity - 1) * 100:+.2f}%)")
    return {"trades": trades, "winrate_pct": round(wr, 1),
            "equity": round(equity, 4), "return_pct": round((equity - 1) * 100, 2)}

OUT["L39_swing_honest"] = backtest_swing_breakout(BTC4h, honest=True,
                                                   label="JUJUR (entry setelah konfirmasi 2 bar)")
OUT["L39_swing_lookahead"] = backtest_swing_breakout(BTC4h, honest=False,
                                                      label="LOOK-AHEAD (entry di close bar swing)")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analisis.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("ANALISIS FINAL v2 SELESAI")
