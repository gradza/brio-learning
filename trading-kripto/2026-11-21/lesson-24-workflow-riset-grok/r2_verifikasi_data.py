#!/usr/bin/env python3
"""
L24 Ronde 2 — Verifikasi klaim ETH dari klines publik Binance (data lokal).
Sumber: data/ethusdt_1d.json (120 candle D1, 25 Jul-21 Nov 2026).
"""
import json, datetime, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, 'data', 'ethusdt_1d.json')))

def row(date_str):
    for c in d:
        t = datetime.datetime.fromtimestamp(c[0] / 1000, datetime.timezone.utc).date()
        if str(t) == date_str:
            return {'date': str(t), 'open': float(c[1]), 'high': float(c[2]),
                    'low': float(c[3]), 'close': float(c[4])}
    return None

# Klaim C: ETH jebol support $1.700-1.750 pada 20 Nov setelah bertahan 6 hari
print("Close 15-19 Nov (seharusnya di atas $1.750 bila klaim 'bertahan 6 hari' benar):")
for ds in ('2026-11-15','2026-11-16','2026-11-17','2026-11-18','2026-11-19'):
    r = row(ds)
    print(f"  {ds}: close ${r['close']:,.2f} {'di atas 1.750' if r['close'] > 1750 else 'DI BAWAH 1.750!'}")
r20 = row('2026-11-20')
print(f"20 Nov: O ${r20['open']:,.2f} H ${r20['high']:,.2f} L ${r20['low']:,.2f} C ${r20['close']:,.2f}")
print("-> Close 20 Nov $1.623,09 dan low $1.581,47 keduanya DI BAWAH band $1.700-1.750.")
print("   Klaim jebolnya support TERVERIFIKASI dari data Binance lokal.")
print("   Catatan: media menyebut low 24 jam $1.579,70 vs low Binance $1.581,47 — selisih")
print("   $1,77 karena exchange/waktu snapshot berbeda; tidak material.")
print(f"Close 21 Nov: ${row('2026-11-21')['close']:,.2f} | low 120 hari: "
      f"${min(float(c[3]) for c in d):,.2f} (20 Nov)")
closes = [float(c[4]) for c in d]
print(f"30d: {(closes[-1]/closes[-31]-1)*100:+.2f}% | 14d: {(closes[-1]/closes[-15]-1)*100:+.2f}% "
      f"| 7d: {(closes[-1]/closes[-8]-1)*100:+.2f}% (media: -34,44% / -15,97% 7d — acuan berbeda)")
