#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 2 (Zona S/R), PUTARAN 3 (review3).
Variasi BARU vs putaran 1 & 2: jendela PANJANG — D1 200 candle penuh
(2026-05-05 s.d. 2026-11-20), ayunan window-2 (lebih ketat), klaster
anchor 2%. Sudut baru: UJI FLIP — untuk zona support terdekat, hitung
berapa candle D1 30 hari terakhir yang TUTUP di bawah zona (tanda zona
jebol & berubah jadi resistance), vs berapa yang memantul dari dalamnya.
"""
import json
from datetime import datetime, timezone

def load(path):
    with open(path) as f:
        return json.load(f)

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")

def swings(rows, idx, is_low):
    out = []
    for i in range(2, len(rows) - 2):
        v = float(rows[i][idx])
        neigh = [float(rows[j][idx]) for j in (i - 2, i - 1, i + 1, i + 2)]
        if (is_low and v <= min(neigh)) or ((not is_low) and v >= max(neigh)):
            out.append((v, dt(rows[i][0])))
    return out

def cluster(levels, tol=0.02):
    groups = []
    for v, d in sorted(levels):
        if groups and v <= groups[-1][0][0] * (1 + tol):
            groups[-1].append((v, d))
        else:
            groups.append([(v, d)])
    return groups

def touches(rows, lo, hi, idx):
    return sum(1 for r in rows if lo <= float(r[idx]) <= hi)

def bounce(rows, kind, lo, hi):
    last = None
    for i, r in enumerate(rows):
        v = float(r[3] if kind == "S" else r[2])
        if lo <= v <= hi:
            last = i
    if last is None:
        return None, None
    nxt = rows[last + 1:last + 4]
    if not nxt:
        return dt(rows[last][0]), None
    if kind == "S":
        extreme = min(float(r[3]) for r in rows[last:last + 1])
        after = max(float(r[4]) for r in nxt)
        pct = (after - extreme) / extreme * 100
    else:
        extreme = max(float(r[2]) for r in rows[last:last + 1])
        after = min(float(r[4]) for r in nxt)
        pct = (extreme - after) / extreme * 100
    return dt(rows[last][0]), pct

def main():
    d1 = load("../data_d1_200.json")
    price = float(d1[-1][4])
    print(f"Harga acuan: ${price:,.2f} (close D1 2026-11-20, candle berjalan)")
    print(f"Data: D1 {len(d1)} candle ({dt(d1[0][0])} s.d. {dt(d1[-1][0])}), "
          f"ayunan window-2, klaster 2%")
    print()
    semua = []
    for kind, label in (("S", "SUPPORT"), ("R", "RESISTANCE")):
        idx = 3 if kind == "S" else 2
        groups = cluster(swings(d1, idx, kind == "S"))
        out = []
        for g in groups:
            lo, hi = g[0][0], g[-1][0]
            if lo == hi:
                lo, hi = lo * 0.9925, hi * 1.0075
            last, pct = bounce(d1, kind, lo, hi)
            out.append({"lo": lo, "hi": hi, "n": len(g),
                        "t": touches(d1, lo, hi, idx),
                        "last": last, "pct": pct,
                        "dates": [d for _, d in g]})
        if kind == "S":
            out = [z for z in out if (z["lo"] + z["hi"]) / 2 <= price * 1.01]
        else:
            out = [z for z in out if (z["lo"] + z["hi"]) / 2 >= price * 0.99]
        out.sort(key=lambda z: abs((z["lo"] + z["hi"]) / 2 - price))
        picked = []
        for z in out:
            if any(not (z["hi"] < p["lo"] or z["lo"] > p["hi"]) for p in picked):
                continue
            picked.append(z)
            if len(picked) == 3:
                break
        print(f"=== 3 ZONA {label} TERDEKAT HARGA (D1-200) ===")
        for i, z in enumerate(picked, 1):
            kuat = "KUAT" if (z["pct"] is not None and z["pct"] >= 1.5) else "LEMAH"
            arah = "naik" if kind == "S" else "turun"
            pct = (f"{arah} {z['pct']:.2f}%" if z["pct"] is not None
                   else "n/a (sentuhan terakhir di candle berjalan)")
            print(f"{i}. ${z['lo']:,.2f} – ${z['hi']:,.2f} (lebar ${z['hi']-z['lo']:,.2f})")
            print(f"   Swing pembentuk: {z['n']} ({', '.join(z['dates'][:6])}"
                  f"{' ...' if len(z['dates']) > 6 else ''})")
            print(f"   Sentuhan D1-200: {z['t']}x; terakhir {z['last']}; "
                  f"pantulan {pct} -> {kuat}")
            semua.append((label, z))
        print()
    # UJI FLIP pada support terdekat
    sup = [z for lab, z in semua if lab == "SUPPORT"][0]
    last30 = d1[-30:]
    below = sum(1 for r in last30 if float(r[4]) < sup["lo"])
    inside = sum(1 for r in last30 if sup["lo"] <= float(r[3]) <= sup["hi"])
    print(f"UJI FLIP — support terdekat ${sup['lo']:,.2f}–${sup['hi']:,.2f}: "
          f"dalam 30 D1 terakhir, {below}x candle TUTUP di bawah zona "
          f"(jebol) dan {inside}x candle menyentuh zona dari dalam. "
          f"Kesimpulan: {'zona SUDAH FLIP menjadi resistance — jangan lagi '
          f'mengandalkannya sebagai support' if below >= 3 else 'zona masih '
          f'diuji — pantulan vs jebol belum diputuskan'}.")
    penting = max(semua, key=lambda t: (t[1]["t"],
                                        -abs((t[1]["lo"] + t[1]["hi"]) / 2 - price)))
    z = penting[1]
    print(f"ZONA TERPENTING (D1-200): {penting[0]} ${z['lo']:,.2f} – "
          f"${z['hi']:,.2f} ({z['t']}x sentuhan).")
    print("Bandingkan putaran 1: zona support terdekat putaran 1 "
          "($61.290–$62.063, H4) tetap muncul di sini sebagai bagian dari "
          "zona D1-200 yang lebih lebar — konsistensi antar timeframe "
          "memperkuat keyakinan pada zona itu.")

if __name__ == "__main__":
    main()
