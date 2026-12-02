"""L24 Putaran 3 RESMI (reviewId 40) — verifikasi data chart BNB 4H.
Sumber: klines publik Binance, file lokal data/bnbusdt_4h.json (200 candle,
18 Okt-21 Nov 2026) dan data/bnbusdt_1d.json (120 candle). Paper trading saja.
Jalankan: python3 review3_space_verifikasi_bnb.py
"""
import json, datetime

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/"

def load(name):
    with open(BASE + name) as f:
        return json.load(f)

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

h4 = load("data/bnbusdt_4h.json")
d1 = load("data/bnbusdt_1d.json")
c4 = [float(c[4]) for c in h4]
c1 = [float(c[4]) for c in d1]

print(f"4H: {len(h4)} candle {ts(h4[0][0])} -> {ts(h4[-1][0])}")
print(f"Close 4H terakhir: ${c4[-1]:,.2f} (candle {ts(h4[-1][0])})")
print("6 candle 4H terakhir:")
for c in h4[-6:]:
    print(f"  {ts(c[0])}  O {c[1]} H {c[2]} L {c[3]} C {c[4]} Vol {c[5]}")
for label, back in [("7 hari", 42), ("14 hari", 84), ("30 hari", 180)]:
    print(f"4H {label}: {((c4[-1] / c4[-back]) - 1) * 100:+.2f}%  (dari ${c4[-back]:,.2f})")
print(f"Low 4H 200 candle: ${min(float(c[3]) for c in h4):,.2f} | High: ${max(float(c[2]) for c in h4):,.2f}")
print(f"Low D1 120 hari: ${min(float(c[3]) for c in d1):,.2f} pada {ts(min(d1, key=lambda c: float(c[3]))[0])}")
print(f"D1 close 19 Nov: ${c1[-3]:,.2f} -> 21 Nov (parsial): ${c1[-1]:,.2f} = {((c1[-1] / c1[-3]) - 1) * 100:+.2f}% sejak klaim viral 19 Nov")
print(f"D1 30 hari: {((c1[-1] / c1[-31]) - 1) * 100:+.2f}%")
vols = [float(c[5]) for c in h4]
print(f"Vol 4H rata-rata 200 candle: {sum(vols) / len(vols):,.0f} | candle 20 Nov 16:00 UTC: {vols[-3]:,.0f} (lonjakan jual)")

def ema(vals, p):
    k = 2 / (p + 1)
    e = vals[0]
    for v in vals[1:]:
        e = v * k + e * (1 - k)
    return e

print(f"EMA50 4H (aproksimasi): ${ema(c4, 50):,.2f} | harga {((c4[-1] / ema(c4, 50)) - 1) * 100:+.2f}% di bawahnya")
print(f"EMA200 4H (aproksimasi, hanya 200 candle): ${ema(c4, 200):,.2f}")
# Aturan entry: risiko 0,5% dari Rp10.000.000 = Rp50.000. Ilustrasi SATUAN SAJA (tidak ada entry):
# Jika entry hipotetis $521,19 dan stop $516,25 (low terakhir), risiko per BNB = $4,94.
print("Risiko 0,5% modal paper Rp10.000.000 = Rp50.000 (ilustrasi, TIDAK ADA entry).")
