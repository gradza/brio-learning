"""
L13 Putaran 1 — Rumus Ukuran Posisi = (Akun x %Risiko) / Jarak Stop
Data nyata: klines publik Binance BTC/USDT H1 (200 candle, 12 Nov 2026 20:00 UTC
s.d. 21 Nov 2026 03:00 UTC), file data/btcusdt_1h.json.
Harga entry referensi = close candle terakhir data nyata ($58.309,26).
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"

with open(f"{BASE}/data/btcusdt_1h.json") as f:
    klines = json.load(f)

last = klines[-1]
entry = float(last[4])
first_ts = datetime.fromtimestamp(klines[0][0] / 1000, tz=timezone.utc)
last_ts = datetime.fromtimestamp(last[0] / 1000, tz=timezone.utc)

print("=" * 72)
print("L13 PUTARAN 1 — UKURAN POSISI  (data nyata Binance BTC/USDT H1)")
print(f"Periode data : {first_ts} s.d. {last_ts} (200 candle H1)")
print(f"Harga entry referensi (close candle terakhir): ${entry:,.2f}")
print("Rumus: Ukuran Posisi (BTC) = (Akun x %Risiko) / Jarak Stop")
print("       Nilai Notional = Ukuran Posisi x Harga Entry")
print("=" * 72)

# 5 skenario: akun $1.000 & $5.000, risiko 0,5% & 1%,
# jarak stop $500 / $1.000 / $2.000
scenarios = [
    {"no": 1, "akun": 1000, "risiko_pct": 1.0, "jarak_stop": 500},
    {"no": 2, "akun": 1000, "risiko_pct": 1.0, "jarak_stop": 1000},
    {"no": 3, "akun": 1000, "risiko_pct": 1.0, "jarak_stop": 2000},
    {"no": 4, "akun": 5000, "risiko_pct": 1.0, "jarak_stop": 1000},
    {"no": 5, "akun": 5000, "risiko_pct": 0.5, "jarak_stop": 1000},
]

results = []
for s in scenarios:
    risiko_usd = s["akun"] * s["risiko_pct"] / 100.0
    ukuran_btc = risiko_usd / s["jarak_stop"]
    notional = ukuran_btc * entry
    s.update({"risiko_usd": risiko_usd, "ukuran_btc": ukuran_btc, "notional": notional})
    results.append(s)
    print(f"\nSkenario {s['no']}: Akun ${s['akun']:,.0f} | Risiko {s['risiko_pct']}% "
          f"= ${risiko_usd:,.2f} | Jarak stop ${s['jarak_stop']:,.0f}")
    print(f"  Ukuran posisi = ${risiko_usd:,.2f} / ${s['jarak_stop']:,.0f} "
          f"= {ukuran_btc:.6f} BTC")
    print(f"  Nilai notional = {ukuran_btc:.6f} BTC x ${entry:,.2f} "
          f"= ${notional:,.2f}")
    print(f"  Stop loss (long) = ${entry - s['jarak_stop']:,.2f} | "
          f"Notional = {notional / s['akun'] * 100:.2f}% dari akun")

print("\n" + "=" * 72)
print("PERBANDINGAN: APA YANG TERJADI BILA JARAK STOP DIPERLEBAR?")
print("=" * 72)
print("Skenario 1 -> 2 -> 3: akun & risiko SAMA ($1.000, 1% = $10),")
print("jarak stop $500 -> $1.000 -> $2.000")
for s in results[:3]:
    print(f"  Stop ${s['jarak_stop']:>6,.0f}: ukuran {s['ukuran_btc']:.6f} BTC "
          f"(notional ${s['notional']:,.2f}) | risiko tetap ${s['risiko_usd']:,.2f}")
print(f"\n  Stop $500  -> $2.000 (4x lebih lebar): ukuran posisi "
      f"{results[0]['ukuran_btc']:.6f} -> {results[2]['ukuran_btc']:.6f} BTC "
      f"= mengecil {results[0]['ukuran_btc'] / results[2]['ukuran_btc']:.1f}x")
print("  Kesimpulan: stop lebih lebar => posisi LEBIH KECIL, risiko dolar TETAP "
      "$10. Stop lebar bukan berarti risiko lebih besar — asal ukuran posisi")
print("  dihitung ulang. Yang berubah: notional turun 4x, jadi pergerakan harga")
print("  yang sama (dalam $) berdampak lebih kecil pada akun.")

print("\n" + "=" * 72)
print("VERIFIKASI: RISIKO DOLAR TETAP SAMA MESKI JARAK STOP BERUBAH?")
print("=" * 72)
for s in results[:3]:
    kerugian_jika_stop_kena = s["ukuran_btc"] * s["jarak_stop"]
    print(f"  Skenario {s['no']}: {s['ukuran_btc']:.6f} BTC x stop "
          f"${s['jarak_stop']:,.0f} = ${kerugian_jika_stop_kena:,.2f} "
          f"(= risiko ${s['risiko_usd']:,.2f}) -> {'COCOK' if abs(kerugian_jika_stop_kena - s['risiko_usd']) < 1e-9 else 'TIDAK COCOK'}")
print("  TERBUKTI: risiko dolar tetap $10 pada ketiga jarak stop.")

print("\n" + "=" * 72)
print("PERBANDINGAN LAIN (akun & % risiko):")
print("=" * 72)
print(f"  Skenario 2 vs 4: akun $1.000 -> $5.000 (risiko 1%, stop sama): "
      f"ukuran {results[1]['ukuran_btc']:.6f} -> {results[3]['ukuran_btc']:.6f} BTC "
      f"(5x, sebanding dengan akun).")
print(f"  Skenario 4 vs 5: risiko 1% -> 0,5% (akun $5.000, stop sama): "
      f"ukuran {results[3]['ukuran_btc']:.6f} -> {results[4]['ukuran_btc']:.6f} BTC "
      f"(setengahnya).")
print("\nKUIS PUTARAN 1 — verifikasi jawaban indeks 0:")
print("  Soal: Akun $1.000, risiko 1% ($10), entry $60.000, stop $59.000 (jarak $1.000).")
print("  Hitung: $10 / $1.000 = 0,01 BTC -> opsi indeks 0 '0,01 BTC' BENAR.")
print("  (Opsi lain: 0,1 / 1 / 10 BTC — semuanya 10x-1000x terlalu besar.)")
print("=" * 72)
print("Semua angka di atas dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
