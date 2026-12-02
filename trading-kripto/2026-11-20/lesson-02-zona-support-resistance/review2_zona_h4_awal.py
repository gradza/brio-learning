#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 2 (Zona S/R), PUTARAN 2 (review2).
Variasi BARU vs putaran 1: jendela waktu BERBEDA — hanya 60 candle H4
PERTAMA (2026-11-04 s.d. ~2026-11-14), saat BTC masih $73.000–$82.000,
dengan harga acuan = close H4 terakhir irisan itu. Zona dihitung dari
ayunan H4 irisan tersebut saja (metode sama: swing 1-candle, klaster
anchor 1,5%, zona dilebarkan +-0,75% bila satu swing).
"""
import json
from datetime import datetime, timezone

def load(path):
    with open(path) as f:
        return json.load(f)

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")

def swings(rows, idx, is_low):
    out = []
    for i in range(1, len(rows) - 1):
        v = float(rows[i][idx])
        neigh = [float(rows[j][idx]) for j in (i - 1, i + 1)]
        if (is_low and v <= min(neigh)) or ((not is_low) and v >= max(neigh)):
            out.append((v, dt(rows[i][0])))
    return out

def cluster(levels, tol=0.015):
    groups = []
    for v, d in sorted(levels):
        if groups and v <= groups[-1][0][0] * (1 + tol):
            groups[-1].append((v, d))
        else:
            groups.append([(v, d)])
    return groups

def touches(rows, lo, hi, idx):
    return sum(1 for r in rows if lo <= float(r[idx]) <= hi)

def main():
    h4 = load("../data_h4_100.json")[:60]
    price = float(h4[-1][4])
    print(f"Harga acuan: ${price:,.2f} (close H4 {dt(h4[-1][0])} UTC)")
    print(f"Data: H4 {len(h4)} candle ({dt(h4[0][0])} s.d. {dt(h4[-1][0])})")
    print()
    semua = []
    for kind, label in (("S", "SUPPORT"), ("R", "RESISTANCE")):
        idx = 3 if kind == "S" else 2
        groups = cluster(swings(h4, idx, kind == "S"))
        out = []
        for g in groups:
            lo, hi = g[0][0], g[-1][0]
            if lo == hi:
                lo, hi = lo * 0.9925, hi * 1.0075
            out.append({"lo": lo, "hi": hi, "n": len(g),
                        "t": touches(h4, lo, hi, idx), "src": "H4 irisan",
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
        # Support: irisan H4 sedang di titik terendahnya, jadi bila kurang
        # dari 3 zona, lengkapi dari swing D1 200 candle (di bawah harga).
        if kind == "S" and len(picked) < 3:
            d200 = load("../data_d1_200.json")
            # Hanya swing s.d. akhir irisan (13 Nov 20:00 UTC) — tidak boleh
            # memakai data "masa depan" dari sudut pandang irisan ini.
            cutoff = h4[-1][0]
            d200 = [r for r in d200 if r[0] <= cutoff]
            extra = []
            for g in cluster(swings(d200, 3, True)):
                lo, hi = g[0][0], g[-1][0]
                if lo == hi:
                    lo, hi = lo * 0.9925, hi * 1.0075
                if (lo + hi) / 2 > price * 1.01:
                    continue
                extra.append({"lo": lo, "hi": hi, "n": len(g),
                              "t": touches(d200, lo, hi, 3),
                              "src": "D1-200 (s.d. 13 Nov)",
                              "dates": [d for _, d in g]})
            extra.sort(key=lambda z: abs((z["lo"] + z["hi"]) / 2 - price))
            for z in extra:
                if any(not (z["hi"] < p["lo"] or z["lo"] > p["hi"]) for p in picked):
                    continue
                picked.append(z)
                if len(picked) == 3:
                    break
        print(f"=== 3 ZONA {label} TERDEKAT HARGA (irisan H4 awal) ===")
        for i, z in enumerate(picked, 1):
            print(f"{i}. ${z['lo']:,.2f} – ${z['hi']:,.2f} (lebar ${z['hi']-z['lo']:,.2f})")
            print(f"   Swing pembentuk: {z['n']} ({', '.join(z['dates'])})")
            print(f"   Sentuhan {z['src']}: {z['t']}x")
            semua.append((label, z))
        print()
    penting = max(semua, key=lambda t: (t[1]["t"],
                                        -abs((t[1]["lo"] + t[1]["hi"]) / 2 - price)))
    z = penting[1]
    print(f"ZONA TERPENTING PADA IRISAN INI: {penting[0]} "
          f"${z['lo']:,.2f} – ${z['hi']:,.2f} ({z['t']}x sentuhan).")
    print("Bandingkan dengan putaran 1: zona-zona ini sudah jauh ditinggalkan "
          "harga (BTC kini ~$61.600) — bukti zona S/R bersifat sementara dan "
          "harus digambar ulang tiap periode; zona lama yang jebol berubah "
          "menjadi resistance di atas harga.")

if __name__ == "__main__":
    main()
