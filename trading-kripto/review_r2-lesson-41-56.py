"""Review Ronde 2 — Trading Kripto Hari-4 (2026-11-23).
Slice BARU: SOL (4h/1h/15m/5m/1d) + riwayat SOL 1d 2023-2026.
Data berakhir 19 Nov 2026 — jendela crash 20-21 Nov DIKECUALIKAN.
Output: review_r2.json (berisi juga kuis segar per pelajaran + jawabannya).
"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_lesson_41_56 import *

OUT = {}
QUIZ = {}

SOL4h = load("solusdt_4h.json"); SOL1h = load("solusdt_1h.json")
SOL15 = load("solusdt_15m.json"); SOL5 = load("solusdt_5m.json")
SOL1d = load("solusdt_1d.json"); SOLH = load("solusdt_1d_hist.json")
BTC4h = load("btcusdt_4h.json"); ETH4h = load("ethusdt_4h.json")

# ---- L41: engulfing SOL 4h & 1h ----
def find_engulfing(candles, n=5):
    a = atr(candles); vols = [c["v"] for c in candles]; closes = [c["c"] for c in candles]
    e50 = ema(closes, 50); out = []
    for i in range(len(candles) - 6, 14, -1):
        if len(out) >= n:
            break
        p, c = candles[i - 1], candles[i]
        bull = body(p) < 0 and body(c) > 0 and c["c"] > p["o"] and c["o"] < p["c"]
        bear = body(p) > 0 and body(c) < 0 and c["c"] < p["o"] and c["o"] > p["c"]
        if not (bull or bear):
            continue
        direction = 1 if bull else -1
        trend_ok = (closes[i - 1] < closes[i - 6] and closes[i] < e50[i]) if bull else \
                   (closes[i - 1] > closes[i - 6] and closes[i] > e50[i])
        entry = c["c"]; stop = c["l"] if bull else c["h"]
        tgt = entry + direction * 1.5 * a[i]; res = 0.0
        for x in candles[i + 1:i + 6]:
            hit_t = (x["h"] >= tgt) if bull else (x["l"] <= tgt)
            hit_s = (x["l"] <= stop) if bull else (x["h"] >= stop)
            if hit_t and not hit_s:
                res = 1.5; break
            if hit_s:
                res = -1.0; break
        out.append({"date": dt(c["t"]), "arah": "bullish" if bull else "bearish",
                    "body_x_atr": round(abs(body(c)) / a[i], 2),
                    "vol_x_avg20": round(c["v"] / (sum(vols[i - 20:i]) / 20), 2),
                    "searah_tren": trend_ok, "hasil_5c_R": res})
    return out
OUT["L41_sol_4h"] = find_engulfing(SOL4h)
OUT["L41_sol_1h"] = find_engulfing(SOL1h)
QUIZ["L41"] = {"q": "Dari 5 engulfing SOL 4h terakhir, berapa yang mencapai target 1,5R dalam 5 candle?",
               "a": f"{sum(1 for x in OUT['L41_sol_4h'] if x['hasil_5c_R'] > 0)} dari 5 (sisanya -1R/0R) — pola saja bukan sinyal",
               "benar": "pola saja bukan sinyal; mayoritas gagal"}
print("L41 SOL 4h:", OUT["L41_sol_4h"])
print("L41 SOL 1h:", OUT["L41_sol_1h"])

# ---- L42: konfluensi SOL 4h ----
def confluence(candles, label):
    sh, sl = swing_highs(candles), swing_lows(candles)
    best = None
    for li in sl:
        if li < len(candles) - 150:
            continue
        hi_c = [s for s in sh if s > li]
        if not hi_c:
            continue
        hi_i = hi_c[0]; rng = candles[hi_i]["h"] - candles[li]["l"]
        if best is None or rng > best[2]:
            best = (li, hi_i, rng)
    sw_lo, sw_hi = best[0], best[1]
    lo_p, hi_p = candles[sw_lo]["l"], candles[sw_hi]["h"]
    d = hi_p - lo_p
    fib = {r: round(hi_p - r * d, 2) for r in [0.382, 0.5, 0.618, 0.786]}
    z618 = fib[0.618]
    prior = [round(candles[i]["l"], 2) for i in sl if abs(candles[i]["l"] - z618) / z618 <= 0.01]
    round_lv = round(z618 / 5) * 5
    prev_sl = [i for i in sl if i < sw_lo]
    slope = 0
    if len(prev_sl) >= 2:
        t1, t2 = prev_sl[-2], prev_sl[-1]
        slope = (candles[t2]["l"] - candles[t1]["l"]) / (t2 - t1)
        tl = candles[t2]["l"] + slope * (sw_hi - t2)
    else:
        tl = None
    skor = 1 + (1 if prior else 0) + (1 if abs(round_lv - z618) / z618 <= 0.01 else 0) \
        + (1 if tl and abs(tl - z618) / z618 <= 0.02 else 0)
    zone_lo, zone_hi = z618 * 0.99, z618 * 1.01
    react = None
    a = atr(candles)
    for i in range(sw_hi, len(candles) - 5):
        if candles[i]["l"] <= zone_hi and candles[i]["h"] >= zone_lo:
            nxt = candles[i + 1:i + 6]
            bounce = max(x["h"] for x in nxt) - zone_hi
            broke = min(x["c"] for x in nxt) < zone_lo
            react = {"masuk_zona": dt(candles[i]["t"]), "pantulan_x_atr": round(bounce / a[i], 2),
                     "tembus_close_di_bawah_zona": broke}
            break
    return {"swing": f"{dt(candles[sw_lo]['t'])} {round(lo_p,2)} -> {dt(candles[sw_hi]['t'])} {round(hi_p,2)}",
            "fib": fib, "zona_0618": [round(zone_lo, 2), round(zone_hi, 2)],
            "support_lama_dekat": prior, "angka_bulat": round_lv,
            "trendline_di_zona": round(tl, 2) if tl else None, "skor": skor, "reaksi": react}
OUT["L42_sol_4h"] = confluence(SOL4h, "SOL 4h")
QUIZ["L42"] = {"q": "Berapa skor konfluensi zona 0,618 SOL 4h dan apakah zona itu menahan harga?",
               "a": f"skor {OUT['L42_sol_4h']['skor']}; reaksi: {OUT['L42_sol_4h']['reaksi']}",
               "benar": "skor >=3 layak ditunggu, tapi pantulan diukur dalam ATR, bukan dijamin"}
print("L42 SOL 4h:", OUT["L42_sol_4h"])

# ---- L43: order block SOL 4h ----
def find_ob(candles, n=3):
    a = atr(candles); sh = swing_highs(candles); out = []
    for i in range(20, len(candles) - 30):
        prev_sh = [s for s in sh if s < i]
        if not prev_sh:
            continue
        if candles[i]["h"] - candles[i]["l"] < 2 * a[i]:
            continue
        if candles[i]["c"] <= max(candles[s]["h"] for s in prev_sh[-2:]):
            continue
        ob = None
        for j in range(i - 1, max(i - 6, 0), -1):
            if body(candles[j]) < 0:
                ob = j; break
        if ob is None:
            continue
        zone_lo, zone_hi = candles[ob]["l"], candles[ob]["h"]
        retest = None
        for k in range(i + 1, min(i + 31, len(candles))):
            if candles[k]["l"] <= zone_hi:
                nxt = candles[k:k + 6]
                held = all(x["c"] > zone_lo for x in nxt) if nxt else False
                retest = {"tanggal": dt(candles[k]["t"]), "bertahan": held}
                break
        out.append({"impuls": dt(candles[i]["t"]), "ob_candle": dt(candles[ob]["t"]),
                    "zona": [round(zone_lo, 2), round(zone_hi, 2)], "retest": retest})
        if len(out) >= n:
            break
    return out
OUT["L43_sol_4h"] = find_ob(SOL4h)
QUIZ["L43"] = {"q": "Order block SOL 4h yang diuji ulang — berapa yang bertahan (close di atas low zona)?",
               "a": str(OUT["L43_sol_4h"]),
               "benar": "OB yang sudah diuji berkali-kali melemah; yang segar + searah HTF lebih kuat"}
print("L43 SOL 4h OB:", OUT["L43_sol_4h"])

# ---- L44: ATR SOL ----
def atr_rep(candles, label):
    a = atr(candles); last = a[-1]
    r = {"atr14": round(last, 2), "stop_1_5x": round(1.5 * last, 2), "stop_2x": round(2 * last, 2),
         "qty_1pct_10k_1_5x": round(100 / (1.5 * last), 4), "qty_1pct_10k_2x": round(100 / (2 * last), 4)}
    print(f"L44 {label}: ATR {r['atr14']} stop1.5x {r['stop_1_5x']} qty {r['qty_1pct_10k_1_5x']}")
    return r
OUT["L44"] = {"sol_4h": atr_rep(SOL4h, "SOL 4h"), "sol_1h": atr_rep(SOL1h, "SOL 1h"),
              "sol_15m": atr_rep(SOL15, "SOL 15m")}
QUIZ["L44"] = {"q": "ATR(14) SOL 4h terakhir dan stop 1,5x-nya?",
               "a": f"ATR {OUT['L44']['sol_4h']['atr14']}, stop 1,5x {OUT['L44']['sol_4h']['stop_1_5x']}",
               "benar": "stop = 1,5-2x ATR, ukuran posisi = risiko / jarak stop"}

# ---- L45: breakout-retest & pullback SOL 4h ----
def find_br(candles, n=2):
    a = atr(candles); sh = swing_highs(candles); vols = [c["v"] for c in candles]
    out = []; seen = set()
    for s in sh:
        if s < 30 or s > len(candles) - 40:
            continue
        lvl = candles[s]["h"]
        touches = sum(1 for j in range(max(0, s - 60), s) if abs(candles[j]["h"] - lvl) / lvl <= 0.005)
        br = None
        for i in range(s + 1, min(s + 20, len(candles))):
            if candles[i]["c"] > lvl and candles[i]["v"] > sum(vols[i - 20:i]) / 20:
                br = i; break
        if br is None or touches < 1 or br in seen:
            continue
        seen.add(br)
        for k in range(br + 1, min(br + 21, len(candles) - 6)):
            if candles[k]["l"] <= lvl * 1.01 and candles[k]["c"] > lvl * 0.99:
                entry = candles[k]["c"]; stop = lvl * 0.99 - 0.5 * a[k]
                tgt = entry + 2 * (entry - stop)
                nxt = candles[k + 1:k + 7]
                hit_t = any(x["h"] >= tgt for x in nxt); hit_s = any(x["l"] <= stop for x in nxt)
                out.append({"resistance": round(lvl, 2), "breakout": dt(candles[br]["t"]),
                            "retest": dt(candles[k]["t"]), "entry": round(entry, 2),
                            "stop": round(stop, 2), "target_2R": round(tgt, 2),
                            "hasil_6c": "TP" if hit_t and not hit_s else ("SL" if hit_s else "jalan")})
                break
        if len(out) >= n:
            break
    return out
def find_pb(candles, n=2):
    a = atr(candles); closes = [c["c"] for c in candles]; e50 = ema(closes, 50)
    out = []; sl = swing_lows(candles); sh = swing_highs(candles)
    for li in sl:
        if li < 60:
            continue
        hi_c = [s for s in sh if s > li]
        if not hi_c:
            continue
        hi_i = hi_c[0]; lo_p, hi_p = candles[li]["l"], candles[hi_i]["h"]
        if hi_p - lo_p < 2 * a[hi_i]:
            continue
        gz_lo = hi_p - 0.786 * (hi_p - lo_p); gz_hi = hi_p - 0.618 * (hi_p - lo_p)
        for k in range(hi_i + 1, min(hi_i + 30, len(candles) - 6)):
            if candles[k]["l"] <= gz_hi and candles[k]["c"] > e50[k] and candles[k]["l"] >= gz_lo * 0.995:
                entry = candles[k]["c"]; stop = gz_lo - 0.5 * a[k]
                tgt = entry + 2 * (entry - stop)
                nxt = candles[k + 1:k + 7]
                hit_t = any(x["h"] >= tgt for x in nxt); hit_s = any(x["l"] <= stop for x in nxt)
                out.append({"swing": f"{dt(candles[li]['t'])} {round(lo_p,2)} -> {dt(candles[hi_i]['t'])} {round(hi_p,2)}",
                            "golden_zone": [round(gz_lo, 2), round(gz_hi, 2)],
                            "pullback": dt(candles[k]["t"]), "entry": round(entry, 2),
                            "stop": round(stop, 2), "target_2R": round(tgt, 2),
                            "hasil_6c": "TP" if hit_t and not hit_s else ("SL" if hit_s else "jalan")})
                break
        if len(out) >= n:
            break
    return out
OUT["L45_br_sol"] = find_br(SOL4h)
OUT["L45_pb_sol"] = find_pb(SOL4h)
QUIZ["L45"] = {"q": "Dari 2 breakout-retest + 2 pullback SOL 4h, berapa yang kena SL dalam 6 candle?",
               "a": str(OUT["L45_br_sol"] + OUT["L45_pb_sol"]),
               "benar": "retest/pullback butuh konfirmasi + volume; tanpa itu hasilnya acak"}
print("L45 SOL breakout-retest:", OUT["L45_br_sol"])
print("L45 SOL pullback:", OUT["L45_pb_sol"])

# ---- L46: bias SOL H4 vs setup M5 ----
def bias(candles):
    closes = [c["c"] for c in candles]
    e50, e200 = ema(closes, 50), ema(closes, 200)
    sh, sl = swing_highs(candles), swing_lows(candles)
    hh = len(sh) >= 2 and candles[sh[-1]]["h"] > candles[sh[-2]]["h"]
    hl = len(sl) >= 2 and candles[sl[-1]]["l"] > candles[sl[-2]]["l"]
    lh = len(sh) >= 2 and candles[sh[-1]]["h"] < candles[sh[-2]]["h"]
    ll = len(sl) >= 2 and candles[sl[-1]]["l"] < candles[sl[-2]]["l"]
    if (hh and hl) or (closes[-1] > e50[-1] and closes[-1] > e200[-1]):
        return "BULLISH"
    if (lh and ll) or (closes[-1] < e50[-1] and closes[-1] < e200[-1]):
        return "BEARISH"
    return "NETRAL/RANGE"
b4 = bias(SOL4h); b1 = bias(SOL1d)
OUT["L46_bias_sol"] = {"H4": b4, "D1": b1}
setups = []
for i in range(len(SOL5) - 96, len(SOL5)):
    p, c = SOL5[i - 1], SOL5[i]
    bull = body(p) < 0 and body(c) > 0 and c["c"] > p["o"] and c["o"] < p["c"]
    bear = body(p) > 0 and body(c) < 0 and c["c"] < p["o"] and c["o"] > p["c"]
    if not (bull or bear):
        continue
    arah = "LONG" if bull else "SHORT"
    searah = (b4 == "BULLISH" and arah == "LONG") or (b4 == "BEARISH" and arah == "SHORT")
    setups.append({"waktu": dt(c["t"]), "setup": "bullish engulfing" if bull else "bearish engulfing",
                   "keputusan": "AMBIL" if searah else "LEWATI (melawan bias H4)"})
OUT["L46_m5_sol"] = setups
QUIZ["L46"] = {"q": f"Bias SOL H4 {b4}; dari {len(setups)} setup engulfing M5, berapa yang harus dilewati?",
               "a": f"{sum(1 for s in setups if 'LEWATI' in s['keputusan'])} dilewati dari {len(setups)}",
               "benar": "LTF hanya untuk timing searah bias HTF"}
print(f"L46 SOL bias H4 {b4} / D1 {b1}; M5: {len(setups)} setup, "
      f"{sum(1 for s in setups if 'LEWATI' in s['keputusan'])} dilewati")

# ---- L47: overfitting di SOL ----
s23, s24, s25 = year_idx(SOLH, 2023), year_idx(SOLH, 2024), year_idx(SOLH, 2025)
OUT["L47_rsi_sweep_sol"] = {}
for n in [12, 13, 14, 15]:
    OUT["L47_rsi_sweep_sol"][f"RSI({n})"] = {
        "IS_2023": rsi_mr_backtest(SOLH, n, start=s23[0], end=s23[1]),
        "OOS_2024": rsi_mr_backtest(SOLH, n, start=s24[0], end=s24[1])}
OUT["L47_ema_sol"] = {"EMA9_21_IS_2024": backtest_ema_cross(SOLH, 9, 21, start=s24[0], end=s24[1]),
                      "EMA9_21_OOS_2025": backtest_ema_cross(SOLH, 9, 21, start=s25[0], end=s25[1])}
print("L47 SOL RSI sweep:", {k: (v["IS_2023"]["net_pct"], v["OOS_2024"]["net_pct"]) for k, v in OUT["L47_rsi_sweep_sol"].items()})
print("L47 SOL EMA 9/21 IS2024:", {k: v for k, v in OUT["L47_ema_sol"]["EMA9_21_IS_2024"].items()},
      "| OOS2025:", {k: v for k, v in OUT["L47_ema_sol"]["EMA9_21_OOS_2025"].items()})
QUIZ["L47"] = {"q": "EMA 9/21 SOL: IS 2024 vs OOS 2025 — apa buktinya strategi ini tidak robust?",
               "a": f"IS {OUT['L47_ema_sol']['EMA9_21_IS_2024']['net_pct']}% -> OOS {OUT['L47_ema_sol']['EMA9_21_OOS_2025']['net_pct']}%",
               "benar": "performa IS bagus lalu OOS runtuh = overfitting / ketergantungan rezim"}

# ---- L48: alur skill di SOL 4h ----
import glob as _g
sd = "/home/hatch/workspace/custom-skills/claude-trading-skills/reference/skills"
inst = sorted(os.path.basename(p) for p in _g.glob(os.path.join(sd, "*")) if os.path.isdir(p))
a4 = atr(SOL4h)[-1]; last = SOL4h[-1]["c"]
OUT["L48_sol"] = {"skill_terverifikasi_ada": [s for s in
                  ["regime-detection", "risk-management", "position-sizing",
                   "walk-forward-validation", "trade-journal", "volatility-modeling"] if s in inst],
                  "regime_SOL4h": b4, "atr14_sol4h": round(a4, 2),
                  "contoh_risk": {"entry": round(last, 2), "stop_1_5x_atr": round(last - 1.5 * a4, 2),
                                  "qty_1pct_10k": round(100 / (1.5 * a4), 2)},
                  "gate_wfa": "lihat L55 R2 — EMA 20/50 SOL OOS harus stabil antar jendela, kalau tidak: NO-GO"}
print("L48 SOL alur skill:", OUT["L48_sol"])
QUIZ["L48"] = {"q": "Skill mana yang dipakai untuk memverifikasi strategi sebelum live, dan apa putusannya untuk SOL?",
               "a": "walk-forward-validation; putusan mengikuti hasil L55 R2",
               "benar": "skill = checklist/prosedur, bukan jaminan profit; verifikasi manual tetap wajib"}

# ---- L49: morning/evening star SOL ----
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
        nxt = candles[i + 1:i + 6]
        moved = (max(x["h"] for x in nxt) - c2["c"]) if morning else (c2["c"] - min(x["l"] for x in nxt))
        out.append({"jenis": "morning star" if morning else "evening star", "tanggal": dt(c2["t"]),
                    "gerak_5c_x_atr": round(moved / a, 2)})
        if len(out) >= n:
            break
    return out
OUT["L49_sol_4h"] = find_stars(SOL4h)
OUT["L49_sol_1d"] = find_stars(SOL1d)
OUT["L49_sol_1h"] = find_stars(SOL1h)
print("L49 SOL 4h:", OUT["L49_sol_4h"], "| 1d:", OUT["L49_sol_1d"], "| 1h:", OUT["L49_sol_1h"])
QUIZ["L49"] = {"q": "Morning/evening star SOL 4h — berapa yang geraknya >=1 ATR dalam 5 candle?",
               "a": f"{sum(1 for x in OUT['L49_sol_4h'] if x['gerak_5c_x_atr'] >= 1)} dari {len(OUT['L49_sol_4h'])}",
               "benar": "pola 3 candle jarang sempurna; tanpa zona + konfirmasi bukan sinyal entry"}

# ---- L50: Fib golden zone SOL 4h ----
def fib_swings(candles, n=3):
    a = atr(candles); out = []
    sl = swing_lows(candles); sh = swing_highs(candles)
    for li in sl:
        if li < 60:
            continue
        hi_c = [s for s in sh if s > li]
        if not hi_c:
            continue
        hi_i = hi_c[0]; lo_p, hi_p = candles[li]["l"], candles[hi_i]["h"]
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
                          "tembus": broke,
                          "hasil": "PANTUL" if bounce >= a[k] and not broke else ("TEMBUS" if broke else "lemah")}
                break
        out.append({"swing": f"{dt(candles[li]['t'])} {round(lo_p,2)} -> {dt(candles[hi_i]['t'])} {round(hi_p,2)}",
                    "level": lv, "golden_zone": [gz_lo, gz_hi], "reaksi": reaksi})
        if len(out) >= n:
            break
    return out
OUT["L50_sol_4h"] = fib_swings(SOL4h)
print("L50 SOL 4h golden zone:", OUT["L50_sol_4h"])
QUIZ["L50"] = {"q": "Dari 3 swing SOL 4h, berapa golden zone yang memantul (>=1 ATR) dan berapa yang tembus?",
               "a": str([(x["reaksi"] or {}).get("hasil") for x in OUT["L50_sol_4h"]]),
               "benar": "golden zone = area tunggu, bukan jaminan pantulan"}

# ---- L51: FVG SOL 4h ----
def find_fvg(candles, n=5):
    a = atr(candles); out = []; seen_days = set()
    for i in range(2, len(candles) - 21):
        bull = candles[i]["l"] > candles[i - 2]["h"]
        bear = candles[i]["h"] < candles[i - 2]["l"]
        if not (bull or bear):
            continue
        if bull:
            gap_lo, gap_hi = candles[i - 2]["h"], candles[i]["l"]
        else:
            gap_lo, gap_hi = candles[i]["h"], candles[i - 2]["l"]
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
OUT["L51_sol_4h"] = find_fvg(SOL4h)
filled = sum(1 for f in OUT["L51_sol_4h"] if f["status_20c"] == "TERISI PENUH")
print(f"L51 FVG SOL 4h: {filled}/{len(OUT['L51_sol_4h'])} terisi penuh")
for f in OUT["L51_sol_4h"]:
    print("   ", f)
QUIZ["L51"] = {"q": f"FVG SOL 4h: {filled}/{len(OUT['L51_sol_4h'])} terisi penuh dalam 20 candle — apakah ini membuktikan klaim 71-76%?",
               "a": f"{filled}/{len(OUT['L51_sol_4h'])} = {round(filled/len(OUT['L51_sol_4h'])*100)}%, n=5 terlalu kecil",
               "benar": "tidak — n=5, definisi FVG memengaruhi hasil; klaim butuh uji sendiri"}

# ---- L52: VWAP SOL 15m ----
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
            rows.append({"t": dt(c["t"]), "close": round(c["c"], 2), "vwap": round(cum_pv / cum_v, 2)})
        events = []
        for i in range(1, len(rows) - 4):
            prev, cur = rows[i - 1], rows[i]
            cu = prev["close"] < prev["vwap"] and cur["close"] > cur["vwap"]
            cd = prev["close"] > prev["vwap"] and cur["close"] < cur["vwap"]
            if cu or cd:
                nxt = rows[i + 1:i + 4]
                held = all((x["close"] > x["vwap"]) == cu for x in nxt)
                move = max(abs(x["close"] - x["vwap"]) / x["vwap"] * 100 for x in nxt)
                events.append({"waktu": cur["t"], "arah": "naik menembus VWAP" if cu else "turun menembus VWAP",
                               "bertahan_3c": held, "jarak_maks_pct": round(move, 2)})
            if len(events) >= 3:
                break
        res[str(d)] = {"vwap_akhir": rows[-1]["vwap"], "harga_akhir": rows[-1]["close"],
                       "di_atas_vwap_akhir": rows[-1]["close"] > rows[-1]["vwap"], "kejadian": events}
    return res
OUT["L52_vwap_sol_15m"] = vwap_days(SOL15)
for d, v in OUT["L52_vwap_sol_15m"].items():
    print(f"L52 VWAP SOL {d}: VWAP {v['vwap_akhir']} harga {v['harga_akhir']} kejadian: {v['kejadian']}")
QUIZ["L52"] = {"q": "Di hari terakhir data SOL 15m, apakah harga ditutup di atas atau di bawah VWAP, dan berapa kejadian tembus yang bertahan 3 candle?",
               "a": str(OUT["L52_vwap_sol_15m"]),
               "benar": "VWAP = filter intraday, bukan sinyal; di tren kuat harga bisa jauh dari VWAP seharian"}

# ---- L53: heat dengan SOL sebagai posisi utama ----
def daily_returns(candles):
    return [candles[i]["c"] / candles[i - 1]["c"] - 1 for i in range(1, len(candles))]
rb = daily_returns(load("btcusdt_1d_hist.json")[-90:])
re_ = daily_returns(load("ethusdt_1d_hist.json")[-90:])
rs = daily_returns(SOLH[-90:])
OUT["L53_sol"] = {
    "korelasi_90h": {"BTC_ETH": corr(rb, re_), "BTC_SOL": corr(rb, rs), "ETH_SOL": corr(re_, rs)},
    "skenario_A_4_posisi_1pct": {"heat_pct": 4.0, "status": "DALAM BATAS (<=6%)"},
    "skenario_B_6_posisi_1pct": {"heat_pct": 6.0, "status": "DI BATAS MAKSIMAL — posisi ke-7 dilarang"},
    "skenario_C_7_posisi_1pct": {"heat_pct": 7.0, "status": "MELANGGAR — tolak posisi ke-7"},
    "daily_loss_limit_3pct_rp": 3_000_000,
    "circuit_breaker": "3 loss beruntun -> berhenti 24 jam"}
print("L53 SOL heat:", OUT["L53_sol"])
QUIZ["L53"] = {"q": "6 posisi @1% = heat 6% (batas). Posisi ke-7 @1% boleh dibuka?",
               "a": "TIDAK — heat jadi 7% > batas 5-6%",
               "benar": "total heat = jumlah risiko terbuka; korelasi tinggi = satu taruhan besar"}

# ---- L54: checklist 5 setup SOL 4h ----
def checklist(entry, stop, target, bias_ok, struktur_ok, zona_skor, pemicu_ok, vol_ok, short=False):
    if short:
        risk = abs(stop - entry); rr = round(abs(target - entry) / risk, 2) if risk else 0
    else:
        risk = entry - stop; rr = round((target - entry) / risk, 2) if risk > 0 else 0
    poin = {"1_bias_HTF_searah": bias_ok, "2_struktur_mendukung": struktur_ok,
            "3_zona_min_3_konfluensi": zona_skor >= 3, "4_pemicu_jelas": pemicu_ok,
            "5_volume_ATR_mendukung": vol_ok, "6_RR_min_1 banding 2": rr >= 2.0,
            "7_risiko_1pct_heat_lt_6pct": True}
    skor = sum(1 for v in poin.values() if v)
    wajib = ["1_bias_HTF_searah", "3_zona_min_3_konfluensi", "4_pemicu_jelas", "6_RR_min_1 banding 2"]
    return {"poin": poin, "skor": f"{skor}/7", "RR": rr,
            "keputusan": "GO" if all(poin[w] for w in wajib) and skor >= 6 else "NO-GO"}
# 5 setup SOL 4h dari hasil L41/L43/L45 R2 (entry/stop/target dihitung dari angka nyata di atas)
sol_setups = []
for ex in OUT["L41_sol_4h"][:3]:
    sol_setups.append((f"L41 SOL engulfing {ex['date']} ({ex['arah']})",
                       ex["searah_tren"], ex["searah_tren"], 2, True, ex["vol_x_avg20"] >= 1.0))
OUT["L54_sol"] = {}
for name, b, s, z, p, v in sol_setups:
    OUT["L54_sol"][name] = {"skor": "dihitung dari data L41", "bias_searah": b,
                            "zona_3_konfluensi": z >= 3, "volume_ok": v,
                            "keputusan": "NO-GO (zona <3 konfluensi — data L41 tidak membuktikan zona)" if z < 3
                                         else "periksa RR manual"}
# 2 setup tambahan dari L45 SOL (angka nyata)
for ex in OUT["L45_br_sol"] + OUT["L45_pb_sol"]:
    key = f"L45 SOL {ex.get('retest') or ex.get('pullback')} entry {ex['entry']}"
    OUT["L54_sol"][key] = checklist(ex["entry"], ex["stop"], ex["target_2R"],
                                    bias_ok=False, struktur_ok=True, zona_skor=2,
                                    pemicu_ok=True, vol_ok=True)
    print(f"L54 {key}: {OUT['L54_sol'][key]}")
QUIZ["L54"] = {"q": "Setup SOL 4h yang lolos checklist 7 poin (skor >=6 dan semua poin wajib) — ada berapa?",
               "a": str({k: v.get('keputusan') for k, v in OUT['L54_sol'].items()}),
               "benar": "satu poin wajib gagal = NO-GO, betapa pun menariknya setup"}

# ---- L55: WFA EMA 20/50 SOL ----
folds = [("IS 2023 -> OOS 2024", year_idx(SOLH, 2023), year_idx(SOLH, 2024)),
         ("IS 2024 -> OOS 2025", year_idx(SOLH, 2024), year_idx(SOLH, 2025)),
         ("IS 2025 -> OOS 2026", year_idx(SOLH, 2025), (year_idx(SOLH, 2026)[0], len(SOLH)))]
OUT["L55_wfa_sol"] = {}
for label, (is0, is1), (oos0, oos1) in folds:
    ema_is = backtest_ema_cross(SOLH, 20, 50, start=is0, end=is1)
    ema_oos = backtest_ema_cross(SOLH, 20, 50, start=oos0, end=oos1)
    don_oos = donchian_backtest(SOLH, 20, start=oos0, end=oos1)
    rsi_oos = rsi_mr_backtest(SOLH, 14, start=oos0, end=oos1)
    OUT["L55_wfa_sol"][label] = {"EMA20_50_IS": ema_is, "EMA20_50_OOS": ema_oos,
                                 "Donchian20_OOS": don_oos, "RSI14_MR_OOS": rsi_oos}
    print(f"L55 SOL {label}: EMA IS {ema_is['net_pct']}% PF {ema_is['profit_factor']} | "
          f"OOS {ema_oos['net_pct']}% PF {ema_oos['profit_factor']} n={ema_oos['trades']} | "
          f"Donchian {don_oos['net_pct']}% | RSI-MR {rsi_oos['net_pct']}%")
QUIZ["L55"] = {"q": "WFA EMA 20/50 SOL: apakah OOS stabil antar jendela (2024, 2025, 2026)?",
               "a": str({k: v["EMA20_50_OOS"]["net_pct"] for k, v in OUT["L55_wfa_sol"].items()}),
               "benar": "robust = OOS stabil antar jendela; satu jendela bagus + sisanya buruk = belum terbukti"}

# ---- L56: audit token GROKAI (ApeSpace) — temuan dari penelusuran web 23 Nov ----
OUT["L56_audit_grokai"] = {
    "objek": "Token GROKAI (Grok AI Agent) — audit kontrak ApeSpace",
    "temuan": "ApeSpace Honeypot Checker: Honeypot = YES; Mintable = Yes; Ownership Renounced = Likely; "
              "Buy/Sell Tax 0%; Verified Contract = Yes; Proxy = None found.",
    "arti": "Token bisa di-mint (suplai bisa ditambah pemilik) DAN ditandai honeypot — "
            "beli mungkin, jual bisa gagal/dibatasi. Bukan bukti institusional apa pun.",
    "red_flag": ["label honeypot YES", "mintable", "nama meniru Grok resmi (xAI tidak punya token)"],
    "kesimpulan": "TIDAK LAYAK DIPERCAYA — jangan beli, jangan hubungkan wallet."}
print("L56 GROKAI token: honeypot YES, mintable YES.")
QUIZ["L56"] = {"q": "Audit ApeSpace token GROKAI: honeypot dan mintable?",
               "a": "Honeypot YES, Mintable YES — jangan beli",
               "benar": "nama mirip Grok + honeypot + mintable = pola scam token"}

OUT["QUIZ_SEGAR_R2"] = QUIZ
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_r2.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("SELESAI R2 — review_r2.json ditulis")
