"""
L21 Putaran 2 (review) — R:R 1:2 & Expectancy, VARIASI BERBEDA dari putaran 1.
Aset BERBEDA: ETH (R1: BTC). Aturan sama (mekanis, deterministik):
  - 20 trade LONG, entry di close candle tiap 8 candle mulai indeks 8;
    bila swing low 5 candle sebelumnya >= entry (stop tidak valid untuk long),
    entry digeser maju 1 candle sampai stop valid (level tetap nyata).
  - Stop  = swing low = low terendah 5 candle SEBELUM entry.
  - Target = entry + 2 x (entry - stop)  -> R:R tetap 1:2.
  - Horizon: 48 candle berikutnya. Yang kena duluan menang:
    low <= stop -> loss -1R ; high >= target -> win +2R.
    Keduanya kena dalam 1 candle yang sama -> dihitung LOSS (konservatif).
    Tidak kena keduanya dalam horizon -> R mark-to-market dari close terakhir.
Data nyata: klines publik Binance ETH/USDT H1 (200 candle, 12 Nov 2026 20:00 UTC
s.d. 21 Nov 2026 03:00 UTC), file data/ethusdt_1h.json.
Expectancy = (Win% x Rata-rata Win) - (Loss% x Rata-rata Loss), dalam satuan R.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"

with open(f"{BASE}/data/ethusdt_1h.json") as f:
    klines = json.load(f)

closes = [float(c[4]) for c in klines]
highs = [float(c[2]) for c in klines]
lows = [float(c[3]) for c in klines]
times = [datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc) for c in klines]

print("=" * 78)
print("L21 PUTARAN 2 — R:R 1:2 & EXPECTANCY di ETH (variasi baru; R1 memakai BTC)")
print(f"Periode data : {times[0]} s.d. {times[-1]} (200 candle H1)")
print("Aturan: long, entry=close, stop=low terendah 5 candle sebelumnya,")
print("target=entry+2x risiko (R:R 1:2), horizon 48 candle.")
print("=" * 78)

trades = []
entry_idx = []
cand = 8
while len(entry_idx) < 20 and cand < 192:
    i = cand
    while i < cand + 8 and min(lows[i - 5:i]) >= closes[i]:
        i += 1
    if i < cand + 8 and min(lows[i - 5:i]) < closes[i]:
        entry_idx.append(i)
    cand += 8
assert len(entry_idx) == 20, f"hanya {len(entry_idx)} trade valid ditemukan"

for n, i in enumerate(entry_idx, start=1):
    entry = closes[i]
    stop = min(lows[i - 5:i])
    risk = entry - stop
    target = entry + 2 * risk
    horizon_end = min(i + 48, len(klines) - 1)
    outcome, r_value, hit_idx, note = None, None, None, ""
    for j in range(i + 1, horizon_end + 1):
        hit_stop = lows[j] <= stop
        hit_target = highs[j] >= target
        if hit_stop and hit_target:
            outcome, r_value, hit_idx = "LOSS", -1.0, j
            note = "stop & target kena di candle yang sama -> dihitung LOSS (konservatif)"
            break
        if hit_stop:
            outcome, r_value, hit_idx = "LOSS", -1.0, j
            break
        if hit_target:
            outcome, r_value, hit_idx = "WIN", 2.0, j
            break
    if outcome is None:
        r_value = (closes[horizon_end] - entry) / risk
        outcome = "WIN*" if r_value > 0 else ("LOSS*" if r_value < 0 else "FLAT*")
        hit_idx = horizon_end
        note = "tidak kena stop/target dalam horizon -> R mark-to-market"
    trades.append({"no": n, "i": i, "waktu": times[i], "entry": entry, "stop": stop,
                   "target": target, "risk": risk, "outcome": outcome, "r": r_value,
                   "hit_idx": hit_idx, "note": note})
    print(f"\nTrade {n:2d} | entry candle #{i} {times[i]:%d %b %H:%M} UTC")
    print(f"  Entry ${entry:,.2f} | Stop ${stop:,.2f} | Risiko ${risk:,.2f} | "
          f"Target ${target:,.2f} | R:R 1:2")
    print(f"  Hasil: {outcome} {r_value:+.2f}R (candle #{hit_idx})"
          + (f" — {note}" if note else ""))

wins = [t for t in trades if t["r"] > 0]
losses = [t for t in trades if t["r"] < 0]
resolved = [t for t in trades if "*" not in t["outcome"]]
unresolved = [t for t in trades if "*" in t["outcome"]]
n = len(trades)
win_rate = len(wins) / n
loss_rate = len(losses) / n
avg_win = sum(t["r"] for t in wins) / len(wins) if wins else 0.0
avg_loss = abs(sum(t["r"] for t in losses) / len(losses)) if losses else 0.0
expectancy = (win_rate * avg_win) - (loss_rate * avg_loss)
total_r = sum(t["r"] for t in trades)

print("\n" + "=" * 78)
print("RINGKASAN 20 TRADE PAPER (ETH H1, R:R 1:2, horizon 48 candle)")
print("=" * 78)
print(f"  Total trade          : {n}")
print(f"  Win                  : {len(wins)}  | Loss: {len(losses)}")
print(f"  Terselesaikan (kena stop/target): {len(resolved)} | "
      f"Mark-to-market (horizon habis): {len(unresolved)}")
print(f"  Win rate             : {win_rate * 100:.1f}%  (breakeven R:R 1:2 = 33,3%)")
print(f"  Rata-rata win        : {avg_win:.2f}R")
print(f"  Rata-rata loss       : {avg_loss:.2f}R")
print(f"  Total                : {total_r:+.2f}R dari {n} trade")
print(f"  EXPECTANCY           : ({win_rate:.2f} x {avg_win:.2f}) - "
      f"({loss_rate:.2f} x {avg_loss:.2f}) = {expectancy:+.4f}R per trade")

print("\n" + "=" * 78)
print("KESIMPULAN JUJUR (sesuai batas materi):")
print("=" * 78)
print("  - Sama seperti putaran 1: HANYA 20 trade, SATU aset (ETH), SATU timeframe")
print("    (H1), SATU periode 9 hari yang mayoritas downtrend — expectancy ini")
print("    TIDAK BISA dipercaya sebagai gambaran strategi jangka panjang.")
print("  - Materi mensyaratkan minimal 30-50 trade paper sebelum menilai strategi;")
print("    20 trade di bawah ambang itu. Fee & slippage belum dihitung.")
print("  - Nilai latihan ini: menghitung R:R dan expectancy dengan benar dari")
print("    level nyata, dan melihat sendiri bahwa long melawan downtrend dengan")
print("    R:R 1:2 tetap butuh win rate > 33,3% untuk impas.")
print("\nKUIS LATIHAN (data nyata, penalaran dari materi):")
print("  Soal: dari 20 trade ETH di atas, bila win rate 25% dengan rata-rata win")
print("  2R dan rata-rata loss 1R, berapa expectancy?")
print("  Hitung: (0,25 x 2) - (0,75 x 1) = 0,50 - 0,75 = -0,25R per trade.")
print("  Penalaran: win rate 25% di bawah breakeven 33,3% untuk R:R 1:2, jadi")
print("  expectancy negatif — strategi seperti itu merugi dalam jangka panjang")
print("  meski tiap win-nya 2R. Win rate saja tidak cukup; kombinasinya yang penting.")
print("=" * 78)
print("Semua angka di atas dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
