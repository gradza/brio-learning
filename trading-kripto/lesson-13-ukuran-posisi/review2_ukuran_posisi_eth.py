"""
L13 Putaran 2 (review) — Ukuran Posisi, VARIASI BERBEDA dari putaran 1.
Aset BERBEDA: ETH (putaran 1: BTC). Akun/risiko/stop BERBEDA.
Data nyata: klines publik Binance ETH/USDT H1 (200 candle, 12 Nov 2026 20:00 UTC
s.d. 21 Nov 2026 03:00 UTC), file data/ethusdt_1h.json.
Harga entry referensi = close candle terakhir data nyata.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"

with open(f"{BASE}/data/ethusdt_1h.json") as f:
    klines = json.load(f)

last = klines[-1]
entry = float(last[4])
first_ts = datetime.fromtimestamp(klines[0][0] / 1000, tz=timezone.utc)
last_ts = datetime.fromtimestamp(last[0] / 1000, tz=timezone.utc)

print("=" * 72)
print("L13 PUTARAN 2 — UKURAN POSISI di ETH (variasi baru; R1 memakai BTC)")
print(f"Periode data : {first_ts} s.d. {last_ts} (200 candle H1)")
print(f"Harga entry referensi (close candle terakhir ETH): ${entry:,.2f}")
print("Rumus: Ukuran Posisi (ETH) = (Akun x %Risiko) / Jarak Stop")
print("=" * 72)

# 5 skenario BARU: akun $2.000 & $10.000, risiko 0,5% & 2%,
# jarak stop $100 / $200 / $400 pada ETH (harga ~$2.000, stop lebih rapat)
scenarios = [
    {"no": 1, "akun": 2000, "risiko_pct": 2.0, "jarak_stop": 100},
    {"no": 2, "akun": 2000, "risiko_pct": 2.0, "jarak_stop": 200},
    {"no": 3, "akun": 2000, "risiko_pct": 2.0, "jarak_stop": 400},
    {"no": 4, "akun": 10000, "risiko_pct": 2.0, "jarak_stop": 200},
    {"no": 5, "akun": 10000, "risiko_pct": 0.5, "jarak_stop": 200},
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
          f"= {ukuran:.6f} ETH")
    print(f"  Nilai notional = {ukuran:.6f} ETH x ${entry:,.2f} "
          f"= ${notional:,.2f} ({notional / s['akun'] * 100:.2f}% dari akun)")
    print(f"  Stop loss (long) = ${entry - s['jarak_stop']:,.2f}")

print("\n" + "=" * 72)
print("PERBANDINGAN: JARAK STOP DIPERLEBAR (skenario 1 -> 2 -> 3)")
print("=" * 72)
for s in results[:3]:
    print(f"  Stop ${s['jarak_stop']:>4,.0f}: ukuran {s['ukuran']:.6f} ETH "
          f"(notional ${s['notional']:,.2f}) | risiko tetap ${s['risiko_usd']:,.2f}")
print(f"  Stop $100 -> $400 (4x): ukuran {results[0]['ukuran']:.6f} -> "
      f"{results[2]['ukuran']:.6f} ETH = mengecil 4,0x. Risiko dolar TETAP $40.")
print("  Verifikasi: "
      + ", ".join(f"{s['ukuran']:.4f} ETH x ${s['jarak_stop']:.0f} = "
                  f"${s['ukuran'] * s['jarak_stop']:.2f}" for s in results[:3])
      + " -> semua = risiko $40,00. COCOK.")
print(f"\n  Skenario 2 vs 4: akun $2.000 -> $10.000: ukuran "
      f"{results[1]['ukuran']:.6f} -> {results[3]['ukuran']:.6f} ETH (5x).")
print(f"  Skenario 4 vs 5: risiko 2% -> 0,5%: ukuran "
      f"{results[3]['ukuran']:.6f} -> {results[4]['ukuran']:.6f} ETH (seperempat).")
print("\n  Catatan jujur: risiko 2% per trade menggandakan kecepatan drawdown vs 1%.")
print("  5x loss beruntun di 2% = -10% akun; di 1% = -5%. Materi: 1% titik awal.")
print("\nKUIS LATIHAN (data nyata, penalaran dari materi):")
print("  Soal: Akun $2.000, risiko 2% ($40), entry ETH di harga close terakhir")
print(f"  ${entry:,.2f}, stop $200 di bawah entry. Berapa ukuran posisi?")
print(f"  Hitung: $40 / $200 = 0,20 ETH -> jawaban 0,20 ETH (skenario 2 di atas).")
print("  Penalaran: risiko dolar dulu ($40), baru dibagi jarak stop; stop lebih")
print("  lebar tidak menambah risiko dolar, ia memperkecil ukuran posisi.")
print("=" * 72)
print("Semua angka dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
