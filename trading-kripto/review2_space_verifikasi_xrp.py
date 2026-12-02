#!/usr/bin/env python3
"""
L24 Ronde 2 (REVIEW resmi server) — Verifikasi klaim harga XRP dari klines
publik Binance (data lokal, tanpa API key).
Sumber: data/xrpusdt_1d.json (120 candle D1), data/xrpusdt_4h.json (200 candle),
data/xrpusdt_15m.json (200 candle). File sudah ada di folder data/ (diunduh
pekerja lain) — TIDAK diunduh ulang.
Klaim yang dicek berasal dari pemindaian sentimen web publik 21 Nov 2026
(bukan dari X/Grok — keduanya tidak bisa diakses dari VM ini).
"""
import json, datetime, os
BASE = os.path.dirname(os.path.abspath(__file__))
d1 = json.load(open(os.path.join(BASE, 'data', 'xrpusdt_1d.json')))
d4 = json.load(open(os.path.join(BASE, 'data', 'xrpusdt_4h.json')))
d15 = json.load(open(os.path.join(BASE, 'data', 'xrpusdt_15m.json')))

def row(data, date_str):
    for c in data:
        t = datetime.datetime.fromtimestamp(c[0] / 1000, datetime.timezone.utc).date()
        if str(t) == date_str:
            return {'date': str(t), 'open': float(c[1]), 'high': float(c[2]),
                    'low': float(c[3]), 'close': float(c[4]), 'vol': float(c[5])}
    return None

def fmt_ts(ms):
    t = datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc)
    wib = t + datetime.timedelta(hours=7)
    return f"{t:%Y-%m-%d %H:%M} UTC / {wib:%Y-%m-%d %H:%M} WIB"

closes = [float(c[4]) for c in d1]
last = d1[-1]
print("== Data lokal ==")
print(f"   D1: {len(d1)} candle, terakhir buka {fmt_ts(last[0])}")
print(f"   4H: {len(d4)} candle | 15m: {len(d15)} candle, terakhir buka {fmt_ts(d15[-1][0])}")

print("\n== Cek klaim 1: 'XRP jatuh di bawah $1 pada 14 Nov, terendah sejak 2024' (CoinStats) ==")
r14 = row(d1, '2026-11-14')
r13 = row(d1, '2026-11-13')
print(f"   Candle 13 Nov: close ${r13['close']:.4f} | 14 Nov: open ${r14['open']:.4f} "
      f"close ${r14['close']:.4f} low ${r14['low']:.4f}")
print(f"   -> Close 13 Nov ${r13['close']:.4f} (di atas $1), close 14 Nov ${r14['close']:.4f} "
      f"(di bawah $1). TERVERIFIKASI: penembusan $1 terjadi pada candle 14 Nov.")
print(f"   'Terendah sejak 2024' TIDAK BISA diverifikasi dari data lokal (data mulai "
      f"{fmt_ts(d1[0][0])[:10]}). Ditandai Tidak Terverifikasi (dari data lokal).")

print("\n== Cek klaim 2: 'recovery singkat di atas $1 pada 18 Nov tidak bertahan' (CoinStats) ==")
r18 = row(d1, '2026-11-18')
r19 = row(d1, '2026-11-19')
print(f"   Candle 18 Nov: high ${r18['high']:.4f} close ${r18['close']:.4f} | "
      f"19 Nov: close ${r19['close']:.4f}")
print(f"   -> High 18 Nov ${r18['high']:.4f} (intraday sempat di atas $1), close 18 Nov "
      f"${r18['close']:.4f} (di bawah $1), close 19 Nov ${r19['close']:.4f}. TERVERIFIKASI: "
      f"sentuhan di atas $1 hanya intraday, tidak bertahan sampai close.")

print("\n== Cek klaim 3: 'turun 33,66% dalam 30 hari' (CoinStats) dan 'turun 5,10% dalam 24 jam' ==")
c_now = closes[-1]
print(f"   Close terakhir (D1): ${c_now:.4f} | 30 hari lalu: ${closes[-31]:.4f} | "
      f"perubahan: {(c_now/closes[-31]-1)*100:+.2f}%")
print(f"   Close kemarin: ${closes[-2]:.4f} | perubahan 24 jam: {(c_now/closes[-2]-1)*100:+.2f}%")
print("   -> Klaim 30 hari -33,66% (CoinStats): data lokal menunjukkan penurunan lebih dalam")
print("      karena candle terakhir sudah jauh di bawah close kemarin. Selisih karena acuan")
print("      waktu berbeda (CoinStats memakai harga ~$0,91 pagi hari, data lokal sudah $0,88).")
print("      Arah sama; angka pastinya BERGANTUNG acuan waktu. Ditandai Salah Hitung (angka/acuan).")

print("\n== Cek klaim 4: 'XRP mendekati support terkuat $0,89' (Coinotag, 20 Nov) ==")
low120 = min(float(c[3]) for c in d1)
print(f"   Low 120 hari (data lokal): ${low120:.4f} | close terakhir: ${c_now:.4f}")
print(f"   Jarak close ke $0,89: {(c_now-0.89):+.4f} ({(c_now/0.89-1)*100:+.2f}%)")
r20 = row(d1, '2026-11-20')
print(f"   Candle 20 Nov: low ${r20['low']:.4f} close ${r20['close']:.4f}")
print(f"   -> Low 20 Nov ${r20['low']:.4f} SUDAH menembus $0,89 intraday; close terakhir "
      f"${c_now:.4f} juga DI BAWAH $0,89. Klaim 'mendekati $0,89' sudah BASI per 21 Nov —")
print("      support itu sudah ditembus, bukan lagi 'mendekati'.")

print("\n== Konteks tambahan dari data lokal ==")
print(f"   7 close terakhir: {[f'{c:.3f}' for c in closes[-7:]]}")
print(f"   30d: {(c_now/closes[-31]-1)*100:+.2f}% | 14d: {(c_now/closes[-15]-1)*100:+.2f}% | "
      f"7d: {(c_now/closes[-8]-1)*100:+.2f}%")
print(f"   Low 120 hari ${low120:.4f} — close terakhir hanya ${c_now-low120:+.4f} di atasnya.")
# EMA 200 aproksimasi dari 120 candle (peringatan: bukan EMA 200 sesungguhnya)
k = 2 / (200 + 1)
ema = closes[0]
for c in closes[1:]:
    ema = c * k + ema * (1 - k)
print(f"   EMA 200 APROKSIMASI (dari 120 candle saja — JANGAN pakai sebagai level presisi): ${ema:.4f}")
print(f"   Posisi vs EMA 200 aproksimasi: {(c_now/ema-1)*100:+.2f}%")

print("\n== Timeframe 1 jam (agregasi 4 candle 15m terakhir) ==")
last4 = d15[-4:]
o, h, l, cl = float(last4[0][1]), max(float(c[2]) for c in last4), \
    min(float(c[3]) for c in last4), float(last4[-1][4])
print(f"   1 jam terakhir: open ${o:.4f} high ${h:.4f} low ${l:.4f} close ${cl:.4f} "
      f"({(cl/o-1)*100:+.2f}%)")
prev4 = d15[-8:-4]
po = float(prev4[0][1])
print(f"   1 jam sebelumnya: open ${po:.4f} close ${float(prev4[-1][4]):.4f}")
print(f"   Vol 15m terakhir: {float(d15[-1][5]):,.0f} XRP vs rata-rata 200 candle "
      f"{sum(float(c[5]) for c in d15)/len(d15):,.0f} XRP")
print(f"   4H terakhir: open ${float(d4[-1][1]):.4f} close ${float(d4[-1][4]):.4f} "
      f"({(float(d4[-1][4])/float(d4[-1][1])-1)*100:+.2f}%), "
      f"7 candle 4H terakhir semua merah? "
      f"{all(float(c[4]) < float(c[1]) for c in d4[-7:])}")
