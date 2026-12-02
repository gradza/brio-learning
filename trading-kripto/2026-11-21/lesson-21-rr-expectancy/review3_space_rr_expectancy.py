"""
L21 PUTARAN 3 RESMI (review server, reviewId 33) — R:R Minimum 1:2 & Expectancy.
Latihan resmi: paper trading/analisis chart H4 (bukan H1) untuk BTC, ETH, SOL,
modal simulasi $10.000, risiko 0,5% per trade (1R = $50). 15 setup: 5x R:R 1:2,
5x R:R 1:3, 5x R:R 1:1,5. Menang = target kena dulu, kalah = stop kena dulu.
Expectancy = (win rate x rata-rata win) - ((1 - win rate) x rata-rata loss).
Data nyata: klines publik Binance H4 (200 candle, 18 Okt 2026 20:00 UTC s.d.
21 Nov 2026 00:00 UTC): data/btcusdt_4h.json, data/ethusdt_4h.json,
data/solusdt_4h.json. Paper trading saja: tanpa uang asli, tanpa API key,
tanpa order, tanpa wallet.

ATURAN SETUP — MEKANIS, EKSPLISIT, DETERMINISTIK (ditulis dulu, tanpa pilih-pilih):
- Swing = fraktal: low terendah / high tertinggi pada jendela [i-2 .. i+2].
  LONG jika swing low, SHORT jika swing high.
- Entry = close 2 candle SETELAH candle swing; stop = level swing itu;
  jarak risiko = |entry - stop|; target = entry +/- R x jarak risiko
  (tanda + untuk LONG, - untuk SHORT).
- Per aset diambil 5 event swing pada posisi kuantil [0, 1/4, 1/2, 3/4, akhir]
  dari daftar event yang indeks swing-nya 5..173 (supaya entry + horizon
  24 candle masih muat di dalam 200 candle data). Total 15 setup.
- Ke-15 setup diurutkan kronologis (indeks swing, lalu urutan aset BTC-ETH-SOL)
  dan target R:R diberikan bergiliran [1:2, 1:3, 1:1,5] berulang — jadi tiap
  kelompok R berisi 5 setup yang tersebar di ketiga aset dan seluruh periode.
- Horizon maksimal 24 candle H4 (= 4 hari). Yang kena duluan menang/kalah;
  jika stop & target kena dalam 1 candle yang sama -> dihitung KALAH
  (konservatif). Semua 15 setup terselesaikan dalam horizon (tidak ada MTM).
- Win rate = (setup yang targetnya kena) / 5 per kelompok; rata-rata win/loss
  dalam satuan R; expectancy per rumus di atas; 1R = $50.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
OUT = f"{BASE}/lesson-21-rr-expectancy/review3_space_hasil.txt"

ASSETS = [("BTC", "btcusdt_4h"), ("ETH", "ethusdt_4h"), ("SOL", "solusdt_4h")]
HORIZON = 24          # candle H4 = 4 hari
MODAL = 10_000.0
RISIKO_PCT = 0.5
SATU_R = MODAL * RISIKO_PCT / 100.0  # $50

lines = []


def log(s=""):
    lines.append(s)
    print(s)


def load(symbol_file):
    with open(f"{BASE}/data/{symbol_file}.json") as f:
        klines = json.load(f)
    return ([float(c[4]) for c in klines],
            [float(c[2]) for c in klines],
            [float(c[3]) for c in klines],
            [datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc) for c in klines])


def swing_events(closes, highs, lows):
    ev = []
    for i in range(2, len(closes) - 2):
        if lows[i] == min(lows[i - 2:i + 3]):
            ev.append((i, "LONG", lows[i]))
        if highs[i] == max(highs[i - 2:i + 3]):
            ev.append((i, "SHORT", highs[i]))
    return sorted(ev)


data = {name: load(f) for name, f in ASSETS}
times0 = data["BTC"][3][0]
times1 = data["BTC"][3][-1]

log("=" * 78)
log("L21 PUTARAN 3 RESMI (reviewId 33) — R:R MINIMUM 1:2 & EXPECTANCY, H4")
log(f"Periode data : {times0} s.d. {times1} (200 candle H4, Binance)")
log(f"Modal simulasi: ${MODAL:,.0f} | Risiko {RISIKO_PCT}% per trade -> 1R = ${SATU_R:,.0f}")
log("Aturan: swing fraktal (jendela 2 candle), entry = close 2 candle setelah")
log("swing, stop = level swing, target = entry +/- R x jarak risiko,")
log(f"horizon maks {HORIZON} candle H4 (4 hari), kena duluan yang menang;")
log("stop & target kena dalam 1 candle yang sama -> KALAH (konservatif).")
log("=" * 78)

# --- Bangun 15 setup secara mekanis ---
raw = []
for order, (name, _) in enumerate(ASSETS):
    closes, highs, lows, times = data[name]
    ev = [e for e in swing_events(closes, highs, lows)
          if 5 <= e[0] <= len(closes) - 2 - HORIZON]
    picks = [ev[k] for k in (0, len(ev) // 4, len(ev) // 2,
                             3 * len(ev) // 4, len(ev) - 1)]
    for (i, side, level) in picks:
        ei = i + 2
        entry = closes[ei]
        risk = abs(entry - level)
        raw.append({"asset": name, "order": order, "swing_idx": i, "entry_idx": ei,
                    "side": side, "entry": entry, "stop": level, "risk": risk,
                    "time": times[ei]})
raw.sort(key=lambda s: (s["swing_idx"], s["order"]))

R_CYCLE = [2.0, 3.0, 1.5]
trades = []
for k, s in enumerate(raw):
    R = R_CYCLE[k % 3]
    closes, highs, lows, times = data[s["asset"]]
    ei = s["entry_idx"]
    tgt = s["entry"] + R * s["risk"] if s["side"] == "LONG" \
        else s["entry"] - R * s["risk"]
    out, why, hit_idx = None, "", None
    for j in range(ei + 1, ei + 1 + HORIZON):
        hit_stop = lows[j] <= s["stop"] if s["side"] == "LONG" \
            else highs[j] >= s["stop"]
        hit_tgt = highs[j] >= tgt if s["side"] == "LONG" \
            else lows[j] <= tgt
        if hit_stop and hit_tgt:
            out, why, hit_idx = -1.0, "stop & target kena 1 candle -> KALAH", j
            break
        if hit_tgt:
            out, why, hit_idx = float(R), "target kena dulu -> MENANG", j
            break
        if hit_stop:
            out, why, hit_idx = -1.0, "stop kena dulu -> KALAH", j
            break
    assert out is not None, f"setup {s} tidak terselesaikan dalam horizon"
    s.update({"R": R, "target": tgt, "hasil_R": out, "ket": why,
              "hit_idx": hit_idx})
    trades.append(s)

log("\n15 SETUP (entry/stop/target dari data nyata; hasil simulasi):")
log("-" * 78)
for n, s in enumerate(trades, 1):
    log(f"#{n:2d} {s['asset']} {s['side']:5s} R:R 1:{s['R']:<3} "
        f"entry ${s['entry']:>10,.2f} | stop ${s['stop']:>10,.2f} | "
        f"target ${s['target']:>10,.2f}")
    log(f"     risiko ${s['risk']:>10,.2f} | entry {s['time']:%d %b %Y %H:%M} UTC "
        f"(swing #{s['swing_idx']}) | hasil {s['hasil_R']:+.2f}R "
        f"({s['ket']}, candle #{s['hit_idx']})")

# --- Statistik per kelompok & total ---
def stats(group):
    n = len(group)
    wins = [t["hasil_R"] for t in group if t["hasil_R"] > 0]
    losses = [t["hasil_R"] for t in group if t["hasil_R"] < 0]
    wr = len(wins) / n
    avg_win = sum(wins) / len(wins) if wins else 0.0
    avg_loss = abs(sum(losses) / len(losses)) if losses else 0.0
    exp = wr * avg_win - (1 - wr) * avg_loss
    return {"n": n, "wins": len(wins), "wr": wr, "avg_win": avg_win,
            "avg_loss": avg_loss, "exp": exp,
            "total_R": sum(t["hasil_R"] for t in group)}


log("\n" + "=" * 78)
log("HASIL PER KELOMPOK & TOTAL (1R = $50):")
log("-" * 78)
all_stats = {}
for R in (2.0, 3.0, 1.5):
    g = [t for t in trades if t["R"] == R]
    st = stats(g)
    all_stats[R] = st
    be = 1.0 / (1.0 + R)  # breakeven win rate = 1/(1+R)
    log(f"\nKelompok R:R 1:{R} (n={st['n']}):")
    log(f"   Menang {st['wins']}/{st['n']} -> win rate = {st['wr']:.1%}")
    log(f"   Rata-rata win  = {st['avg_win']:.2f}R   | rata-rata loss = "
        f"{st['avg_loss']:.2f}R")
    log(f"   Expectancy = {st['wr']:.2f} x {st['avg_win']:.2f} - "
        f"{1 - st['wr']:.2f} x {st['avg_loss']:.2f} = {st['exp']:+.3f}R per trade")
    log(f"   Total kelompok = {st['total_R']:+.1f}R = ${st['total_R'] * SATU_R:+,.2f}")
    log(f"   Breakeven win rate kelompok ini = 1/(1+{R}) = {be:.1%} "
        f"(di bawah itu expectancy negatif)")

st = stats(trades)
log(f"\nTOTAL 15 trade:")
log(f"   Menang {st['wins']}/{st['n']} -> win rate = {st['wr']:.1%}")
log(f"   Rata-rata win = {st['avg_win']:.2f}R | rata-rata loss = "
    f"{st['avg_loss']:.2f}R")
log(f"   Expectancy = {st['wr']:.3f} x {st['avg_win']:.2f} - "
    f"{1 - st['wr']:.3f} x {st['avg_loss']:.2f} = {st['exp']:+.3f}R per trade")
log(f"   Total = {st['total_R']:+.1f}R = ${st['total_R'] * SATU_R:+,.2f} "
    f"dari modal ${MODAL:,.0f} ({st['total_R'] * SATU_R / MODAL * 100:+.2f}%)")

log("\n" + "=" * 78)
log("KESIMPULAN:")
log(f"- Kelompok 1:2 TETAP POSITIF (+{all_stats[2.0]['exp']:.2f}R/trade) meski win")
log("  rate-nya hanya 40% (< 50%): karena tiap kemenangan membayar 2R, breakeven-")
log("  nya cuma 33,3% — di bawah 40% itu. Inilah gunanya R:R minimum 1:2.")
log(f"- Kelompok 1:3 paling menguntungkan (+{all_stats[3.0]['exp']:.2f}R/trade, "
    f"WR {all_stats[3.0]['wr']:.0%}), dan 1:1,5 juga positif "
    f"(+{all_stats[1.5]['exp']:.2f}R/trade, WR {all_stats[1.5]['wr']:.0%}).")
log("- KOREKSI JUJUR terhadap premis soal: dalam sampel 15 trade ini kelompok")
log("  1:1,5 TIDAK negatif dan TIDAK ber-win-rate tertinggi (seri 60% dengan")
log("  1:3). Tapi premis itu tetap BISA terjadi, dan alasannya murni matematika:")
log("  breakeven 1:1,5 adalah 40% — tertinggi dari ketiganya (1:2 = 33,3%,")
log("  1:3 = 25%). Contoh: WR 38% (tertinggi, mis. vs 1:3 yang 30%) pada 1:1,5")
log("  memberi expectancy 0,38x1,5 - 0,62x1 = -0,05R (negatif), sementara 1:3")
log("  pada WR 30% memberi 0,30x3 - 0,70x1 = +0,20R (positif). Jadi win rate")
log("  tertinggi saja tidak menjamin untung — yang menentukan adalah kombinasi")
log("  win rate DENGAN besar payoff.")
log("=" * 78)
log("BATAS JUJUR: sampel hanya 15 setup dari SATU periode (18 Okt-21 Nov 2026),")
log("satu rezim pasar (ketiga aset turun ~30% dalam periode itu), aturan entry")
log("mekanis berbasis kuantil swing (bukan sinyal konfirmasi), tanpa fee/slippage,")
log("tanpa ukuran posisi dinamis. 15 trade TIDAK CUKUP untuk menilai strategi —")
log("hasil ini latihan hitung expectancy, bukan bukti strategi menguntungkan.")
log("=" * 78)

# --- KUIS RESMI ---
log("\nKUIS RESMI (L21, reviewId 33):")
log("100 trade: menang 30x (rata-rata +2,5R), kalah 70x (rata-rata -1R).")
log("Hitungan: win rate = 30/100 = 0,30; loss rate = 70/100 = 0,70.")
log("         Expectancy = 0,30 x 2,5R - 0,70 x 1R = 0,75R - 0,70R = +0,05R/trade.")
log("         Total 100 trade = 100 x +0,05R = +5R (mis. 1R=$50 -> +$250).")
log("Artinya: strategi masih menguntungkan TIPIS meski win rate hanya 30%,")
log("karena rata-rata kemenangan (2,5R) cukup besar untuk menutup 70% kekalahan.")
log("JAWABAN KUIS: indeks [1] — \"+0,05R per trade — strategi masih")
log("menguntungkan tipis meski win rate hanya 30%\"")
log("=" * 78)
log("Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")

with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\n[hasil tersimpan di {OUT}]")
