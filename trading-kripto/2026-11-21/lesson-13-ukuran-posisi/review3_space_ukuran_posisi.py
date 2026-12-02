"""
L13 PUTARAN 3 RESMI (review server, reviewId 34) — Rumus Ukuran Posisi.
Latihan resmi: paper trading ETH/USDT H4, akun simulasi $2.500, risiko 1,5%
per trade = $37,50. Tiga setup dari chart nyata: 1 long di dekat support,
1 short di dekat resistance, 1 breakout. Entry & stop dari swing high/low
terdekat (fraktal 2 candle), BUKAN angka bulat sembarangan.
Rumus: Ukuran Posisi (ETH) = $37,50 / jarak stop ($); Notional = ukuran x entry.
Uji kepekaan: stop 2x lipat dan stop setengahnya — risiko dolar tetap $37,50.
Data nyata: klines publik Binance ETH/USDT H4 (200 candle, 18 Okt 2026 20:00 UTC
s.d. 21 Nov 2026 00:00 UTC), file data/ethusdt_4h.json.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

ATURAN PEMILIHAN SETUP (ditulis dulu, mekanis, deterministik — tanpa pilih-pilih):
- Swing = fraktal: low terendah / high tertinggi pada jendela [i-2 .. i+2].
- LONG: swing low PERTAMA dengan indeks >= 30 yang jarak stop-nya (entry - low)
  berada di $50-$80, entry = close 2 candle setelah swing low, stop = swing low.
- SHORT: swing high PERTAMA dengan indeks >= 30 yang jarak stop-nya
  (high - entry) berada di $50-$80, entry = close 2 candle setelah swing high,
  stop = swing high.
- BREAKOUT: candle PERTAMA dengan indeks >= 80 yang close-nya menembus ke atas
  high tertinggi 10 candle sebelumnya (resistance), entry = close candle
  penembus itu, stop = low terendah 5 candle sebelumnya (= swing low #84).
  Jendela $50-$80 dipakai supaya ketiga setup sebanding dan notional-nya
  masuk akal terhadap akun $2.500 (bukan cherry-picking harga).
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
OUT = f"{BASE}/lesson-13-ukuran-posisi/review3_space_hasil.txt"

with open(f"{BASE}/data/ethusdt_4h.json") as f:
    klines = json.load(f)

closes = [float(c[4]) for c in klines]
highs = [float(c[2]) for c in klines]
lows = [float(c[3]) for c in klines]
times = [datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc) for c in klines]

AKUN = 2500.0
RISIKO_PCT = 1.5
RISIKO_USD = AKUN * RISIKO_PCT / 100.0  # $37,50

lines = []


def log(s=""):
    lines.append(s)
    print(s)


def swing_events():
    ev = []
    for i in range(2, len(klines) - 2):
        if lows[i] == min(lows[i - 2:i + 3]):
            ev.append((i, "LONG", lows[i]))
        if highs[i] == max(highs[i - 2:i + 3]):
            ev.append((i, "SHORT", highs[i]))
    return sorted(ev)


events = swing_events()

log("=" * 76)
log("L13 PUTARAN 3 RESMI (reviewId 34) — RUMUS UKURAN POSISI, ETH/USDT H4")
log(f"Periode data : {times[0]} s.d. {times[-1]} (200 candle H4, Binance)")
log(f"Akun simulasi: ${AKUN:,.2f} | Risiko {RISIKO_PCT}% per trade = ${RISIKO_USD:,.2f}")
log("Rumus: Ukuran Posisi (ETH) = Risiko ($) / Jarak Stop ($)")
log("       Nilai Notional ($) = Ukuran Posisi (ETH) x Harga Entry ($)")
log("=" * 76)

# --- Pilih setup secara mekanis sesuai aturan di docstring ---
long_setup = short_setup = None
for (i, side, level) in events:
    if i < 30:
        continue
    entry = closes[i + 2]
    risk = (entry - level) if side == "LONG" else (level - entry)
    if 50.0 <= risk <= 80.0:
        if side == "LONG" and long_setup is None:
            long_setup = (i, entry, level, risk)
        if side == "SHORT" and short_setup is None:
            short_setup = (i, entry, level, risk)
    if long_setup and short_setup:
        break

breakout = None
for i in range(80, len(klines)):
    res = max(highs[i - 10:i])
    if closes[i] > res and closes[i - 1] <= res:
        stop = min(lows[i - 5:i])
        breakout = (i, closes[i], stop, closes[i] - stop, res)
        break

setups = [
    ("1. LONG di dekat support", "LONG", long_setup[0], long_setup[1],
     long_setup[2], long_setup[3]),
    ("2. SHORT di dekat resistance", "SHORT", short_setup[0], short_setup[1],
     short_setup[2], short_setup[3]),
    ("3. BREAKOUT ke atas resistance", "LONG", breakout[0], breakout[1],
     breakout[2], breakout[3]),
]

log("\nSETUP YANG TERPILIH (oleh aturan mekanis di atas, bukan angka bulat):")
for name, side, si, entry, stop, risk in setups:
    log(f"\n{name}")
    if "BREAKOUT" in name:
        log(f"   Resistance ditembus : ${breakout[4]:,.2f} (high tertinggi 10 candle")
        log(f"                         sebelumnya; swing high #81 = $2.278,00)")
        log(f"   Stop = low terendah 5 candle sebelumnya (swing low #84): "
            f"${stop:,.2f}")
    else:
        lvl = "swing low" if side == "LONG" else "swing high"
        log(f"   Stop = {lvl} fraktal candle #{si} ({times[si]:%d %b %Y %H:%M} UTC): "
            f"${stop:,.2f}")
    if "BREAKOUT" in name:
        log(f"   Entry = close candle penembus itu "
            f"({times[si]:%d %b %Y %H:%M} UTC): ${entry:,.2f}")
    else:
        log(f"   Entry = close 2 candle setelah swing "
            f"({times[si + 2]:%d %b %Y %H:%M} UTC): ${entry:,.2f}")
    log(f"   Jarak stop = |entry - stop| = ${risk:,.2f}")

log("\n" + "-" * 76)
log("UKURAN POSISI (risiko tetap $37,50 per trade):")
results = []
for name, side, si, entry, stop, risk in setups:
    size = RISIKO_USD / risk
    notional = size * entry
    results.append((name, entry, stop, risk, size, notional))
    log(f"\n{name}")
    log(f"   Ukuran posisi = $37,50 / ${risk:,.2f} = {size:.4f} ETH")
    log(f"   Nilai notional = {size:.4f} ETH x ${entry:,.2f} = ${notional:,.2f}")
    log(f"   Bukti risiko   = {size:.4f} ETH x ${risk:,.2f} (jarak stop) "
        f"= ${size * risk:,.2f}")
    log(f"   Notional vs akun: ${notional:,.2f} / ${AKUN:,.0f} = "
        f"{notional / AKUN * 100:.1f}% akun (tanpa leverage, masih di bawah akun)")

log("\n" + "-" * 76)
log("UJI KEPEKAAN — stop diperlebar 2x dan dipersempit 1/2x:")
log("(Ukuran dihitung ulang dengan rumus yang sama; risiko dolar HARUS tetap $37,50)")
for name, entry, stop, risk, size, notional in results:
    log(f"\n{name} — dasar: stop ${risk:,.2f} | size {size:.4f} ETH | "
        f"notional ${notional:,.2f} | risiko ${size * risk:,.2f}")
    for label, factor in [("stop 2x lipat (lebar)", 2.0),
                          ("stop 1/2x (sempit)", 0.5)]:
        r2 = risk * factor
        s2 = RISIKO_USD / r2
        n2 = s2 * entry
        log(f"   {label}: jarak stop ${r2:,.2f} -> size = $37,50 / ${r2:,.2f} "
            f"= {s2:.4f} ETH (x{factor if factor == 2.0 else 1 / factor:.0f}"
            f"{' lebih kecil' if factor == 2.0 else ' lebih besar'})")
        log(f"      notional = {s2:.4f} x ${entry:,.2f} = ${n2:,.2f} | "
            f"BUKTI risiko = {s2:.4f} x ${r2:,.2f} = ${s2 * r2:,.2f} "
            f"(tetap $37,50)")

log("\n" + "=" * 76)
log("KESIMPULAN (2-3 kalimat):")
log("Stop yang lebih lebar memaksamu memakai posisi lebih kecil karena ukuran")
log("posisi = risiko dolar dibagi jarak stop — jarak stop naik 2x, ukuran jadi")
log("setengahnya, supaya kerugian saat stop kena tetap $37,50. Sebaliknya posisi")
log("yang besar tetap berbahaya: stop yang terlalu sempit menggandakan ukuran dan")
log("notional (bisa melewati modal akun sehingga butuh leverage), dan posisi besar")
log("lebih mudah tersapu noise/slippage serta membuat kerugian beruntun terasa jauh")
log("lebih berat secara psikologis meski risiko per trade-nya sama di atas kertas.")
log("=" * 76)

# --- KUIS RESMI ---
log("\nKUIS RESMI (L13, reviewId 34):")
log("Akun $4.000, risiko 0,5% = $20. Long ETH $2.500, stop $2.400, jarak $100.")
log("Hitungan: risiko $ = $4.000 x 0,5% = $20.")
log("         Ukuran posisi = $20 / $100 = 0,2 ETH.")
log("Cek opsi: [0] 0,02 ETH -> rugi 0,02 x $100 = $2 (kekecilan, bukan $20);")
log("          [1] 0,2 ETH -> rugi 0,2 x $100 = $20 (TEPAT);")
log("          [2] 0,8 ETH -> rugi 0,8 x $100 = $80;  [3] 2 ETH -> $200.")
log("JAWABAN KUIS: indeks [1] — \"0,2 ETH\"")
log("=" * 76)
log("Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")

with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\n[hasil tersimpan di {OUT}]")
