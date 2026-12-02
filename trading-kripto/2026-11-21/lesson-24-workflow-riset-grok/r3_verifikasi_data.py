#!/usr/bin/env python3
"""
L24 Ronde 3 — Verifikasi klaim BTC dari klines publik Binance (data lokal).
Sumber: data/btcusdt_1d.json (120 candle D1, 25 Jul-21 Nov 2026).
Klaim berasal dari pemindaian berita web publik 21 Nov 2026 (bukan X/Grok).
"""
import json, datetime, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, 'data', 'btcusdt_1d.json')))

def row(date_str):
    for c in d:
        t = datetime.datetime.fromtimestamp(c[0] / 1000, datetime.timezone.utc).date()
        if str(t) == date_str:
            return {'date': str(t), 'open': float(c[1]), 'high': float(c[2]),
                    'low': float(c[3]), 'close': float(c[4])}
    return None

# Klaim B1: BTC turun >20% di November
r_nov1 = row('2026-11-01')
r_nov21 = row('2026-11-21')
print(f"Close 1 Nov: ${r_nov1['close']:,.2f} | Close 21 Nov: ${r_nov21['close']:,.2f} | "
      f"perubahan Nov MTD: {(r_nov21['close']/r_nov1['close']-1)*100:+.2f}%")

# Klaim B2: 16 hari berturut-turut tanpa higher high (per 20 Nov)
# Hitung dari high harian: hari ke-i "tanpa higher high" jika high[i] <= max(high sebelumnya
# dalam jendela). Sederhananya: hitung rangkaian hari di mana high tidak melampaui high
# hari sebelumnya, berakhir 20 Nov.
highs = [(datetime.datetime.fromtimestamp(c[0]/1000, datetime.timezone.utc).date(), float(c[2]))
         for c in d]
streak = 0
for i in range(len(highs)-1, 0, -1):
    if highs[i][1] <= highs[i-1][1]:
        streak += 1
    else:
        break
print(f"Hari berturut-turut tanpa higher high (berakhir 21 Nov): {streak} hari")
print(f"High 5 Nov: ${row('2026-11-05')['high']:,.2f} -> high 20 Nov: ${row('2026-11-20')['high']:,.2f}")

# Klaim B3: penurunan mingguan ke-7 berturut-turut — cek close tiap Jumat (D1 Jumat)
print("Close Jumat (UTC) berurutan:")
for c in d:
    t = datetime.datetime.fromtimestamp(c[0]/1000, datetime.timezone.utc)
    if t.weekday() == 4 and t.date() >= datetime.date(2026, 10, 9):
        print(f"  {t.date()}: ${float(c[4]):,.2f}")

# Klaim C: low 20 Nov $61.225 (media) vs data Binance penuh
r20 = row('2026-11-20')
print(f"Candle 20 Nov (Binance, hari penuh): O ${r20['open']:,.2f} H ${r20['high']:,.2f} "
      f"L ${r20['low']:,.2f} C ${r20['close']:,.2f}")
print("-> Media ($61.225) ditulis saat harga masih di ~$61.500; low hari penuh sebenarnya "
      "$57.778,35 — klaim media sudah BASI saat artikel terbit penuh.")
print(f"Low 120 hari: ${min(float(c[3]) for c in d):,.2f} (20 Nov) | "
      f"Close 21 Nov ${r_nov21['close']:,.2f} hanya "
      f"${r_nov21['close']-min(float(c[3]) for c in d):,.2f} di atasnya.")
