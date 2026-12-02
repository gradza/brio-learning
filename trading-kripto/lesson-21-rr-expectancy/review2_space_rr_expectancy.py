"""
L21 PUTARAN 2 RESMI (server, reviewId 26) — R:R Minimum 1:2 dan Expectancy.
Latihan resmi: paper trading perbandingan R:R di chart H4 BTCUSDT dan ETHUSDT
(bukan H1 seperti sebelumnya). 12 setup berbeda, tiap setup: entry, stop loss,
target 2R dan target 3R, risiko tetap 0,5% modal per trade (1R = 0,5%).
Hasil tiap setup dicatat 2x: (1) TP di 2R dan (2) ditahan sampai 3R. Untuk kedua
skenario: win rate, rata-rata win (R), rata-rata loss (R), dan expectancy =
(win rate x rata-rata win) - ((1 - win rate) x rata-rata loss). Bandingkan
kedua expectancy + win rate impas (33% untuk 1:2; 25% untuk 1:3).
Data nyata: klines publik Binance BTC/USDT H4 & ETH/USDT H4 (200 candle,
18 Okt 2026 20:00 UTC s.d. 21 Nov 2026 00:00 UTC), file data/*.json.
ATURAN SETUP MEKANIS (tertulis eksplisit, berlaku sama untuk semua setup):
  - 6 setup per aset (BTC, ETH) = 12 total, indeks entry i = 30, 55, 80, 105,
    130, 155 (stride 25 candle, tanpa pilih-pilih).
  - Arah: LONG jika close[i] > SMA-20 close (rezim naik), SHORT jika sebaliknya.
  - Entry = close candle i.
  - Stop LONG  = low terendah 5 candle sebelum i (i-5..i-1); stop SHORT = high
    tertinggi 5 candle sebelum i. Jarak stop = 1R.
  - Target 2R = entry +/- 2 x jarak stop; target 3R = entry +/- 3 x jarak stop.
  - Horizon maksimal 12 candle H4 (= 48 jam) sesudah entry; dicek per candle
    dengan high/low: mana yang kena dulu, stop atau target.
  - Jika dalam 12 candle tidak ada yang kena: keluar di close candle i+12,
    hasil R = (exit - entry) / jarak stop (bertanda; LONG +, SHORT dibalik).
    Menang jika R > 0, kalah jika R < 0.
  - Skenario 2R: kena target 2R -> +2R; kena stop dulu -> -1R.
    Skenario 3R: kena target 3R -> +3R; kena stop dulu -> -1R.
    (Di skenario 3R, harga yang sempat menyentuh 2R tapi tidak sampai 3R lalu
    kena stop tetap dihitung -1R — itulah harga menahan sampai 3R.)
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.
BATAS JUJUR: sampel 12 setup dari satu periode (10-21 Nov 2026) TIDAK cukup
untuk menilai strategi — ini latihan hitung expectancy, bukan validasi strategi.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
RISIKO_PCT = 0.5  # 1R = 0,5% modal
IDX = [30, 55, 80, 105, 130, 155]
HORIZON = 12  # candle H4 = 48 jam
SWING_N = 5
SMA_N = 20

def load(symbol):
    with open(f"{BASE}/data/{symbol}_4h.json") as f:
        k = json.load(f)
    return {
        "open": [float(x[1]) for x in k],
        "high": [float(x[2]) for x in k],
        "low": [float(x[3]) for x in k],
        "close": [float(x[4]) for x in k],
        "time": [datetime.fromtimestamp(x[0] / 1000, tz=timezone.utc) for x in k],
    }

def sma(vals, i, n):
    return sum(vals[i - n + 1:i + 1]) / n

def evaluasi_setup(d, i):
    """Kembalikan dict hasil setup di indeks i (arah, entry, stop, R 2R & 3R)."""
    arah = "LONG" if d["close"][i] > sma(d["close"], i, SMA_N) else "SHORT"
    entry = d["close"][i]
    if arah == "LONG":
        stop = min(d["low"][i - SWING_N:i])
    else:
        stop = max(d["high"][i - SWING_N:i])
    jarak = abs(entry - stop)  # 1R dalam harga
    assert jarak > 0, "jarak stop nol"

    def hasil(target_R):
        target = entry + target_R * jarak if arah == "LONG" else entry - target_R * jarak
        for j in range(i + 1, min(i + 1 + HORIZON, len(d["close"]))):
            if arah == "LONG":
                kena_stop = d["low"][j] <= stop
                kena_target = d["high"][j] >= target
            else:
                kena_stop = d["high"][j] >= stop
                kena_target = d["low"][j] <= target
            if kena_stop and kena_target:
                # satu candle kena keduanya: stop diutamakan (konservatif)
                return -1.0, "stop"
            if kena_stop:
                return -1.0, "stop"
            if kena_target:
                return float(target_R), "target"
        # horizon habis: keluar di close candle terakhir horizon
        j_exit = min(i + HORIZON, len(d["close"]) - 1)
        r = (d["close"][j_exit] - entry) / jarak
        if arah == "SHORT":
            r = -r
        return r, "horizon"

    r2, cara2 = hasil(2)
    r3, cara3 = hasil(3)
    return {"arah": arah, "entry": entry, "stop": stop, "jarak": jarak,
            "r2": r2, "cara2": cara2, "r3": r3, "cara3": cara3,
            "waktu": d["time"][i]}

def statistik(rs):
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r < 0]
    n = len(rs)
    wr = len(wins) / n
    avg_win = sum(wins) / len(wins) if wins else 0.0
    avg_loss = abs(sum(losses) / len(losses)) if losses else 0.0
    exp = wr * avg_win - (1 - wr) * avg_loss
    return {"n": n, "win": len(wins), "wr": wr, "avg_win": avg_win,
            "avg_loss": avg_loss, "exp": exp}

print("=" * 78)
print("L21 PUTARAN 2 RESMI — R:R MINIMUM 1:2 DAN EXPECTANCY (H4 BTC & ETH)")
print(f"Risiko tetap {RISIKO_PCT}% modal per trade (1R = {RISIKO_PCT}%) | "
      f"12 setup | horizon {HORIZON} candle H4 (48 jam)")
print("=" * 78)

semua = []
for symbol in ("btcusdt", "ethusdt"):
    d = load(symbol)
    print(f"\n{symbol.upper()} H4: {d['time'][0]} s.d. {d['time'][-1]} "
          f"({len(d['close'])} candle)")
    for i in IDX:
        s = evaluasi_setup(d, i)
        s["aset"] = symbol.upper()
        semua.append(s)
        n = len(semua)
        print(f"  Setup {n:>2} {s['aset']:7} {s['waktu']:%d %b %H:%M} {s['arah']:5} "
              f"entry ${s['entry']:>10,.2f} stop ${s['stop']:>10,.2f} "
              f"1R=${s['jarak']:>8,.2f} | 2R: {s['r2']:+.2f}R ({s['cara2']}) | "
              f"3R: {s['r3']:+.2f}R ({s['cara3']})")

for label, key in (("SKENARIO TP 2R", "r2"), ("SKENARIO TAHAN 3R", "r3")):
    st = statistik([s[key] for s in semua])
    print("\n" + "=" * 78)
    print(label)
    print("=" * 78)
    print(f"  Setup: {st['n']} | Menang: {st['win']} | Kalah: {st['n'] - st['win']}")
    print(f"  Win rate        = {st['win']}/{st['n']} = {st['wr'] * 100:.1f}%")
    print(f"  Rata-rata win   = {st['avg_win']:.2f}R")
    print(f"  Rata-rata loss  = {st['avg_loss']:.2f}R")
    print(f"  Expectancy      = ({st['wr']:.3f} x {st['avg_win']:.2f}) "
          f"- ({1 - st['wr']:.3f} x {st['avg_loss']:.2f}) = {st['exp']:+.4f}R per trade")
    print(f"  Dalam % modal   = {st['exp'] * RISIKO_PCT:+.3f}% per trade "
          f"(1R = {RISIKO_PCT}%)")
    if label.startswith("SKENARIO TP"):
        st2 = st
    else:
        st3 = st

print("\n" + "=" * 78)
print("PERBANDINGAN & KESIMPULAN JURNAL")
print("=" * 78)
print(f"  TP 2R : win rate {st2['wr'] * 100:.1f}% | expectancy {st2['exp']:+.4f}R/trade")
print(f"  Tahan 3R: win rate {st3['wr'] * 100:.1f}% | expectancy {st3['exp']:+.4f}R/trade")
if st2["wr"] == st3["wr"]:
    print(f"  Di sampel ini win rate KEDUA skenario SAMA ({st2['wr'] * 100:.0f}%), jadi")
    print("  keunggulan 3R bukan dari win rate — melainkan dari rata-rata win yang")
    print(f"  lebih besar ({st3['avg_win']:.2f}R vs {st2['avg_win']:.2f}R): target lebih")
    print("  jauh membayar saat kena. Prinsip umumnya tetap: 3R boleh punya win rate")
    print("  lebih rendah dari 2R dan tetap lebih untung, karena ambang impasnya")
    print("  lebih rendah (25% vs 33%) — di sampel ini efek itu belum terlihat")
    print("  karena win rate-nya kebetulan sama.")
lebih = "TP 2R" if st2["exp"] > st3["exp"] else ("Tahan 3R" if st3["exp"] > st2["exp"] else "keduanya sama")
print(f"  -> Skenario lebih menguntungkan di sampel ini: {lebih}.")
print("  Win rate impas: 1:2 -> 1/(1+2) = 33,3% | 1:3 -> 1/(1+3) = 25,0%.")
print("  Artinya target 3R boleh kalah lebih sering (cukup menang 1 dari 4)")
print("  dan tetap impas — tapi tiap kekalahan 'hampir menang' (sentuh 2R lalu")
print("  berbalik ke stop) terasa mahal; itulah trade-off menahan sampai 3R.")
print("  BATAS JUJUR: 12 setup dari satu periode 18 Okt-21 Nov 2026 TIDAK cukup")
print("  untuk menilai strategi. Expectancy di atas hanya latihan hitung —")
print("  butuh ratusan trade di banyak rezim pasar sebelum ada kesimpulan strategi.")

print("\n" + "=" * 78)
print("KUIS RESMI L21 (hitung expectancy masing-masing)")
print("=" * 78)
print("  1R = 1% modal. Expectancy = (WR x avg win) - ((1-WR) x avg loss).")
ea = 0.30 * 3 - 0.70 * 1
eb = 0.55 * 1 - 0.45 * 1
print(f"  Trader A: (0,30 x 3R) - (0,70 x 1R) = 0,90 - 0,70 = {ea:+.2f}R per trade")
print(f"  Trader B: (0,55 x 1R) - (0,45 x 1R) = 0,55 - 0,45 = {eb:+.2f}R per trade")
print("  -> Trader A lebih menguntungkan (+0,20R vs +0,10R per trade),")
print("     meski win rate A (30%) jauh di bawah B (55%).")
print("  -> Jawaban: opsi [0] \"Trader A lebih menguntungkan: A +0,20R, B +0,10R per trade\".")
print("  Bukan opsi [1] (itu memakai win rate mentah sebagai expectancy),")
print("  bukan opsi [2] (0,90R lupa mengurangi kerugian 0,70R),")
print("  bukan opsi [3] (keduanya untung, bukan merugi).")
print("=" * 78)
print("Semua angka dihitung skrip dari data nyata; bukan karangan.")
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order.")
