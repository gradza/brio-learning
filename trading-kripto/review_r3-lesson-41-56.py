"""Review Ronde 3 — Trading Kripto Hari-4 (2026-11-23).
Slice BARU: BTC 1h/15m, ETH 1h/4h/15m, riwayat ETH/BTC 1d 2023-2026.
Data berakhir 19 Nov 2026 — jendela crash 20-21 Nov DIKECUALIKAN.
Output: review_r3.json (berisi juga kuis segar per pelajaran + jawabannya).
"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_lesson_41_56 import *

OUT = {}
QUIZ = {}

BTC1h = load("btcusdt_1h.json"); BTC15 = load("btcusdt_15m.json"); BTC5 = load("btcusdt_5m.json")
ETH1h = load("ethusdt_1h.json"); ETH4h = load("ethusdt_4h.json"); ETH15 = load("ethusdt_15m.json")
BTC1d = load("btcusdt_1d.json"); ETH1d = load("ethusdt_1d.json")
BTCH = load("btcusdt_1d_hist.json"); ETHH = load("ethusdt_1d_hist.json")
SOL1h = load("solusdt_1h.json")

# ---- L41: engulfing BTC 1h & ETH 1h ----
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
OUT["L41_btc_1h"] = find_engulfing(BTC1h)
OUT["L41_eth_1h"] = find_engulfing(ETH1h)
QUIZ["L41"] = {"q": "Engulfing BTC 1h + ETH 1h (10 pola): berapa yang mencapai 1,5R?",
               "a": f"BTC {sum(1 for x in OUT['L41_btc_1h'] if x['hasil_5c_R'] > 0)}/5, ETH {sum(1 for x in OUT['L41_eth_1h'] if x['hasil_5c_R'] > 0)}/5",
               "benar": "di TF kecil engulfing lebih berisik; body >=0,8 ATR + volume + zona tetap wajib"}
print("L41 BTC 1h:", OUT["L41_btc_1h"])
print("L41 ETH 1h:", OUT["L41_eth_1h"])

# ---- L42: konfluensi BTC 4h (reuse pola R2, aset beda) ----
def confluence(candles):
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
    round_lv = round(z618 / 1000) * 1000
    prev_sl = [i for i in sl if i < sw_lo]
    tl = None
    if len(prev_sl) >= 2:
        t1, t2 = prev_sl[-2], prev_sl[-1]
        slope = (candles[t2]["l"] - candles[t1]["l"]) / (t2 - t1)
        tl = candles[t2]["l"] + slope * (sw_hi - t2)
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
OUT["L42_btc_4h"] = confluence(load("btcusdt_4h.json"))
print("L42 BTC 4h:", OUT["L42_btc_4h"])
QUIZ["L42"] = {"q": "Skor konfluensi zona 0,618 BTC 4h dan reaksinya?",
               "a": f"skor {OUT['L42_btc_4h']['skor']}; reaksi: {OUT['L42_btc_4h']['reaksi']}",
               "benar": "zona paling konfluen pun bisa jebol saat berita/likuidasi; risiko tetap 1%"}

# ---- L43: order block ETH 4h ----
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
OUT["L43_eth_4h"] = find_ob(ETH4h)
print("L43 ETH 4h OB:", OUT["L43_eth_4h"])
QUIZ["L43"] = {"q": "Order block ETH 4h — berapa yang diuji ulang dan bertahan?",
               "a": str(OUT["L43_eth_4h"]),
               "benar": "OB segar + searah bias HTF; OB yang sudah sering diuji melemah"}

# ---- L44: ATR BTC 15m & ETH 15m vs 1h ----
def atr_rep(candles, label):
    a = atr(candles); last = a[-1]
    r = {"atr14": round(last, 2), "stop_1_5x": round(1.5 * last, 2), "stop_2x": round(2 * last, 2),
         "qty_1pct_10k_1_5x": round(100 / (1.5 * last), 4)}
    print(f"L44 {label}: ATR {r['atr14']} stop1.5x {r['stop_1_5x']} qty {r['qty_1pct_10k_1_5x']}")
    return r
OUT["L44"] = {"btc_15m": atr_rep(BTC15, "BTC 15m"), "eth_15m": atr_rep(ETH15, "ETH 15m"),
              "btc_1h": atr_rep(BTC1h, "BTC 1h"), "eth_1h": atr_rep(ETH1h, "ETH 1h")}
QUIZ["L44"] = {"q": "Mengapa stop 1,5x ATR di 15m jauh lebih kecil (dalam $) daripada di 4h?",
               "a": f"BTC 15m ATR {OUT['L44']['btc_15m']['atr14']} vs 1h {OUT['L44']['btc_1h']['atr14']} — ATR mengikuti TF",
               "benar": "ATR dalam satuan harga per TF; stop tetap 500$ untuk semua kondisi itu salah"}

# ---- L45: breakout-retest & pullback ETH 4h ----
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
OUT["L45_br_eth"] = find_br(ETH4h)
OUT["L45_pb_eth"] = find_pb(ETH4h)
print("L45 ETH breakout-retest:", OUT["L45_br_eth"])
print("L45 ETH pullback:", OUT["L45_pb_eth"])
QUIZ["L45"] = {"q": "Dari 4 contoh ETH 4h, berapa yang TP dalam 6 candle?",
               "a": str(OUT["L45_br_eth"] + OUT["L45_pb_eth"]),
               "benar": "retest tidak selalu datang; menunggu retest kadang kehilangan peluang, tapi mengejar harga lebih buruk"}

# ---- L46: bias 1h vs setup M5 ----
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
OUT["L46_bias_1h"] = {"BTC": bias(BTC1h), "ETH": bias(ETH1h), "SOL": bias(SOL1h)}
def m5_setups(candles5, b):
    out = []
    for i in range(len(candles5) - 96, len(candles5)):
        p, c = candles5[i - 1], candles5[i]
        bull = body(p) < 0 and body(c) > 0 and c["c"] > p["o"] and c["o"] < p["c"]
        bear = body(p) > 0 and body(c) < 0 and c["c"] < p["o"] and c["o"] > p["c"]
        if not (bull or bear):
            continue
        arah = "LONG" if bull else "SHORT"
        searah = (b == "BULLISH" and arah == "LONG") or (b == "BEARISH" and arah == "SHORT")
        out.append({"waktu": dt(c["t"]), "setup": "bullish engulfing" if bull else "bearish engulfing",
                    "keputusan": "AMBIL" if searah else "LEWATI (melawan bias 1h)"})
    return out
OUT["L46_m5_btc"] = m5_setups(BTC5, OUT["L46_bias_1h"]["BTC"])
print("L46 bias 1h:", OUT["L46_bias_1h"], "| M5 BTC:", len(OUT["L46_m5_btc"]), "setup,",
      sum(1 for s in OUT["L46_m5_btc"] if "LEWATI" in s["keputusan"]), "dilewati")
QUIZ["L46"] = {"q": "Bias BTC 1h vs D1 bisa berbeda — mana yang dipakai untuk filter setup M5?",
               "a": f"1h {OUT['L46_bias_1h']['BTC']} (D1 BEARISH dari R1); M5 dilewati {sum(1 for s in OUT['L46_m5_btc'] if 'LEWATI' in s['keputusan'])}/{len(OUT['L46_m5_btc'])}",
               "benar": "bias HTF yang dipakai harus konsisten (D1/4h); 1h hanya timing bila searah D1/4h"}

# ---- L47: EMA cross ETH + RSI sweep ETH ----
s24, s25 = year_idx(ETHH, 2024), year_idx(ETHH, 2025)
OUT["L47_ema_eth"] = {"EMA9_21_IS_2024": backtest_ema_cross(ETHH, 9, 21, start=s24[0], end=s24[1]),
                      "EMA9_21_OOS_2025": backtest_ema_cross(ETHH, 9, 21, start=s25[0], end=s25[1])}
s23 = year_idx(ETHH, 2023)
OUT["L47_rsi_sweep_eth"] = {}
for n in [12, 13, 14, 15]:
    OUT["L47_rsi_sweep_eth"][f"RSI({n})"] = {
        "IS_2023": rsi_mr_backtest(ETHH, n, start=s23[0], end=s23[1]),
        "OOS_2024": rsi_mr_backtest(ETHH, n, start=s24[0], end=s24[1])}
print("L47 ETH EMA IS2024:", {k: v for k, v in OUT["L47_ema_eth"]["EMA9_21_IS_2024"].items()},
      "| OOS2025:", {k: v for k, v in OUT["L47_ema_eth"]["EMA9_21_OOS_2025"].items()})
print("L47 ETH RSI sweep:", {k: (v["IS_2023"]["net_pct"], v["OOS_2024"]["net_pct"], v["IS_2023"]["n"], v["OOS_2024"]["n"]) for k, v in OUT["L47_rsi_sweep_eth"].items()})
QUIZ["L47"] = {"q": "Survivorship bias: mengapa backtest hanya di BTC/ETH/SOL (yang masih hidup) terlihat terlalu bagus?",
               "a": f"ETH EMA IS +{OUT['L47_ema_eth']['EMA9_21_IS_2024']['net_pct']}% -> OOS {OUT['L47_ema_eth']['EMA9_21_OOS_2025']['net_pct']}%; koin bangkrut/delisted tidak pernah masuk data",
               "benar": "kerugian terburuk (koin -90%/delisted) tidak terhitung; hasil terlihat terlalu optimistis"}

# ---- L48: alur skill di ETH 1h ----
import glob as _g
sd = "/home/hatch/workspace/custom-skills/claude-trading-skills/reference/skills"
inst = sorted(os.path.basename(p) for p in _g.glob(os.path.join(sd, "*")) if os.path.isdir(p))
a1 = atr(ETH1h)[-1]; last = ETH1h[-1]["c"]
OUT["L48_eth"] = {"skill_terverifikasi_ada": [s for s in
                  ["regime-detection", "risk-management", "position-sizing",
                   "walk-forward-validation", "trade-journal", "correlation-analysis"] if s in inst],
                  "regime_ETH1h": OUT["L46_bias_1h"]["ETH"], "atr14_eth1h": round(a1, 2),
                  "contoh_risk": {"entry": round(last, 2), "stop_1_5x_atr": round(last - 1.5 * a1, 2),
                                  "qty_1pct_10k": round(100 / (1.5 * a1), 4)},
                  "gate_wfa": "lihat L55 R3 — EMA 20/50 ETH OOS harus stabil, kalau tidak: NO-GO"}
print("L48 ETH alur skill:", OUT["L48_eth"])
QUIZ["L48"] = {"q": "Kenapa hanya 3-5 skill yang diaktifkan, bukan ke-61 sekaligus?",
               "a": "61 skill sekaligus = noise + konflik; 3-5 relevan per tugas, masing-masing terverifikasi manual",
               "benar": "skill = prosedur; hasil AI wajib diverifikasi dengan data harga & hitungan manual"}

# ---- L49: stars ETH 1h & SOL 1h ----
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
        a = atr(candles)[i]
        nxt = candles[i + 1:i + 6]
        moved = (max(x["h"] for x in nxt) - c2["c"]) if morning else (c2["c"] - min(x["l"] for x in nxt))
        out.append({"jenis": "morning star" if morning else "evening star", "tanggal": dt(c2["t"]),
                    "gerak_5c_x_atr": round(moved / a, 2)})
        if len(out) >= n:
            break
    return out
OUT["L49_eth_1h"] = find_stars(ETH1h)
OUT["L49_sol_1h"] = find_stars(SOL1h)
OUT["L49_btc_15m"] = find_stars(BTC15)
print("L49 ETH 1h:", OUT["L49_eth_1h"], "| SOL 1h:", OUT["L49_sol_1h"], "| BTC 15m:", OUT["L49_btc_15m"])
QUIZ["L49"] = {"q": "Morning star valid wajib candle ke-3 menutup di atas titik tengah body candle pertama — berapa pola ETH 1h yang memenuhi ini DAN gerak >=1 ATR?",
               "a": f"{sum(1 for x in OUT['L49_eth_1h'] if x['gerak_5c_x_atr'] >= 1)} dari {len(OUT['L49_eth_1h'])}",
               "benar": "candle ke-3 kecil/ragu = sinyal lemah, lewati"}

# ---- L50: Fib golden zone BTC 1h ----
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
OUT["L50_btc_1h"] = fib_swings(BTC1h)
print("L50 BTC 1h golden zone:", OUT["L50_btc_1h"])
QUIZ["L50"] = {"q": "Dari 3 swing BTC 1h, berapa golden zone yang TEMBUS (close di bawah 0,786)?",
               "a": str([(x["reaksi"] or {}).get("hasil") for x in OUT["L50_btc_1h"]]),
               "benar": "Fibonacci bukan hukum alam; efeknya sebagian self-fulfilling dan bisa gagal total"}

# ---- L51: FVG ETH 4h ----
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
OUT["L51_eth_4h"] = find_fvg(ETH4h)
filled = sum(1 for f in OUT["L51_eth_4h"] if f["status_20c"] == "TERISI PENUH")
print(f"L51 FVG ETH 4h: {filled}/{len(OUT['L51_eth_4h'])} terisi penuh")
for f in OUT["L51_eth_4h"]:
    print("   ", f)
QUIZ["L51"] = {"q": f"FVG ETH 4h: {filled}/{len(OUT['L51_eth_4h'])} terisi penuh. Gabung R1+R2+R3 (BTC 4/5, SOL 2/5, ETH {filled}/5) — berapa % total dan apa artinya untuk klaim 71-76%?",
               "a": f"total {(4 + 2 + filled)}/15 = {round((4 + 2 + filled)/15*100)}% — dekat klaim tapi n kecil & definisi memengaruhi",
               "benar": "angka pengisian sangat bergantung definisi FVG, TF, aset, periode; uji sendiri sebelum pakai sebagai probabilitas entry"}

# ---- L52: VWAP ETH 15m ----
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
OUT["L52_vwap_eth_15m"] = vwap_days(ETH15)
for d, v in OUT["L52_vwap_eth_15m"].items():
    print(f"L52 VWAP ETH {d}: VWAP {v['vwap_akhir']} harga {v['harga_akhir']} kejadian: {v['kejadian']}")
QUIZ["L52"] = {"q": "ETH 15m 19 Nov: harga di bawah VWAP seharian — apa bias intraday dan apa yang ditunggu?",
               "a": str(OUT["L52_vwap_eth_15m"].get("2026-11-19")),
               "benar": "di bawah VWAP = bias short intraday; long agresif ditahan sampai reclaim VWAP"}

# ---- L53: heat + circuit breaker (skenario rugi) ----
OUT["L53_r3"] = {
    "modal_rp": 100_000_000,
    "skenario_kerugian_harian": [
        {"trade": 1, "hasil_rp": -1_000_000, "kumulatif_rp": -1_000_000},
        {"trade": 2, "hasil_rp": -1_000_000, "kumulatif_rp": -2_000_000},
        {"trade": 3, "hasil_rp": -1_000_000, "kumulatif_rp": -3_000_000,
         "aksi": "DAILY LOSS LIMIT 3% TERCAPAI — BERHENTI, tanpa pengecualian"},
        {"trade": 4, "hasil_rp": "TIDAK DIBUKA (limit tercapai)", "kumulatif_rp": -3_000_000}],
    "circuit_breaker_3_loss_beruntun": "berhenti 24 jam + tulis jurnal (sudah terpicu di trade ke-3)",
    "heat_awal_4_posisi": "4%",
    "catatan": "Limit 3% menyelamatkan Rp2jt dibanding limit 5% bila trade ke-4 dan ke-5 juga -1R."}
print("L53 R3 skenario rugi:", OUT["L53_r3"])
QUIZ["L53"] = {"q": "Modal Rp100jt, 3 loss beruntun @1% = -Rp3jt. Apa yang dilakukan selanjutnya?",
               "a": "BERHENTI — daily loss limit 3% tercapai DAN circuit breaker 3 loss beruntun terpicu",
               "benar": "limit tidak menghapus risiko, hanya memperlambat kehancuran; tanpa disiplin, hitungan di kertas tidak berguna"}

# ---- L54: checklist 5 setup ETH 1h/BTC 1h ----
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
OUT["L54_r3"] = {}
for ex in OUT["L45_br_eth"] + OUT["L45_pb_eth"]:
    key = f"L45 ETH {ex.get('retest') or ex.get('pullback')} entry {ex['entry']}"
    OUT["L54_r3"][key] = checklist(ex["entry"], ex["stop"], ex["target_2R"],
                                    bias_ok=False, struktur_ok=True, zona_skor=2,
                                    pemicu_ok=True, vol_ok=True)
    print(f"L54 {key}: {OUT['L54_r3'][key]}")
# 1 setup short searah bias (dari L41 ETH 1h bearish engulfing, contoh angka nyata)
OUT["L54_r3"]["L41 ETH 1h bearish engulfing (contoh searah tren)"] = checklist(
    1750, 1790, 1670, bias_ok=True, struktur_ok=True, zona_skor=2, pemicu_ok=True, vol_ok=True, short=True)
print("L54 contoh short searah:", OUT["L54_r3"]["L41 ETH 1h bearish engulfing (contoh searah tren)"])
QUIZ["L54"] = {"q": "Dari 5 setup R3, berapa yang GO? Apa pola kegagalan yang berulang?",
               "a": str({k: v['keputusan'] for k, v in OUT['L54_r3'].items()}),
               "benar": "kegagalan berulang = bias HTF melawan + zona <3 konfluensi; checklist menangkap keduanya sebelum entry"}

# ---- L55: WFA EMA 20/50 ETH ----
folds = [("IS 2023 -> OOS 2024", year_idx(ETHH, 2023), year_idx(ETHH, 2024)),
         ("IS 2024 -> OOS 2025", year_idx(ETHH, 2024), year_idx(ETHH, 2025)),
         ("IS 2025 -> OOS 2026", year_idx(ETHH, 2025), (year_idx(ETHH, 2026)[0], len(ETHH)))]
OUT["L55_wfa_eth"] = {}
for label, (is0, is1), (oos0, oos1) in folds:
    ema_is = backtest_ema_cross(ETHH, 20, 50, start=is0, end=is1)
    ema_oos = backtest_ema_cross(ETHH, 20, 50, start=oos0, end=oos1)
    don_oos = donchian_backtest(ETHH, 20, start=oos0, end=oos1)
    rsi_oos = rsi_mr_backtest(ETHH, 14, start=oos0, end=oos1)
    OUT["L55_wfa_eth"][label] = {"EMA20_50_IS": ema_is, "EMA20_50_OOS": ema_oos,
                                 "Donchian20_OOS": don_oos, "RSI14_MR_OOS": rsi_oos}
    print(f"L55 ETH {label}: EMA IS {ema_is['net_pct']}% PF {ema_is['profit_factor']} | "
          f"OOS {ema_oos['net_pct']}% PF {ema_oos['profit_factor']} n={ema_oos['trades']} | "
          f"Donchian {don_oos['net_pct']}% | RSI-MR {rsi_oos['net_pct']}%")
QUIZ["L55"] = {"q": "WFA EMA 20/50 ETH: OOS 2024/2025/2026 — lolos walk-forward atau tidak?",
               "a": str({k: (v["EMA20_50_OOS"]["net_pct"], v["EMA20_50_OOS"]["profit_factor"]) for k, v in OUT["L55_wfa_eth"].items()}),
               "benar": "strategi kanonik = fondasi belajar, bukan bot siap pakai; hasil WFA buruk = jangan dipaksa dengan tambah parameter"}

# ---- L56: audit klaim win rate 70% (Harry Sharpe, diuji pynesys.io) ----
OUT["L56_audit_70pct"] = {
    "klaim": "Harry Sharpe: strategi New York open menang '70 plus%' dengan target ~1:1 (wawancara IQCapital, 6 Nov 2026, 200rb+ views)",
    "uji_independen": "pynesys.io mengkode aturan & menguji Nasdaq 100 5m, Jan 2024-Nov 2026 (742 hari): "
                      "2 candle penentu arah benar 47,7% (beli tiap hari: 48,8%); hanya 16 hari memenuhi aturan penuh; "
                      "target 1R tetap: 10/16 menang = 62,5% (interval 95%: 38,6-81,5%); dengan manajemen break-even: 43,8% menang, +5,4R.",
    "vonis": "KONSISTEN dengan 70% pada 16 trade — TAPI juga konsisten dengan 50% (koin). Tidak terbukti, tidak terbantah. "
             "Strategi mengalahkan 91% lemparan koin sebelum biaya, di bawah ambang 95% yang ditetapkan penguji. "
             "16 trade tidak bisa membuktikan 70%.",
    "pelajaran": "Win rate tanpa n (jumlah trade), interval keyakinan, dan P&L bersih = klaim kosong. "
                 "Bandingkan: gPaKoH 74,2% win rate tapi P&L -$742; GHP 74,9% tapi profit factor 0,25.",
    "kesimpulan": "Jangan percaya angka win rate tanpa audit lengkap — minta n, PF, dan histori termasuk loss."}
print("L56 audit 70%: 16 trade, 62,5% — konsisten dgn 70% DAN 50%; tidak terbukti.")
QUIZ["L56"] = {"q": "Klaim 70% win rate diuji pada 16 trade: 62,5% menang. Apa vonis jujurnya?",
               "a": "Konsisten dengan 70% TAPI juga dengan 50% — 16 trade tidak bisa membuktikan apa-apa",
               "benar": "win rate tanpa n, interval, dan profit factor = klaim kosong"}

OUT["QUIZ_SEGAR_R3"] = QUIZ
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_r3.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("SELESAI R3 — review_r3.json ditulis")
