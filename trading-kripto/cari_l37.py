import json, os, datetime
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
def load(sym, tf):
    with open(os.path.join(D, f"{sym.lower()}_{tf}.json")) as f:
        raw = json.load(f)
    return [{"t": int(c[0]), "o": float(c[1]), "h": float(c[2]), "l": float(c[3]),
             "c": float(c[4]), "v": float(c[5])} for c in raw]
def dt(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
def sma(vals, n):
    return [sum(vals[max(0, i - n + 1):i + 1]) / len(vals[max(0, i - n + 1):i + 1]) for i in range(len(vals))]
def atr(candles, n=14):
    trs = []
    for i, c in enumerate(candles):
        if i == 0:
            trs.append(c["h"] - c["l"])
        else:
            p = candles[i - 1]["c"]
            trs.append(max(c["h"] - c["l"], abs(c["h"] - p), abs(c["l"] - p)))
    return sma(trs, n)
def swing_highs(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["h"] == max(c["h"] for c in candles[i - w:i + w + 1])]
SOL4h = load("SOLUSDT", "4h")
a = atr(SOL4h)
sh = swing_highs(SOL4h)
found = []
for s in sh:
    lvl = SOL4h[s]["h"]
    for k in range(s + 1, min(s + 30, len(SOL4h))):
        if SOL4h[k]["c"] > lvl:
            entry = SOL4h[k]["c"]; stop = entry - 1.5 * a[k]; risk = entry - stop
            tp1, tp2 = entry + risk, entry + 2 * risk
            hit1 = hit2 = None; peak = None
            for j in range(k + 1, min(k + 30, len(SOL4h))):
                if hit1 is None and SOL4h[j]["h"] >= tp1:
                    hit1 = j
                if hit1 is not None and hit2 is None and SOL4h[j]["h"] >= tp2:
                    hit2 = j
                    peak = max(x["h"] for x in SOL4h[j:min(j + 10, len(SOL4h))])
                if hit1 is not None and hit2 is not None:
                    break
            if hit2 is not None:
                cont = (peak - tp2) / risk
                found.append({"date": dt(SOL4h[k]["t"]), "entry": round(entry, 2),
                              "tp1": round(tp1, 2), "tp2": round(tp2, 2),
                              "lanjut_di_atas_tp2_R": round(cont, 2),
                              "ladder_R": round(0.5 * 1 + 0.3 * 2 + 0.2 * min(cont, 2.0), 2),
                              "all_out_tp2_R": 2.0})
            break
    if len(found) >= 2:
        break
print(json.dumps(found, indent=1))

# MFE dari swing low (satuan 1.5x ATR) — cari contoh tren yang lanjut jauh
def swing_lows(candles, w=2):
    return [i for i in range(w, len(candles) - w)
            if candles[i]["l"] == min(c["l"] for c in candles[i - w:i + w + 1])]
best = []
for s in swing_lows(SOL4h):
    lo = SOL4h[s]["l"]; risk = 1.5 * a[s]
    peak = max(x["h"] for x in SOL4h[s + 1:min(s + 30, len(SOL4h))])
    best.append((round((peak - lo) / risk, 2), dt(SOL4h[s]["t"]), round(lo, 2), round(peak, 2)))
best.sort(reverse=True)
print("MFE terbesar dari swing low (satuan 1.5xATR):", best[:5])
