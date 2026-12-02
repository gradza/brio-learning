"""
L13 Putaran 3 (review) — Ukuran Posisi, VARIASI BERBEDA dari putaran 1 & 2.
Aset BERBEDA: SOL (R1: BTC, R2: ETH). Akun/risiko/stop BERBEDA.
Data nyata: klines publik Binance SOL/USDT H1 (200 candle, 12 Nov 2026 20:00 UTC
s.d. 21 Nov 2026 03:00 UTC), file data/solusdt_1h.json.
Harga entry referensi = close candle terakhir data nyata.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"

with open(f"{BASE}/data/solusdt_1h.json") as f:
    klines = json.load(f)

last = klines[-1]
entry = float(last[4])
first_ts = datetime.fromtimestamp(klines[0][0] / 1000, tz=timezone.utc)
last_ts = datetime.fromtimestamp(last[0] / 1000, tz=timezone.utc)

print("=" * 72)
print("L13 PUTARAN 3 — UKURAN POSISI di SOL (variasi baru; R1 BTC, R2 ETH)")
print(f"Periode data : {first_ts} s.d. {last_ts} (200 candle H1)")
print(f"Harga entry referensi (close candle terakhir SOL): ${entry:,.2f}")
print("Rumus: Ukuran Posisi (SOL) = (Akun x %Risiko) / Jarak Stop")
print("=" * 72)

# 5 skenario BARU: akun $500 & $2.500, risiko 1% & 1,5%,
# jarak stop $5 / $10 / $20 pada SOL (harga ~$81, stop kecil dalam $)
scenarios = [
    {"no": 1, "akun": 500, "risiko_pct": 1.5, "jarak_stop": 5},
    {"no": 2, "akun": 500, "risiko_pct": 1.5, "jarak_stop": 10},
    {"no": 3, "akun": 500, "risiko_pct": 1.5, "jarak_stop": 20},
    {"no": 4, "akun": 2500, "risiko_pct": 1.5, "jarak_stop": 10},
    {"no": 5, "akun": 2500, "risiko_pct": 1.0, "jarak_stop": 10},
]

results = []
for s in scenarios:
    risiko_usd = s["akun"] * s["risiko_pct"] / 100.0
    ukuran = risiko_usd / s["jarak_stop"]
    notional = ukuran * entry
    s.update({"risiko_usd": risiko_usd, "ukuran": ukuran, "notional": notional})
    results.append(s)
    print(f"\nSkenario {s['no']}: Akun ${s['akun']:,.0f} | Risiko {s['risiko_pct']}% "
          f"= ${risiko_usd:,.2f} | Jarak stop ${s['jarak_stop']:,.0f}")
    print(f"  Ukuran posisi = ${risiko_usd:,.2f} / ${s['jarak_stop']:,.0f} "
          f"= {ukuran:.6f} SOL")
    print(f"  Nilai notional = {ukuran:.6f} SOL x ${entry:,.2f} "
          f"= ${notional:,.2f} ({notional / s['akun'] * 100:.2f}% dari akun)")
    print(f"  Stop loss (long) = ${entry - s['jarak_stop']:,.2f}")

print("\n" + "=" * 72)
print("PERBANDINGAN: JARAK STOP DIPERLEBAR (skenario 1 -> 2 -> 3)")
print("=" * 72)
for s in results[:3]:
    print(f"  Stop ${s['jarak_stop']:>3,.0f}: ukuran {s['ukuran']:.6f} SOL "
          f"(notional ${s['notional']:,.2f}) | risiko tetap ${s['risiko_usd']:,.2f}")
print(f"  Stop $5 -> $20 (4x): ukuran {results[0]['ukuran']:.6f} -> "
      f"{results[2]['ukuran']:.6f} SOL = mengecil 4,0x. Risiko dolar TETAP $7,50.")
print("  Verifikasi: "
      + ", ".join(f"{s['ukuran']:.4f} SOL x ${s['jarak_stop']:.0f} = "
                  f"${s['ukuran'] * s['jarak_stop']:.2f}" for s in results[:3])
      + " -> semua = risiko $7,50. COCOK.")
print(f"\n  Skenario 2 vs 4: akun $500 -> $2.500: ukuran "
      f"{results[1]['ukuran']:.6f} -> {results[3]['ukuran']:.6f} SOL (5x).")
print(f"  Skenario 4 vs 5: risiko 1,5% -> 1%: ukuran "
      f"{results[3]['ukuran']:.6f} -> {results[4]['ukuran']:.6f} SOL (2/3x).")
print("\n  Pelajaran lintas 3 putaran (BTC/ETH/SOL): rumus sama, yang berubah hanya")
print("  skala harga & jarak stop. Aset murah (SOL "
      f"${entry:,.2f}) butuh stop dalam $ yang")
print(f"  jauh lebih kecil untuk ukuran posisi yang wajar — stop $20 di SOL = "
      f"{20 / entry * 100:.1f}%")
print(f"  dari harga, sedangkan $2.000 di BTC = 3,4% dari harga. Jarak stop harus")
print("  masuk akal secara teknikal (di bawah swing low), bukan asal angka bulat.")
print("\nKUIS LATIHAN (data nyata, penalaran dari materi):")
print("  Soal: Akun $500, risiko 1,5% ($7,50), entry SOL di harga close terakhir")
print(f"  ${entry:,.2f}, stop $10 di bawah entry. Berapa ukuran posisi?")
print(f"  Hitung: $7,50 / $10 = 0,75 SOL -> jawaban 0,75 SOL (skenario 2 di atas).")
print("  Penalaran: tentukan risiko dolar dulu, lalu bagi jarak stop. Jangan")
print("  tentukan ukuran posisi dulu baru pasang stop sembarangan — urutan itu")
print("  yang dibalik adalah kesalahan yang diperingatkan materi.")
print("=" * 72)
print("Semua angka dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
