"""
L13 PUTARAN 2 RESMI (server, reviewId 22) — Rumus Ukuran Posisi.
Latihan resmi: chart ETH/USDT H1, akun simulasi $2.500, risiko 1,5% per trade
($37,50). 3 setup long/short berbeda dari chart nyata, entry + stop-loss tiap
setup, ukuran posisi (ETH) = (Akun x %Risiko) / Jarak Stop + nilai notional.
Lalu 1 setup stop-nya diperlebar 2x: hitung ulang ukuran, buktikan risiko
dolar tetap $37,50, dan hitung kerugian dolar jika lupa mengecilkan posisi.
Data nyata: klines publik Binance ETH/USDT H1 (200 candle, 12 Nov 2026 20:00 UTC
s.d. 21 Nov 2026 03:00 UTC), file data/ethusdt_1h.json.
Aturan setup MEKANIS (tertulis eksplisit, bukan pilih-pilih manual):
  - Swing low  = low candle i adalah low terendah dari 5 candle sebelum & sesudah.
  - Swing high = high candle i adalah high tertinggi dari 5 candle sebelum & sesudah.
  - Setup LONG  di swing low : entry = close candle i+1 (konfirmasi 1 candle),
    stop = swing low - buffer 0,25% dari harga swing.
  - Setup SHORT di swing high: entry = close candle i+1,
    stop = swing high + buffer 0,25% dari harga swing.
  - 3 setup dipilih sebagai: swing low pertama yang valid, swing high pertama
    sesudahnya, dan swing low pertama sesudah swing high itu (berurutan waktu,
    berbeda arah/level — tidak ada cherry-picking harga).
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
AKUN = 2500.0
RISIKO_PCT = 1.5
RISIKO_USD = AKUN * RISIKO_PCT / 100.0  # $37,50
W = 5          # jendela swing
BUFFER_PCT = 0.25  # % dari harga swing

with open(f"{BASE}/data/ethusdt_1h.json") as f:
    klines = json.load(f)

closes = [float(k[4]) for k in klines]
highs = [float(k[2]) for k in klines]
lows = [float(k[3]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]

print("=" * 74)
print("L13 PUTARAN 2 RESMI — RUMUS UKURAN POSISI (ETH/USDT H1, akun $2.500)")
print(f"Periode data : {times[0]} s.d. {times[-1]} ({len(klines)} candle H1)")
print(f"Akun ${AKUN:,.0f} | Risiko {RISIKO_PCT}% = ${RISIKO_USD:,.2f} per trade")
print("Rumus: Ukuran Posisi (ETH) = (Akun x %Risiko) / Jarak Stop")
print("=" * 74)

# --- deteksi swing low / swing high (mekanis) ---
swing_lows, swing_highs = [], []
for i in range(W, len(klines) - W - 1):
    if lows[i] == min(lows[i - W:i + W + 1]):
        swing_lows.append(i)
    if highs[i] == max(highs[i - W:i + W + 1]):
        swing_highs.append(i)
print(f"\nSwing low terdeteksi : {len(swing_lows)} | Swing high terdeteksi: {len(swing_highs)}")

# --- pilih 3 setup berurutan waktu: low -> high -> low ---
i_low1 = swing_lows[0]
i_high = next(i for i in swing_highs if i > i_low1)
i_low2 = next(i for i in swing_lows if i > i_high)

setups = []
for arah, i in (("LONG", i_low1), ("SHORT", i_high), ("LONG", i_low2)):
    entry = closes[i + 1]
    if arah == "LONG":
        swing = lows[i]
        stop = swing * (1 - BUFFER_PCT / 100.0)
    else:
        swing = highs[i]
        stop = swing * (1 + BUFFER_PCT / 100.0)
    jarak = abs(entry - stop)
    ukuran = RISIKO_USD / jarak
    notional = ukuran * entry
    setups.append({"arah": arah, "i": i, "entry": entry, "stop": stop,
                   "jarak": jarak, "ukuran": ukuran, "notional": notional,
                   "swing": swing})
    print(f"\nSetup {len(setups)} — {arah} @ candle #{i} ({times[i]:%d %b %H:%M} UTC)")
    print(f"  Swing {'low' if arah == 'LONG' else 'high'}: ${swing:,.2f} | "
          f"buffer 0,25% = ${swing * BUFFER_PCT / 100:,.2f}")
    print(f"  Entry (close candle #{i + 1}): ${entry:,.2f}")
    print(f"  Stop-loss: ${stop:,.2f} | Jarak stop: ${jarak:,.2f}")
    print(f"  Ukuran posisi = ${RISIKO_USD:,.2f} / ${jarak:,.2f} = {ukuran:.6f} ETH")
    print(f"  Nilai notional = {ukuran:.6f} ETH x ${entry:,.2f} = ${notional:,.2f} "
          f"({notional / AKUN * 100:.2f}% dari akun)")
    print(f"  Verifikasi risiko: {ukuran:.6f} ETH x ${jarak:,.2f} = "
          f"${ukuran * jarak:,.2f} (harus ${RISIKO_USD:,.2f})")

# --- stop diperlebar 2x pada Setup 1 ---
s = setups[0]
jarak_baru = 2 * s["jarak"]
ukuran_baru = RISIKO_USD / jarak_baru
stop_baru = s["entry"] - jarak_baru if s["arah"] == "LONG" else s["entry"] + jarak_baru
rugi_lupa = s["ukuran"] * jarak_baru  # posisi lama x jarak stop baru
print("\n" + "=" * 74)
print("STOP DIPERLEBAR 2x (Setup 1 — pembuktian risiko dolar tetap)")
print("=" * 74)
print(f"  Jarak stop lama ${s['jarak']:,.2f} -> baru ${jarak_baru:,.2f}")
print(f"  Stop baru: ${stop_baru:,.2f}")
print(f"  Ukuran baru = ${RISIKO_USD:,.2f} / ${jarak_baru:,.2f} = {ukuran_baru:.6f} ETH "
      f"(separuh dari {s['ukuran']:.6f} ETH)")
print(f"  Bukti risiko tetap: {ukuran_baru:.6f} ETH x ${jarak_baru:,.2f} = "
      f"${ukuran_baru * jarak_baru:,.2f} = ${RISIKO_USD:,.2f}. COCOK.")
print(f"  Notional baru = {ukuran_baru:.6f} ETH x ${s['entry']:,.2f} = "
      f"${ukuran_baru * s['entry']:,.2f}")
print("\n  JIKA LUPA MENGECILKAN POSISI (tetap pakai ukuran lama):")
print(f"  Kerugian = {s['ukuran']:.6f} ETH x ${jarak_baru:,.2f} = ${rugi_lupa:,.2f}")
print(f"  = 2x risiko rencana (${RISIKO_USD:,.2f} -> ${rugi_lupa:,.2f}), "
      f"yaitu {rugi_lupa / AKUN * 100:.2f}% akun, bukan 1,5%.")
print("  Pelajaran: stop lebih lebar TIDAK menambah risiko dolar — ASALKAN ukuran")
print("  posisi dikecilkan proporsional. Lupa mengecilkan = risiko berlipat.")

print("\n" + "=" * 74)
print("KESIMPULAN JURNAL")
print("=" * 74)
print("  1. Risiko dolar ditentukan DULU ($37,50), ukuran posisi MENGIKUTI jarak stop.")
print("  2. Stop rapat -> posisi besar & notional besar; stop lebar -> posisi kecil.")
print("  3. Perlebar stop 2x + kecilkan posisi 2x = risiko dolar TETAP $37,50 (terbukti).")
print("  4. Lupa mengecilkan posisi setelah stop 2x = rugi $75,00 (3% akun).")
print("  5. Notional bisa > risiko berkali lipat — yang dijaga adalah risiko, bukan notional.")

print("\n" + "=" * 74)
print("KUIS RESMI L13 (hitung dengan rumus)")
print("=" * 74)
print("  Soal: Akun $4.000, risiko 0,5% per trade. Long SOL di $150, stop di $140.")
print("  Risiko dolar = $4.000 x 0,5% = $20,00.")
print("  Jarak stop   = $150 - $140 = $10.")
print("  Ukuran posisi = $20 / $10 = 2 SOL.")
print("  -> Jawaban: opsi [1] \"2 SOL\".")
print("  Bukan 0,13 SOL (itu $20/$150 — salah, membagi dengan harga entry, bukan")
print("  jarak stop), bukan 20 SOL ($200/$10 — salah, memakai 5% bukan 0,5%),")
print("  bukan 26,67 SOL ($400/$15 — salah total).")
print("=" * 74)
print("Semua angka dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
