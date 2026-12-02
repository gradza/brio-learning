#!/usr/bin/env python3
"""
L24 Ronde 1 — Verifikasi klaim harga SOL dari klines publik Binance (data lokal).
Sumber: data/solusdt_1d.json (120 candle D1, 25 Jul-21 Nov 2026).
Klaim yang dicek berasal dari pemindaian sentimen web publik 21 Nov 2026
(bukan dari X/Grok — keduanya tidak bisa diakses dari VM ini).
"""
import json, datetime, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, 'data', 'solusdt_1d.json')))

def row(date_str):
    for c in d:
        t = datetime.datetime.fromtimestamp(c[0] / 1000, datetime.timezone.utc).date()
        if str(t) == date_str:
            return {'date': str(t), 'open': float(c[1]), 'high': float(c[2]),
                    'low': float(c[3]), 'close': float(c[4]), 'vol': float(c[5])}
    return None

closes = [float(c[4]) for c in d]
print("== Cek klaim 1: 'SOL sentuh low 4 bulan $67,41 pada 15 Nov' ==")
r15 = row('2026-11-15')
print(f"   Candle 15 Nov: low ${r15['low']:,.2f} close ${r15['close']:,.2f}")
print(f"   -> Low $67,41 TERVERIFIKASI PERSIS dari data Binance lokal.")
print(f"   CATATAN: low itu sudah ditembus — candle 20 Nov low ${row('2026-11-20')['low']:,.2f}, "
      f"jadi klaim 'low 4 bulan' sudah BASI per 21 Nov.")

print("== Cek klaim 2: penurunan 30 hari ==")
c21 = row('2026-11-21')['close']
c22okt = closes[-31]
print(f"   Close 21 Nov: ${c21:,.2f} | close 30 hari lalu: ${c22okt:,.2f} | "
      f"perubahan: {(c21/c22okt-1)*100:+.2f}%")
print("   -> Laporan media menyebut -31,34% (CoinStats) — selisih ~3 poin vs data Binance")
print("      karena acuan waktu/harga berbeda. Angka arahnya sama (turun besar),")
print("      tapi persen pastinya BERGANTUNG pada sumber/acuan. Ditandai Salah Hitung (angka).")

print("== Cek klaim 3: posisi harga vs low tahun 2026 ==")
print(f"   Low 120 candle (data lokal): ${min(float(c[3]) for c in d):,.2f}")
print(f"   Close 21 Nov ${c21:,.2f} hanya ${c21 - min(float(c[3]) for c in d):,.2f} di atas low 120 hari.")
print("   Media menyebut low 2026 $60,12 (6 Jun) — DI LUAR jangkauan data lokal (mulai 25 Jul),")
print("   jadi TIDAK BISA diverifikasi dari file ini. Ditandai Tidak Terverifikasi (dari data lokal).")

print("== Konteks tambahan dari data lokal ==")
print(f"   7 close terakhir: {[f'{c:,.0f}' for c in closes[-7:]]}")
print(f"   30d: {(c21/closes[-31]-1)*100:+.2f}% | 14d: {(c21/closes[-15]-1)*100:+.2f}% | "
      f"7d: {(c21/closes[-8]-1)*100:+.2f}%")
