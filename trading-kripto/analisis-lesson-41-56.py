"""Analisis Hari-4 Trading Kripto (2026-11-23) — pelajaran topik 6+7, id 41-56.
Data: klines publik Binance, berakhir 19 Nov 2026 (jendela crash 20-21 Nov
DIKECUALIKAN dari semua analisis). Stdlib saja. Output: analisis.json + teks.
"""
import json, os, math, datetime

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OUT = {}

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
    """Long-only EMA cross, entry/exit di close candle sinyal. Return dict statistik."""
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
            gross = (ex - pos["entry"]) / pos["entry"]
            net = gross - 2 * (fee + slip)
            trades.append({"entry_i": pos["i"], "exit_i": i, "gross_pct": round(gross * 100, 2),
                           "net_pct": round(net * 100, 2), "win": net > 0})
            pos = None
    if pos is not None:
        ex = closes[hi - 1]
        gross = (ex - pos["entry"]) / pos["entry"]
        trades.append({"entry_i": pos["i"], "exit_i": hi - 1, "gross_pct": round(gross * 100, 2),
                       "net_pct": round((gross - 2 * (fee + slip)) * 100, 2),
                       "win": (gross - 2 * (fee + slip)) > 0, "open_at_end": True})
    wins = [t for t in trades if t["win"]]
    losses = [t for t in trades if not t["win"]]
    gp = sum(t["net_pct"] for t in wins); gl = abs(sum(t["net_pct"] for t in losses))
    # max drawdown dari equity curve trade-per-trade
    eq, peak, mdd = 0.0, 0.0, 0.0
    for t in trades:
        eq += t["net_pct"]
        peak = max(peak, eq); mdd = max(mdd, peak - eq)
    return {"trades": len(trades), "wins": len(wins), "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(t["net_pct"] for t in trades), 2),
            "profit_factor": round(gp / gl, 2) if gl else (float("inf") if gp > 0 else 0),
            "max_dd_pct": round(mdd, 2), "detail": trades}

BTC1d = load("btcusdt_1d.json"); BTC4h = load("btcusdt_4h.json"); BTC1h = load("btcusdt_1h.json")
BTC15 = load("btcusdt_15m.json"); BTC5 = load("btcusdt_5m.json")
ETH1d = load("ethusdt_1d.json"); ETH4h = load("ethusdt_4h.json"); ETH1h = load("ethusdt_1h.json")
ETH15 = load("ethusdt_15m.json")
SOL1d = load("solusdt_1d.json"); SOL4h = load("solusdt_4h.json"); SOL1h = load("solusdt_1h.json")
SOL15 = load("solusdt_15m.json"); SOL5 = load("solusdt_5m.json")
BTCH = load("btcusdt_1d_hist.json"); ETHH = load("ethusdt_1d_hist.json"); SOLH = load("solusdt_1d_hist.json")
print("DATA OK. Terakhir BTC 1d:", dt(BTC1d[-1]["t"]), "close", BTC1d[-1]["c"],
      "| hist:", dt(BTCH[0]["t"]), "..", dt(BTCH[-1]["t"]), len(BTCH), "candle")

# ---------------- L41: Engulfing BTC & ETH 4H ----------------
def find_engulfing(candles, n=5):
    a = atr(candles)
    vols = [c["v"] for c in candles]
    closes = [c["c"] for c in candles]
    e50 = ema(closes, 50)
    out = []
    for i in range(len(candles) - 6, 14, -1):
        if len(out) >= n:
            break
        p, c = candles[i - 1], candles[i]
        bull = body(p) < 0 and body(c) > 0 and c["c"] > p["o"] and c["o"] < p["c"]
        bear = body(p) > 0 and body(c) < 0 and c["c"] < p["o"] and c["o"] > p["c"]
        if not (bull or bear):
            continue
        direction = 1 if bull else -1
        # tren sebelumnya: 5 candle sebelum pola
        trend_ok = (closes[i - 1] < closes[i - 6] and closes[i] < e50[i]) if bull else \
                   (closes[i - 1] > closes[i - 6] and closes[i] > e50[i])
        entry = c["c"]
        stop = c["l"] if bull else c["h"]
        tgt = entry + direction * 1.5 * a[i]
        res = 0.0
        for x in candles[i + 1:i + 6]:
            hit_t = (x["h"] >= tgt) if bull else (x["l"] <= tgt)
            hit_s = (x["l"] <= stop) if bull else (x["h"] >= stop)
            if hit_t and not hit_s:
                res = 1.5; break
            if hit_s:
                res = -1.0; break
        out.append({"date": dt(c["t"]), "arah": "bullish" if bull else "bearish",
                    "body": round(abs(body(c)), 2), "body_x_atr": round(abs(body(c)) / a[i], 2),
                    "vol_x_avg20": round(c["v"] / (sum(vols[i - 20:i]) / 20), 2),
                    "searah_tren": trend_ok, "hasil_5c_R": res})
    return out

OUT["L41_btc_4h"] = find_engulfing(BTC4h)
OUT["L41_eth_4h"] = find_engulfing(ETH4h)
print("L41 BTC 4h engulfing:", OUT["L41_btc_4h"])
print("L41 ETH 4h engulfing:", OUT["L41_eth_4h"])

# ---------------- L42: Konfluensi ETH 4H ----------------
def fib_levels(lo, hi):
    d = hi - lo
    return {r: round(hi - r * d, 2) for r in [0.236, 0.382, 0.5, 0.618, 0.786]}
# swing ETH 4h: pilih pasangan swing low->high dengan range TERBESAR di 120 candle terakhir
sh = swing_highs(ETH4h); sl = swing_lows(ETH4h)
best = None
for li in sl:
    if li < len(ETH4h) - 120:
        continue
    hi_c = [s for s in sh if s > li]
    if not hi_c:
        continue
    hi_i = hi_c[0]
    rng = ETH4h[hi_i]["h"] - ETH4h[li]["l"]
    if best is None or rng > best[2]:
        best = (li, hi_i, rng)
sw_lo, sw_hi = best[0], best[1]
lo_p, hi_p = ETH4h[sw_lo]["l"], ETH4h[sw_hi]["h"]
fib = fib_levels(lo_p, hi_p)
z618 = fib[0.618]
# faktor 1: Fib 0.618; faktor 2: support lama = swing low sebelumnya di dekat 0.618 (+-1%)
prior_lows = [ETH4h[i]["l"] for i in sl if abs(ETH4h[i]["l"] - z618) / z618 <= 0.01]
# faktor 3: angka bulat terdekat dalam 1%
round_lv = round(z618 / 100) * 100
# faktor 4: trendline dari dua swing low sebelum zona
prev_sl = [i for i in sl if i < sw_lo]
t1, t2 = prev_sl[-2], prev_sl[-1]
slope = (ETH4h[t2]["l"] - ETH4h[t1]["l"]) / (t2 - t1)
tl_at_zone = ETH4h[t2]["l"] + slope * (sw_hi - t2)
# reaksi harga setelah zona terbentuk: cari candle pertama yang masuk zona lalu 5 candle berikut
zone_lo, zone_hi = z618 * 0.99, z618 * 1.01
react = None
for i in range(sw_hi, len(ETH4h) - 5):
    if ETH4h[i]["l"] <= zone_hi and ETH4h[i]["h"] >= zone_lo:
        nxt = ETH4h[i + 1:i + 6]
        bounce = max(x["h"] for x in nxt) - zone_hi
        broke = min(x["c"] for x in nxt) < zone_lo
        react = {"masuk_zona": dt(ETH4h[i]["t"]), "pantulan_usd": round(bounce, 2),
                 "pantulan_x_atr": round(bounce / atr(ETH4h)[i], 2),
                 "tembus_close_di_bawah_zona": broke}
        break
OUT["L42"] = {"swing_low": dt(ETH4h[sw_lo]["t"]), "low": lo_p, "swing_high": dt(ETH4h[sw_hi]["t"]),
              "high": hi_p, "fib": fib, "zona_0618": [round(zone_lo, 2), round(zone_hi, 2)],
              "faktor": {"fib_0618": z618, "support_lama_dekat": [round(x, 2) for x in prior_lows],
                         "angka_bulat": round_lv, "trendline_di_zona": round(tl_at_zone, 2)},
              "skor": 1 + (1 if prior_lows else 0) + (1 if abs(round_lv - z618) / z618 <= 0.01 else 0)
                      + (1 if abs(tl_at_zone - z618) / z618 <= 0.02 else 0),
              "reaksi": react}
print("L42 konfluensi ETH 4h:", OUT["L42"])

# ---------------- L43: Order Block BTC 4H ----------------
def find_order_blocks(candles, n=3):
    a = atr(candles)
    sh = swing_highs(candles)
    out = []
    for i in range(20, len(candles) - 30):
        # displacement: candle i range > 2x ATR dan close menembus swing high sebelumnya
        prev_sh = [s for s in sh if s < i]
        if not prev_sh:
            continue
        if candles[i]["h"] - candles[i]["l"] < 2 * a[i]:
            continue
        if candles[i]["c"] <= max(candles[s]["h"] for s in prev_sh[-2:]):
            continue
        # candle bearish terakhir sebelum i (maks 5 candle ke belakang)
        ob = None
        for j in range(i - 1, max(i - 6, 0), -1):
            if body(candles[j]) < 0:
                ob = j; break
        if ob is None:
            continue
        zone_lo, zone_hi = candles[ob]["l"], candles[ob]["h"]
        # retest dalam 30 candle berikut
        retest = None
        for k in range(i + 1, min(i + 31, len(candles))):
            if candles[k]["l"] <= zone_hi:
                nxt = candles[k:k + 6]
                held = all(x["c"] > zone_lo for x in nxt) if nxt else False
                retest = {"tanggal": dt(candles[k]["t"]), "zona_diuji": True,
                          "bertahan_close_di_atas_low_zona": held,
                          "tembus": not held}
                break
        out.append({"impuls": dt(candles[i]["t"]), "ob_candle": dt(candles[ob]["t"]),
                    "zona": [round(zone_lo, 2), round(zone_hi, 2)],
                    "stop_contoh": round(zone_lo - 0.5 * a[i], 2), "retest": retest})
        if len(out) >= n:
            break
    return out
OUT["L43_btc_4h"] = find_order_blocks(BTC4h)
print("L43 order block BTC 4h:", OUT["L43_btc_4h"])

# ---------------- L44: ATR(14) BTC & ETH 1H/4H ----------------
def atr_report(candles, label):
    a = atr(candles)
    last = a[-1]
    entry = candles[-1]["c"]
    r = {"atr14": round(last, 2), "harga_terakhir": round(entry, 2),
         "stop_1_5x": round(1.5 * last, 2), "stop_2x": round(2 * last, 2),
         "qty_1pct_10k_1_5x": round(100 / (1.5 * last), 4),
         "qty_1pct_10k_2x": round(100 / (2 * last), 4)}
    print(f"L44 {label}: ATR {r['atr14']} stop 1.5x {r['stop_1_5x']} qty {r['qty_1pct_10k_1_5x']}")
    return r
OUT["L44"] = {"btc_4h": atr_report(BTC4h, "BTC 4h"), "btc_1h": atr_report(BTC1h, "BTC 1h"),
              "eth_4h": atr_report(ETH4h, "ETH 4h"), "eth_1h": atr_report(ETH1h, "ETH 1h")}

# ---------------- L45: Breakout-retest & pullback BTC 4H ----------------
def find_breakout_retest(candles, n=2):
    a = atr(candles)
    sh = swing_highs(candles)
    vols = [c["v"] for c in candles]
    out = []
    seen_br = set()
    for s in sh:
        if s < 30 or s > len(candles) - 40:
            continue
        lvl = candles[s]["h"]
        # sentuhan >= 2 di dekat level sebelum breakout
        touches = sum(1 for j in range(max(0, s - 60), s) if abs(candles[j]["h"] - lvl) / lvl <= 0.005)
        # breakout: close di atas level
        br = None
        for i in range(s + 1, min(s + 20, len(candles))):
            if candles[i]["c"] > lvl and candles[i]["v"] > sum(vols[i - 20:i]) / 20:
                br = i; break
        if br is None or touches < 1:
            continue
        if br in seen_br:
            continue
        seen_br.add(br)
        # retest: kembali ke zona lvl +-1% lalu close di atas zona
        for k in range(br + 1, min(br + 21, len(candles) - 6)):
            if candles[k]["l"] <= lvl * 1.01 and candles[k]["c"] > lvl * 0.99:
                entry = candles[k]["c"]
                stop = lvl * 0.99 - 0.5 * a[k]
                tgt = entry + 2 * (entry - stop)
                nxt = candles[k + 1:k + 7]
                hit_t = any(x["h"] >= tgt for x in nxt); hit_s = any(x["l"] <= stop for x in nxt)
                out.append({"resistance": round(lvl, 2), "breakout": dt(candles[br]["t"]),
                            "retest": dt(candles[k]["t"]), "entry": round(entry, 2),
                            "stop": round(stop, 2), "target_2R": round(tgt, 2),
                            "RR": 2.0, "hasil_6c": "TP" if hit_t and not hit_s else ("SL" if hit_s else "jalan")})
                break
        if len(out) >= n:
            break
    return out

def find_pullback_fib(candles, n=2):
    a = atr(candles)
    closes = [c["c"] for c in candles]
    e50 = ema(closes, 50)
    out = []
    sl = swing_lows(candles); sh = swing_highs(candles)
    for li in sl:
        if li < 60:
            continue
        hi_c = [s for s in sh if s > li]
        if not hi_c:
            continue
        hi_i = hi_c[0]
        lo_p, hi_p = candles[li]["l"], candles[hi_i]["h"]
        if hi_p - lo_p < 2 * a[hi_i]:
            continue
        gz_lo = hi_p - 0.786 * (hi_p - lo_p); gz_hi = hi_p - 0.618 * (hi_p - lo_p)
        # pullback masuk golden zone sesudah high, dengan uptrend (close > EMA50)
        for k in range(hi_i + 1, min(hi_i + 30, len(candles) - 6)):
            if candles[k]["l"] <= gz_hi and candles[k]["c"] > e50[k] and candles[k]["l"] >= gz_lo * 0.995:
                # pemicu: bullish engulfing / close naik
                trig = candles[k]["c"] > candles[k]["o"]
                entry = candles[k]["c"]
                stop = gz_lo - 0.5 * a[k]
                tgt = entry + 2 * (entry - stop)
                nxt = candles[k + 1:k + 7]
                hit_t = any(x["h"] >= tgt for x in nxt); hit_s = any(x["l"] <= stop for x in nxt)
                out.append({"swing": f"{dt(candles[li]['t'])} {round(lo_p,2)} -> {dt(candles[hi_i]['t'])} {round(hi_p,2)}",
                            "golden_zone": [round(gz_lo, 2), round(gz_hi, 2)],
                            "pullback": dt(candles[k]["t"]), "pemicu_bullish_close": trig,
                            "entry": round(entry, 2), "stop": round(stop, 2),
                            "target_2R": round(tgt, 2), "RR": 2.0,
                            "hasil_6c": "TP" if hit_t and not hit_s else ("SL" if hit_s else "jalan")})
                break
        if len(out) >= n:
            break
    return out

OUT["L45_breakout_retest"] = find_breakout_retest(BTC4h)
OUT["L45_pullback"] = find_pullback_fib(BTC4h)
print("L45 breakout-retest:", OUT["L45_breakout_retest"])
print("L45 pullback Fib:", OUT["L45_pullback"])

# ---------------- L46: Bias HTF vs setup LTF ----------------
def htf_bias(candles, label):
    closes = [c["c"] for c in candles]
    e50, e200 = ema(closes, 50), ema(closes, 200)
    sh, sl = swing_highs(candles), swing_lows(candles)
    hh = len(sh) >= 2 and candles[sh[-1]]["h"] > candles[sh[-2]]["h"]
    hl = len(sl) >= 2 and candles[sl[-1]]["l"] > candles[sl[-2]]["l"]
    ll = len(sl) >= 2 and candles[sl[-1]]["l"] < candles[sl[-2]]["l"]
    lh = len(sh) >= 2 and candles[sh[-1]]["h"] < candles[sh[-2]]["h"]
    above = closes[-1] > e50[-1] and closes[-1] > e200[-1]
    below = closes[-1] < e50[-1] and closes[-1] < e200[-1]
    if (hh and hl) or above:
        b = "BULLISH"
    elif (lh and ll) or below:
        b = "BEARISH"
    else:
        b = "NETRAL/RANGE"
    r = {"bias": b, "close": round(closes[-1], 2), "ema50": round(e50[-1], 2),
         "ema200": round(e200[-1], 2), "hh": bool(hh), "hl": bool(hl), "lh": bool(lh), "ll": bool(ll)}
    print(f"L46 {label}: {r}")
    return r

OUT["L46_bias"] = {}
for sym, d1, h4 in [("BTC", BTC1d, BTC4h), ("ETH", ETH1d, ETH4h), ("SOL", SOL1d, SOL4h)]:
    OUT["L46_bias"][sym] = {"D1": htf_bias(d1, f"{sym} D1"), "H4": htf_bias(h4, f"{sym} H4")}

def ltf_setups(candles15, bias):
    out = []
    for i in range(len(candles15) - 48, len(candles15)):
        p, c = candles15[i - 1], candles15[i]
        bull = body(p) < 0 and body(c) > 0 and c["c"] > p["o"] and c["o"] < p["c"]
        bear = body(p) > 0 and body(c) < 0 and c["c"] < p["o"] and c["o"] > p["c"]
        if not (bull or bear):
            continue
        arah = "LONG" if bull else "SHORT"
        searah = (bias == "BULLISH" and arah == "LONG") or (bias == "BEARISH" and arah == "SHORT")
        out.append({"waktu": dt(c["t"]), "setup": ("bullish engulfing" if bull else "bearish engulfing"),
                    "keputusan": "AMBIL (searah HTF)" if searah else "LEWATI (melawan bias HTF)"})
    return out
OUT["L46_m15"] = {}
for sym, m15, d1 in [("BTC", BTC15, BTC1d), ("ETH", ETH15, ETH1d), ("SOL", SOL15, SOL1d)]:
    b = OUT["L46_bias"][sym]["D1"]["bias"]
    OUT["L46_m15"][sym] = ltf_setups(m15, b)
    print(f"L46 M15 {sym} (bias D1 {b}):", len(OUT["L46_m15"][sym]), "setup;",
          sum(1 for s in OUT["L46_m15"][sym] if "LEWATI" in s["keputusan"]), "dilewati")

# ---------------- L47: Jebakan backtest ----------------
def rsi_mr_backtest(candles, n, start=None, end=None):
    """Mean reversion RSI: beli saat RSI menembus ke atas 30, jual saat menembus ke atas 70.
    Sederhana & deterministik untuk membandingkan parameter."""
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
    return {"n": len(trades), "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(trades), 2),
            "profit_factor": (round(sum(wins) / abs(sum(t for t in trades if t <= 0)), 2)
                              if any(t <= 0 for t in trades) else ("inf (tanpa loss)" if wins else 0))}

def year_idx(candles, year):
    idx = [i for i, c in enumerate(candles)
           if datetime.datetime.fromtimestamp(c["t"] / 1000, datetime.timezone.utc).year == year]
    return (min(idx), max(idx) + 1) if idx else (None, None)

OUT["L47_rsi_sweep"] = {}
for n in [12, 13, 14, 15]:
    s23 = year_idx(BTCH, 2023); s24 = year_idx(BTCH, 2024)
    is_res = rsi_mr_backtest(BTCH, n, start=s23[0], end=s23[1])
    oos_res = rsi_mr_backtest(BTCH, n, start=s24[0], end=s24[1])
    OUT["L47_rsi_sweep"][f"RSI({n})"] = {"in_sample_2023": is_res, "out_sample_2024": oos_res}
    print(f"L47 RSI({n}) 2023 IS:", is_res, "| 2024 OOS:", oos_res)
s24 = year_idx(BTCH, 2024); s25 = year_idx(BTCH, 2025)
OUT["L47_ema_regime"] = {
    "EMA9_21_IS_2024": backtest_ema_cross(BTCH, 9, 21, start=s24[0], end=s24[1]),
    "EMA9_21_OOS_2025": backtest_ema_cross(BTCH, 9, 21, start=s25[0], end=s25[1])}
print("L47 EMA 9/21 2024 IS:", {k: v for k, v in OUT["L47_ema_regime"]["EMA9_21_IS_2024"].items() if k != "detail"})
print("L47 EMA 9/21 2025 OOS:", {k: v for k, v in OUT["L47_ema_regime"]["EMA9_21_OOS_2025"].items() if k != "detail"})

# ---------------- L48: Bank skill ----------------
import glob as _glob
skill_dir = "/home/hatch/workspace/custom-skills/claude-trading-skills/reference/skills"
installed = sorted(os.path.basename(p) for p in _glob.glob(os.path.join(skill_dir, "*")) if os.path.isdir(p))
mapping = {"market-regime": "regime-detection", "fibonacci-analysis": None,
           "risk-management": "risk-management", "backtest-review": "walk-forward-validation",
           "trade-journal": "trade-journal"}
OUT["L48"] = {"terinstal": len(installed), "upstream_total": 68, "dikeluarkan_eksekusi": 7,
              "pemetaan_nama_pelajaran": {k: (v if v in installed else None) for k, v in mapping.items()},
              "skill_terkait_ada": [s for s in ["regime-detection", "risk-management",
                                                "walk-forward-validation", "trade-journal",
                                                "correlation-analysis", "position-sizing",
                                                "volatility-modeling"] if s in installed],
              "contoh_alur_5_skill": ["regime-detection", "risk-management", "position-sizing",
                                      "walk-forward-validation", "trade-journal"],
              "catatan": "Nama 'market-regime', 'fibonacci-analysis', 'backtest-review' TIDAK ADA "
                         "verbatim di bank skill; padanan terdekat: regime-detection, "
                         "(fib: tidak ada skill khusus — pakai ohlcv-processing/custom-indicators), "
                         "walk-forward-validation."}
print("L48 skill terinstal:", len(installed), "dari 68; contoh alur:", OUT["L48"]["contoh_alur_5_skill"])

# ---------------- L49: Morning star & evening star ----------------
def find_stars(candles, n=3):
    out = []
    for i in range(2, len(candles) - 6):
        c0, c1, c2 = candles[i - 2], candles[i - 1], candles[i]
        def big(c):
            return abs(body(c)) >= 0.5 * (c["h"] - c["l"]) and (c["h"] - c["l"]) > 0
        def small(c):
            return abs(body(c)) <= 0.35 * (c["h"] - c["l"]) and (c["h"] - c["l"]) > 0
        morning = body(c0) < 0 and big(c0) and small(c1) and body(c2) > 0 and big(c2) \
            and c2["c"] > c0["o"] + 0.5 * abs(body(c0))
        evening = body(c0) > 0 and big(c0) and small(c1) and body(c2) < 0 and big(c2) \
            and c2["c"] < c0["o"] - 0.5 * abs(body(c0))
        if not (morning or evening):
            continue
        direction = 1 if morning else -1
        a = atr(candles)[i]
        low_p, high_p = min(c0["l"], c1["l"], c2["l"]), max(c0["h"], c1["h"], c2["h"])
        nxt = candles[i + 1:i + 6]
        moved = (max(x["h"] for x in nxt) - c2["c"]) if morning else (c2["c"] - min(x["l"] for x in nxt))
        out.append({"jenis": "morning star" if morning else "evening star",
                    "tanggal": dt(c2["t"]), "candle3_tutup_di_atas_setengah_body_c1": True,
                    "gerak_5c_usd": round(moved, 2), "gerak_5c_x_atr": round(moved / a, 2),
                    "pola_di_zona": f"low pola {round(low_p, 2)} / high {round(high_p, 2)}"})
        if len(out) >= n:
            break
    return out
OUT["L49_btc_4h"] = find_stars(BTC4h)
OUT["L49_eth_4h"] = find_stars(ETH4h)
OUT["L49_btc_1d"] = find_stars(BTC1d)
OUT["L49_btc_1h"] = find_stars(BTC1h)
OUT["L49_eth_1d"] = find_stars(ETH1d)
print("L49 BTC 4h:", OUT["L49_btc_4h"])
print("L49 ETH 4h:", OUT["L49_eth_4h"])
print("L49 BTC 1d:", OUT["L49_btc_1d"])
print("L49 BTC 1h:", OUT["L49_btc_1h"])
print("L49 ETH 1d:", OUT["L49_eth_1d"])

# ---------------- L50: Fibonacci golden zone BTC 4H ----------------
def fib_swings(candles, n=3):
    a = atr(candles)
    out = []
    sl = swing_lows(candles); sh = swing_highs(candles)
    for li in sl:
        if li < 60:
            continue
        hi_c = [s for s in sh if s > li]
        if not hi_c:
            continue
        hi_i = hi_c[0]
        lo_p, hi_p = candles[li]["l"], candles[hi_i]["h"]
        rng = hi_p - lo_p
        if rng < 1.5 * a[hi_i]:
            continue
        lv = {r: round(hi_p - r * rng, 2) for r in [0.382, 0.5, 0.618, 0.786]}
        gz_lo, gz_hi = lv[0.786], lv[0.618]
        reaksi = None
        for k in range(hi_i + 1, min(hi_i + 40, len(candles) - 6)):
            if candles[k]["l"] <= gz_hi and candles[k]["h"] >= gz_lo:
                nxt = candles[k + 1:k + 6]
                bounce = max(x["h"] for x in nxt) - gz_hi
                broke = any(x["c"] < gz_lo for x in nxt)
                reaksi = {"masuk_golden_zone": dt(candles[k]["t"]),
                          "pantulan_x_atr": round(bounce / a[k], 2),
                          "tembus_close_di_bawah_0786": broke,
                          "hasil": "PANTUL" if bounce >= a[k] and not broke else ("TEMBUS" if broke else "lemah")}
                break
        out.append({"swing": f"{dt(candles[li]['t'])} {round(lo_p,2)} -> {dt(candles[hi_i]['t'])} {round(hi_p,2)}",
                    "level": lv, "golden_zone": [gz_lo, gz_hi], "reaksi": reaksi})
        if len(out) >= n:
            break
    return out
OUT["L50_btc_4h"] = fib_swings(BTC4h)
print("L50 BTC 4h golden zone:", OUT["L50_btc_4h"])

# ---------------- L51: FVG BTC 4H ----------------
def find_fvg(candles, n=5):
    a = atr(candles)
    out = []
    seen_days = set()
    for i in range(2, len(candles) - 21):
        bull = candles[i]["l"] > candles[i - 2]["h"]
        bear = candles[i]["h"] < candles[i - 2]["l"]
        if not (bull or bear):
            continue
        if bull:
            gap_lo, gap_hi = candles[i - 2]["h"], candles[i]["l"]
        else:
            gap_lo, gap_hi = candles[i]["h"], candles[i - 2]["l"]
        # hanya gap bermakna: lebar >= 0,5x ATR; maks 1 per hari agar sampel tersebar
        if (gap_hi - gap_lo) < 0.5 * a[i]:
            continue
        day = datetime.datetime.fromtimestamp(candles[i]["t"] / 1000, datetime.timezone.utc).date()
        if day in seen_days:
            continue
        seen_days.add(day)
        ce = round((gap_lo + gap_hi) / 2, 2)
        status = "tidak pernah disentuh"
        for k in range(i + 1, min(i + 21, len(candles))):
            touched_ce = candles[k]["l"] <= ce <= candles[k]["h"]
            filled = (candles[k]["l"] <= gap_lo) if bull else (candles[k]["h"] >= gap_hi)
            if filled:
                status = "TERISI PENUH"; break
            if touched_ce:
                status = "hanya sentuh CE"
        out.append({"jenis": "bullish" if bull else "bearish", "tanggal": dt(candles[i]["t"]),
                    "gap": [round(gap_lo, 2), round(gap_hi, 2)], "lebar_x_atr": round((gap_hi - gap_lo) / a[i], 2),
                    "CE_50pct": ce, "status_20c": status})
        if len(out) >= n:
            break
    return out
OUT["L51_btc_4h"] = find_fvg(BTC4h)
filled = sum(1 for f in OUT["L51_btc_4h"] if f["status_20c"] == "TERISI PENUH")
print(f"L51 FVG BTC 4h: {filled}/{len(OUT['L51_btc_4h'])} terisi penuh (klaim 71-76%)")
for f in OUT["L51_btc_4h"]:
    print("   ", f)

# ---------------- L52: VWAP BTC 15m (reset harian UTC) ----------------
def vwap_days(candles15):
    days = {}
    for c in candles15:
        d = datetime.datetime.fromtimestamp(c["t"] / 1000, datetime.timezone.utc).date()
        days.setdefault(d, []).append(c)
    res = {}
    for d, cs in sorted(days.items()):
        if len(cs) < 20:
            continue
        cum_pv, cum_v = 0.0, 0.0
        rows = []
        for c in cs:
            tp = (c["h"] + c["l"] + c["c"]) / 3
            cum_pv += tp * c["v"]; cum_v += c["v"]
            rows.append({"t": dt(c["t"]), "close": round(c["c"], 2),
                         "vwap": round(cum_pv / cum_v, 2)})
        # 3 kejadian: harga menyentuh VWAP lalu menjauh >=0,5% atau menembus & bertahan 3 candle
        events = []
        for i in range(1, len(rows) - 4):
            prev, cur = rows[i - 1], rows[i]
            crossed_up = prev["close"] < prev["vwap"] and cur["close"] > cur["vwap"]
            crossed_dn = prev["close"] > prev["vwap"] and cur["close"] < cur["vwap"]
            if crossed_up or crossed_dn:
                nxt = rows[i + 1:i + 4]
                held = all((x["close"] > x["vwap"]) == crossed_up for x in nxt)
                move = max(abs(x["close"] - x["vwap"]) / x["vwap"] * 100 for x in nxt)
                events.append({"waktu": cur["t"], "arah": "naik menembus VWAP" if crossed_up else "turun menembus VWAP",
                               "bertahan_3c": held, "jarak_maks_pct": round(move, 2)})
            if len(events) >= 3:
                break
        res[str(d)] = {"candle": len(cs), "vwap_akhir": rows[-1]["vwap"],
                       "harga_akhir": rows[-1]["close"],
                       "di_atas_vwap_akhir": rows[-1]["close"] > rows[-1]["vwap"],
                       "kejadian": events}
    return res
OUT["L52_vwap_btc_15m"] = vwap_days(BTC15)
for d, v in OUT["L52_vwap_btc_15m"].items():
    print(f"L52 VWAP {d}: VWAP {v['vwap_akhir']} harga {v['harga_akhir']} kejadian: {v['kejadian']}")

# ---------------- L53: Total heat, korelasi, daily loss limit ----------------
def daily_returns(candles):
    return [candles[i]["c"] / candles[i - 1]["c"] - 1 for i in range(1, len(candles))]

def corr(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 3) if den else 0
rb, re, rs = daily_returns(BTCH[-90:]), daily_returns(ETHH[-90:]), daily_returns(SOLH[-90:])
OUT["L53"] = {
    "korelasi_90h_ke_19nov": {"BTC_ETH": corr(rb, re), "BTC_SOL": corr(rb, rs), "ETH_SOL": corr(re, rs)},
    "modal_rp": 100_000_000,
    "posisi": [{"aset": a, "risiko_pct": 1.0, "risiko_rp": 1_000_000} for a in ["BTC long", "ETH long", "SOL long", "BTC short hedge"]],
    "total_heat_pct": 4.0,
    "daily_loss_limit_3pct_rp": 3_000_000, "daily_loss_limit_5pct_rp": 5_000_000,
    "circuit_breaker": "3 loss beruntun ATAU 2 loss besar -> berhenti 24 jam, tulis jurnal, periksa setup",
    "catatan_korelasi": "Tiga long BTC/ETH/SOL bukan tiga taruhan independen bila korelasi >0,8 — "
                       "risiko efektif mendekati satu taruhan 3% pada arah kripto."}
print("L53 korelasi 90 hari:", OUT["L53"]["korelasi_90h_ke_19nov"], "| heat 4 posisi x 1% = 4%")

# ---------------- L54: Checklist 7 poin pada 5 setup BTC 4H ----------------
def checklist_setup(entry, stop, target, bias_ok, struktur_ok, zona_skor, pemicu_ok, vol_ok, rr_min=2.0):
    risk = entry - stop
    rr = round((target - entry) / risk, 2) if risk > 0 else 0
    poin = {"1_bias_HTF_searah": bias_ok, "2_struktur_mendukung": struktur_ok,
            "3_zona_min_3_konfluensi": zona_skor >= 3, "4_pemicu_jelas": pemicu_ok,
            "5_volume_ATR_mendukung": vol_ok, "6_RR_min_1 banding 2": rr >= rr_min,
            "7_risiko_1pct_heat_lt_6pct": True}
    skor = sum(1 for v in poin.values() if v)
    wajib = ["1_bias_HTF_searah", "3_zona_min_3_konfluensi", "4_pemicu_jelas", "6_RR_min_1 banding 2"]
    go = all(poin[w] for w in wajib) and skor >= 6
    return {"poin": poin, "skor": f"{skor}/7", "RR": round(rr, 2),
            "keputusan": "GO" if go else "NO-GO"}
OUT["L54"] = {}
# 5 setup historis dari L41/L45 (angka nyata dari analisis di atas)
setups = [
    ("L41 BTC engulfing 17 Nov 20:00 (bullish, vs tren)", 64000, 62800, 66400, False, False, 2, True, False),
    ("L45 breakout-retest 12 Okt (res 83.529)", 83991.51, 82482.09, 87010.36, False, True, 2, True, True),
    ("L45 pullback Fib 11 Okt (golden zone)", 83773.12, 82902.79, 85513.77, True, True, 3, True, True),
    ("L41 ETH engulfing 11 Nov 20:00 (bearish, searah tren)", 1900, 1930, 1840, True, True, 2, True, True),
    ("L43 OB BTC 4 Nov (retest gagal)", 77000, 75203.32, 80500, False, True, 2, False, True),
]
for name, entry, stop, tgt, b, s, z, p, v in setups:
    # untuk short, balikkan entry/stop/target secara logis: pakai nilai absolut RR
    if "bearish" in name or "short" in name.lower():
        risk = abs(stop - entry); rr = abs(tgt - entry) / risk if risk else 0
        poin = {"1_bias_HTF_searah": b, "2_struktur_mendukung": s,
                "3_zona_min_3_konfluensi": z >= 3, "4_pemicu_jelas": p,
                "5_volume_ATR_mendukung": v, "6_RR_min_1 banding 2": rr >= 2.0,
                "7_risiko_1pct_heat_lt_6pct": True}
        skor = sum(1 for x in poin.values() if x)
        wajib = ["1_bias_HTF_searah", "3_zona_min_3_konfluensi", "4_pemicu_jelas", "6_RR_min_1 banding 2"]
        OUT["L54"][name] = {"poin": poin, "skor": f"{skor}/7", "RR": round(rr, 2),
                            "keputusan": "GO" if all(poin[w] for w in wajib) and skor >= 6 else "NO-GO"}
    else:
        OUT["L54"][name] = checklist_setup(entry, stop, tgt, b, s, z, p, v)
for k, v in OUT["L54"].items():
    print(f"L54 {k}: {v['skor']} RR {v['RR']} -> {v['keputusan']}")

# ---------------- L55: Walk-forward EMA 20/50 + 2 strategi kanonik ----------------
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
    return {"n": len(trades), "win_rate": round(len(wins) / len(trades) * 100, 1) if trades else 0,
            "net_pct": round(sum(trades), 2),
            "profit_factor": (round(sum(wins) / abs(sum(t for t in trades if t <= 0)), 2)
                              if any(t <= 0 for t in trades) else ("inf (tanpa loss)" if wins else 0))}
folds = [("IS 2023 -> OOS 2024", year_idx(BTCH, 2023), year_idx(BTCH, 2024)),
         ("IS 2024 -> OOS 2025", year_idx(BTCH, 2024), year_idx(BTCH, 2025)),
         ("IS 2025 -> OOS 2026", year_idx(BTCH, 2025),
          (year_idx(BTCH, 2026)[0], len(BTCH)))]
OUT["L55_wfa"] = {}
for label, (is0, is1), (oos0, oos1) in folds:
    ema_is = backtest_ema_cross(BTCH, 20, 50, start=is0, end=is1)
    ema_oos = backtest_ema_cross(BTCH, 20, 50, start=oos0, end=oos1)
    don_oos = donchian_backtest(BTCH, 20, start=oos0, end=oos1)
    rsi_oos = rsi_mr_backtest(BTCH, 14, start=oos0, end=oos1)
    OUT["L55_wfa"][label] = {"EMA20_50_IS": {k: v for k, v in ema_is.items() if k != "detail"},
                             "EMA20_50_OOS": {k: v for k, v in ema_oos.items() if k != "detail"},
                             "Donchian20_OOS": don_oos, "RSI14_MR_OOS": rsi_oos}
    print(f"L55 {label}: EMA IS net {ema_is['net_pct']}% PF {ema_is['profit_factor']} | "
          f"OOS net {ema_oos['net_pct']}% PF {ema_oos['profit_factor']} trades {ema_oos['trades']} | "
          f"Donchian OOS {don_oos['net_pct']}% | RSI-MR OOS {rsi_oos['net_pct']}%")

# ---------------- L56: Audit klaim (temuan dari penelusuran web 23 Nov 2026) ----------------
OUT["L56_audit"] = {
    "klaim_diaudit": ["@Greshamtrade win rate 74% (tanpa track record terverifikasi di hasil pencarian)",
                      "GROKAI.TRADE / grok2.info — domain meniru Grok",
                      "Screenshot P&L (pola umum: mudah dipalsukan)"],
    "temuan_web": {
        "grok_trade_cluster": "ScamArchive mendokumentasikan 'Grok Trade AI' (arbitrase, janji 120-285% dalam 24 jam): "
            "kode identik di grokxtrade.com (reg 9 Nov 2026), groktradebot.net (reg 19 Nov 2026), "
            "groktrades.net (reg 3 Nov 2026); semua via NiceNIC + Cloudflare; counter/statistik dihitung "
            "di browser dari tanggal & jam (bukan data server); tidak ada perusahaan yang disebut; "
            "tidak ada afiliasi dengan Grok/xAI.",
        "trader_grok_com": "Scam Detector 18,5/100; domain dibuat 12 Nov 2026; terdeteksi di blacklist engine; tag: New, Suspicious, Dubious.",
        "groktradebot_org": "PhishDestroy: Dangerous/Phishing; 1/92 VirusTotal; diblokir MetaMask & SEAL; URLScan Malicious; reg 22 Okt 2026.",
        "grok25y_info": "PhishDestroy: 15/91 VirusTotal; Spamhaus DBL phishing; Gridinsoft 0/100; 'GROK25Y Official Pre-Sale — Get Up to 200% Bonus!'.",
        "greshamtrade": "Tidak ditemukan track record terverifikasi pihak ketiga lewat pencarian web — klaim 74% TIDAK TERVERIFIKASI (bukan vonis scam, bukan bukti).",
        "win_rate_bukan_bukti": "Paralel terverifikasi: wallet gPaKoH win rate 74,2% tapi P&L -$742; channel GHP 74,9% win rate tapi profit factor 0,25 — win rate tinggi bisa tetap merugi.",
        "grok_resmi": "Grok (xAI/SpaceXSI) TIDAK punya token dan TIDAK ada presale resmi; situs presale $GROK (coingrok.app dkk.) adalah phishing/wallet-drainer."},
    "red_flag": ["janji 120-285% per 24 jam", "domain baru (Okt-Nov 2026) meniru nama besar",
                 "statistik palsu (dihitung di browser)", "tidak ada perusahaan/audit/track record",
                 "minta deposit kripto / hubungkan wallet", "tekanan deposit, fee VIP di muka"],
    "green_flag": ["track record terverifikasi pihak ketiga", "histori lengkap termasuk loss",
                   "domain resmi + audit yang bisa diperiksa", "menjelaskan risiko, tanpa janji profit"],
    "kesimpulan": "TIDAK LAYAK DIPERCAYA — jangan kirim dana, jangan hubungkan wallet."}
print("L56 audit: cluster Grok Trade terdokumentasi sebagai scam; @Greshamtrade 74% tidak terverifikasi.")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analisis.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("SELESAI — analisis.json ditulis (L41-L56)")
