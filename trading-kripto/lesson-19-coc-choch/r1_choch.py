"""L19 R1 — CoC/CHoCH, BTC/USDT H4.
Data nyata: data/btcusdt_4h.json (klines publik Binance, 200 candle).
Metode: swing high/low = pivot 2 candle tiap sisi. Uptrend = HL lalu HH
(low lebih tinggi dari low sebelumnya, high lebih tinggi dari high sebelumnya).
CHoCH bearish = PENUTUPAN candle di bawah HL terakhir (bukan wick saja).
Setelah CHoCH: amati retest (apakah harga kembali ke level HL yang ditembus,
ditolak atau direbut kembali?) dan apakah terbentuk LH + LL atau harga kembali naik.
Paper only — tanpa order, tanpa API key.
"""
import json, os
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "btcusdt_4h.json")
WIB = timezone(timedelta(hours=7))

raw = json.load(open(DATA))
candles = [{
    "t": datetime.fromtimestamp(c[0]/1000, tz=WIB),
    "o": float(c[1]), "h": float(c[2]), "l": float(c[3]), "c": float(c[4]),
} for c in raw]
print(f"Total candle H4: {len(candles)}")
print(f"Rentang: {candles[0]['t']} s/d {candles[-1]['t']} (WIB)")
print(f"Harga terakhir: {candles[-1]['c']:.2f} USDT")

def ema(prices, n=20):
    k = 2/(n+1); out=[]; e=None
    for p in prices:
        e = p if e is None else p*k + e*(1-k)
        out.append(e)
    return out
ema20 = ema([c["c"] for c in candles])
print(f"EMA20 terakhir: {ema20[-1]:.2f} | harga {'DI ATAS' if candles[-1]['c']>ema20[-1] else 'DI BAWAH'} EMA20")

W = 2
swings = []
for i in range(W, len(candles)-W):
    h, l = candles[i]["h"], candles[i]["l"]
    if h == max(c["h"] for c in candles[i-W:i+W+1]) and h > candles[i-1]["h"] and h > candles[i+1]["h"]:
        swings.append((i, "HIGH", h))
    if l == min(c["l"] for c in candles[i-W:i+W+1]) and l < candles[i-1]["l"] and l < candles[i+1]["l"]:
        swings.append((i, "LOW", l))
swings.sort(key=lambda s: s[0])

last_high = last_low = None
labeled = []
for i, kind, price in swings:
    if kind == "HIGH":
        lab = "HH" if (last_high is None or price > last_high) else "LH"
        last_high = price
    else:
        lab = "HL" if (last_low is None or price > last_low) else "LL"
        last_low = price
    labeled.append((i, kind, lab, price))

print(f"\nJumlah swing terdeteksi: {len(labeled)}")
print("=== SWING 30 CANDLE TERAKHIR (konteks saat ini) ===")
for i, kind, lab, price in labeled:
    if i >= len(candles)-32:
        print(f"{candles[i]['t']:%d %b %H:%M}  {lab} ({kind})  {price:,.2f}")
print("CATATAN: 30 candle terakhir didominasi LH/LL (downtrend) — tidak ada uptrend")
print("HH/HL yang bersih di jendela ini. Contoh CHoCH dicari di seluruh data di bawah.")

print("\n=== CHoCH BEARISH: penutupan di bawah HL terakhir setelah HH ===")
# Untuk tiap HL yang diikuti HH (uptrend), cari candle pertama yang close < HL
# setelah HH terkonfirmasi (pivot selesai di i+W).
events = []
for s in range(len(labeled)-1):
    i1, k1, lab1, p1 = labeled[s]
    i2, k2, lab2, p2 = labeled[s+1]
    if k1 == "LOW" and lab1 == "HL" and k2 == "HIGH" and lab2 == "HH" and i2 > i1:
        start = i2 + W  # HH terkonfirmasi
        for idx in range(start, min(len(candles), i2+40)):
            if candles[idx]["c"] < p1 and candles[idx-1]["c"] >= p1:
                events.append((idx, p1, candles[i1]["t"], p2, candles[i2]["t"]))
                break
for idx, hl, t_hl, hh, t_hh in events:
    c = candles[idx]
    print(f"\nUptrend: HL {hl:,.2f} ({t_hl:%d %b %H:%M}) -> HH {hh:,.2f} ({t_hh:%d %b %H:%M})")
    print(f"CHoCH: {c['t']:%d %b %H:%M} close {c['c']:,.2f} MENEMBUS HL {hl:,.2f} "
          f"(wick low {c['l']:,.2f}) — penutupan, bukan wick saja")
    # Retest: 12 candle berikutnya — apakah harga kembali menyentuh/melewati HL?
    nxt = candles[idx+1:idx+13]
    retest = [n for n in nxt if n["h"] >= hl]
    if retest:
        r = retest[0]
        print(f"  Retest pertama: {r['t']:%d %b %H:%M} high {r['h']:,.2f} "
              f"(menyentuh HL {hl:,.2f}), close {r['c']:,.2f} -> "
              f"{'DITOLAK (close kembali di bawah HL)' if r['c'] < hl else 'DIREBUT KEMBALI (close di atas HL — CHoCH gagal)'}")
    else:
        print(f"  Retest: TIDAK ADA dalam 12 candle berikutnya — harga langsung menjauh ke bawah HL")
    # LH/LL sesudahnya?
    after = [(i, k, lab, p) for (i, k, lab, p) in labeled if i > idx]
    lh = [a for a in after if a[2] == "LH"][:1]
    ll = [a for a in after if a[2] == "LL"][:1]
    hh2 = [a for a in after if a[2] == "HH"][:1]
    print(f"  Setelah CHoCH: "
          f"{'LH ' + format(lh[0][3], ',.2f') + ' (' + lh[0][0].__str__() + ')' if lh else 'belum ada LH'}; "
          f"{'LL ' + format(ll[0][3], ',.2f') if ll else 'belum ada LL'}; "
          f"{'HH baru ' + format(hh2[0][3], ',.2f') + ' — harga kembali naik, CHoCH gagal' if hh2 and (not ll or hh2[0][0] < ll[0][0]) else ''}")
    for j, n in enumerate(nxt[:6], 1):
        print(f"    +{j} ({n['t']:%d %b %H:%M}): close {n['c']:,.2f}")
print(f"\nJumlah CHoCH bearish (uptrend HH/HL -> close di bawah HL): {len(events)}")

print("\n=== WICK-ONLY di bawah HL (bukan CHoCH) — contoh ===")
n = 0
for s in range(len(labeled)-1):
    i1, k1, lab1, p1 = labeled[s]
    i2, k2, lab2, p2 = labeled[s+1]
    if k1 == "LOW" and lab1 == "HL" and k2 == "HIGH" and lab2 == "HH":
        for idx in range(i2+W, min(len(candles), i2+40)):
            c = candles[idx]
            if c["l"] < p1 and c["c"] >= p1:
                print(f"{c['t']:%d %b %H:%M} wick low {c['l']:,.2f} menembus HL {p1:,.2f}, "
                      f"close kembali {c['c']:,.2f} — BUKAN CHoCH")
                n += 1
                break
        if n >= 3:
            break
print(f"Contoh wick-only ditampilkan: {n}")
