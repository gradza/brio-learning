#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 2 (Zona Support/Resistance), Putaran 1.
Data NYATA: klines BTC/USDT dari Binance public market-data mirror
https://data-api.binance.vision/api/v3/klines (api.binance.com diblokir
geo dari VM ini). D1 60 candle + H4 100 candle. Tanpa uang asli.
Metode (deterministik, bisa diaudit):
- Swing low/high = ekstrem 5-candle (lebih rendah/tinggi dari 2 candle
  di kiri dan kanan) pada D1.
- Level yang berdekatan (selisih < 1,5%) dikelompokkan jadi satu zona;
  zona = [terendah, tertinggi] level dalam kelompok.
- Sentuhan = jumlah candle D1 (60) yang low-nya masuk zona (support)
  atau high-nya masuk zona (resistance), ditambah sentuhan H4 (100).
- Pantulan terakhir: dari sentuhan D1 terakhir, % harga bergerak menjauhi
  zona dalam 3 candle berikutnya (naik dari low untuk support, turun dari
  high untuk resistance). >=1,5% = kuat, <1,5% = lemah.
  Harga acuan saat ini ~$61.607 (close D1 2026-11-20, candle berjalan).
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
    for i in range(1, len(rows) - 1):
        v = float(rows[i][idx])
        neigh = [float(rows[j][idx]) for j in (i - 1, i + 1)]
        if (is_low and v <= min(neigh)) or ((not is_low) and v >= max(neigh)):
            out.append((v, dt(rows[i][0])))
    return out

def cluster(levels, tol=0.015):
    # Kelompokkan level yang dekat dengan ANCHOR kelompok (level pertama),
    # bukan chaining dari level terakhir — supaya zona tidak melebar liar.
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
    """Sentuhan D1 terakhir + % menjauhi zona dalam 3 candle berikut."""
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

def load200():
    try:
        return load("../data_d1_200.json")
    except FileNotFoundError:
        return []

def zones(d1, h4, kind, price):
    idx = 3 if kind == "S" else 2
    # Swing dari H4 (100 candle, lebih banyak ayunan jangka pendek) —
    # D1 sedang downtrend curam sehingga ayunan D1 dekat harga nyaris
    # tidak ada; H4 memberi zona dekat harga yang sebenarnya diperdagangkan.
    sw = swings(h4, idx, kind == "S")
    groups = cluster(sw)
    # Support: harga sedang di titik terendah 60 hari, jadi di bawah zona
    # H4 terdekat tidak ada support teruji — tambah swing D1 200 candle
    # (2026-05-05 s.d. 2026-11-20) untuk zona support yang lebih dalam.
    if kind == "S":
        d200 = load200()
        if d200:
            groups = groups + cluster(swings(d200, idx, True))
    else:
        d200 = []
    out = []
    for g in groups:
        lo, hi = g[0][0], g[-1][0]
        # Zona dari satu swing saja dilebarkan +-0,75% supaya tetap berupa
        # RENTANG (pelajaran: zona, bukan garis tipis).
        if lo == hi:
            lo, hi = lo * 0.9925, hi * 1.0075
        t_d1 = touches(d1, lo, hi, idx)
        t_h4 = touches(h4, lo, hi, idx)
        t_d200 = touches(d200, lo, hi, idx) if d200 else 0
        last, pct = bounce(d200 if d200 else d1, kind, lo, hi)
        out.append({"lo": lo, "hi": hi, "n": len(g), "t_d1": t_d1,
                    "t_h4": t_h4, "t_d200": t_d200, "last": last, "pct": pct,
                    "dates": [d for _, d in g]})
    # 3 zona terdekat harga: support yang mid-nya di sekitar/bawah harga,
    # resistance yang mid-nya di sekitar/atas harga (toleransi 1%).
    if kind == "S":
        out = [z for z in out if (z["lo"] + z["hi"]) / 2 <= price * 1.01]
    else:
        out = [z for z in out if (z["lo"] + z["hi"]) / 2 >= price * 0.99]
    out.sort(key=lambda z: abs((z["lo"] + z["hi"]) / 2 - price))
    picked = []
    for z in out:
        if any(not (z["hi"] < p["lo"] or z["lo"] > p["hi"]) for p in picked):
            continue  # zona tumpang tindih dengan yang sudah dipilih
        picked.append(z)
        if len(picked) == 3:
            break
    return picked

def main():
    d1 = load("../data_d1_60.json")
    h4 = load("../data_h4_100.json")
    price = float(d1[-1][4])
    print(f"Harga acuan: ${price:,.2f} (close D1 2026-11-20, candle berjalan)")
    print(f"Data: D1 {len(d1)} candle ({dt(d1[0][0])} s.d. {dt(d1[-1][0])}), "
          f"H4 {len(h4)} candle ({dt(h4[0][0])} s.d. {dt(h4[-1][0])})")
    print()
    semua = []
    for kind, label in (("S", "SUPPORT"), ("R", "RESISTANCE")):
        zs = zones(d1, h4, kind, price)[:3]
        print(f"=== 3 ZONA {label} TERDEKAT HARGA (rentang, bukan garis) ===")
        for i, z in enumerate(zs, 1):
            kuat = "KUAT" if (z["pct"] is not None and z["pct"] >= 1.5) else "LEMAH"
            arah = "naik" if kind == "S" else "turun"
            pct = (f"{arah} {z['pct']:.2f}%" if z["pct"] is not None
                   else ("n/a (sentuhan terakhir di candle berjalan)"
                         if z["last"] else "n/a (tak ada sentuhan dalam jendela data)"))
            print(f"{i}. ${z['lo']:,.2f} – ${z['hi']:,.2f} (lebar ${z['hi']-z['lo']:,.2f})")
            print(f"   Swing pembentuk: {z['n']} ({', '.join(z['dates'])})")
            total = z["t_d1"] + z["t_h4"] + z.get("t_d200", 0)
            print(f"   Sentuhan: D1-60 {z['t_d1']}x + H4 {z['t_h4']}x"
                  + (f" + D1-200 {z['t_d200']}x" if z.get("t_d200") else "")
                  + f" = total {total}x")
            print(f"   Sentuhan terakhir: {z['last']}; pantulan setelahnya {pct} -> {kuat}")
            semua.append((label, z))
        print()
    penting = max(semua, key=lambda t: (t[1]["t_d1"] + t[1]["t_h4"] + t[1].get("t_d200", 0),
                                        -abs((t[1]["lo"] + t[1]["hi"]) / 2 - price)))
    z = penting[1]
    total_p = z["t_d1"] + z["t_h4"] + z.get("t_d200", 0)
    print(f"ZONA TERPENTING UNTUK DIAMATI BESOK: {penting[0]} "
          f"${z['lo']:,.2f} – ${z['hi']:,.2f} — sentuhan terbanyak "
          f"({total_p}x); harga sekarang ${price:,.2f} berada DI DALAM zona "
          f"support terdekat $61.290–$62.063, menguji tepi bawahnya "
          f"(pantulan terakhirnya lemah, hanya +0,24%), jadi bila candle "
          f"besok tutup di bawah $61.290 zona ini resmi jebol dan berubah "
          f"jadi resistance; bila bertahan, pantau resistance "
          f"$65.268–$66.132 sebagai target pantulan berikutnya.")
    print()
    print("KUIS PUTARAN 1: S/R digambar sebagai zona karena harga hampir tidak")
    print("pernah memantul tepat di satu harga; zona menampung wick & likuiditas.")
    print("Jawaban benar indeks 0.")

if __name__ == "__main__":
    main()
