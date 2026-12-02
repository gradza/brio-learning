"""L22 Putaran 3 (REVIEW mandiri) — Apakah bias HTF berubah dari waktu ke waktu?
Variasi dari putaran 1 & 2: putaran 1 memakai D1 penuh (s/d 21 Nov),
putaran 2 memakai H4. Putaran 3 ini:
(a) menghitung ulang bias D1 pada jendela LAMA — 100 candle pertama
    (25 Jul s/d ~1 Nov 2026) — untuk BTC, ETH, SOL, lalu membandingkan
    dengan bias D1 putaran 1 (jendela penuh);
(b) memeriksa bias W1 BTC (40 candle, EMA 200 aproksimasi + EMA 50
    sebagai pembanding) sebagai HTF yang lebih tinggi dari D1.

CATATAN: latihan & kuis review resmi Space TIDAK tersedia di sesi ini
karena generateReviewRound tidak bisa dipanggil dari subagent (namespace
artifact di sini hanya restore/share/unshare; app.db dilarang disentuh
oleh AGENTS.md Space). Latihan ini dibuat mandiri dari materi L22;
koordinator perlu memanggil generateReviewRound di Space untuk
latihan/kuis resmi dan menandai review ini.
Sumber data: data/*_1d.json dan data/btcusdt_1w.json (klines Binance).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))

def load(sym, tf="1d"):
    with open(os.path.join(BASE, f"{sym}_{tf}.json")) as f:
        raw = json.load(f)
    return [(c[0] / 1000, float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5]))
            for c in raw]

def ema(closes, period):
    k = 2 / (period + 1)
    out = [closes[0]]
    for c in closes[1:]:
        out.append(c * k + out[-1] * (1 - k))
    return out

def swings(candles, n=3):
    res = []
    for i in range(n, len(candles) - n):
        h = candles[i][2]; l = candles[i][3]
        if all(h >= candles[j][2] for j in range(i - n, i + n + 1) if j != i) and \
           any(h > candles[j][2] for j in range(i - n, i + n + 1) if j != i):
            res.append((i, "H", h, candles[i][0]))
        if all(l <= candles[j][3] for j in range(i - n, i + n + 1) if j != i) and \
           any(l < candles[j][3] for j in range(i - n, i + n + 1) if j != i):
            res.append((i, "L", l, candles[i][0]))
    return res

def bias_dari(c):
    closes = [x[4] for x in c]
    last = closes[-1]
    e200 = ema(closes, 200)[-1]
    sw = swings(c)
    highs = [s for s in sw if s[1] == "H"]; lows = [s for s in sw if s[1] == "L"]
    if len(highs) < 2 or len(lows) < 2:
        return last, e200, "swing tidak cukup", "TIDAK DAPAT DITENTUKAN", None
    h1, h2 = highs[-2], highs[-1]; l1, l2 = lows[-2], lows[-1]
    hh, hl = h2[2] > h1[2], l2[2] > l1[2]
    lh, ll = h2[2] < h1[2], l2[2] < l1[2]
    struktur = ("HH + HL (uptrend)" if hh and hl else
                "LH + LL (downtrend)" if lh and ll else
                f"campuran/choppy (H {'naik' if hh else 'turun'}, L {'naik' if hl else 'turun'})")
    di_atas = last > e200
    if "uptrend" in struktur and di_atas: bias = "BULLISH"
    elif "downtrend" in struktur and not di_atas: bias = "BEARISH"
    elif di_atas: bias = "NETRAL"
    else: bias = "NETRAL-BEARISH"
    return last, e200, struktur, bias, (h2, l2)

def fmt_ts(ts):
    return datetime.datetime.fromtimestamp(ts, WIB).strftime("%Y-%m-%d")

BIAS_D1_R1 = {"btcusdt": "BEARISH", "ethusdt": "NETRAL-BEARISH", "solusdt": "BEARISH"}

print("=" * 70)
print("L22 PUTARAN 3 — BIAS D1 JENDELA LAMA (100 candle pertama) vs SEKARANG")
print("=" * 70)
print()
for sym in ["btcusdt", "ethusdt", "solusdt"]:
    c = load(sym)[:100]
    last, e200, struktur, bias, sl = bias_dari(c)
    r1 = BIAS_D1_R1[sym]
    berubah = "BERUBAH" if bias.split()[0] != r1.split()[0] else "TETAP"
    print(f"=== {sym.upper()}/USDT — D1 jendela lama ({len(c)} candle, "
          f"{fmt_ts(c[0][0])} s/d {fmt_ts(c[-1][0])}) ===")
    print(f"  Close akhir jendela : {last:,.2f} USD")
    print(f"  EMA 200 (aproksimasi, 100 candle): {e200:,.2f} — harga "
          f"{'DI ATAS' if last > e200 else 'DI BAWAH'} ({(last/e200-1)*100:+.2f}%)")
    print(f"  Struktur            : {struktur}")
    if sl:
        print(f"  Swing high terakhir : {sl[0][2]:,.2f} ({fmt_ts(sl[0][3])})")
        print(f"  Swing low terakhir  : {sl[1][2]:,.2f} ({fmt_ts(sl[1][3])})")
    print(f"  => BIAS D1 (jendela lama): {bias}")
    print(f"  vs BIAS D1 putaran 1 (jendela penuh): {r1}  => {berubah}")
    print()

print("=" * 70)
print("B. BIAS W1 BTC — HTF DI ATAS D1 (40 candle)")
print("=" * 70)
c = load("btcusdt", "1w")
closes = [x[4] for x in c]
last = closes[-1]
e200 = ema(closes, 200)[-1]
e50 = ema(closes, 50)[-1]
sw = swings(c, n=2)
highs = [s for s in sw if s[1] == "H"]; lows = [s for s in sw if s[1] == "L"]
print(f"  Close W1 terakhir : {last:,.2f} USD (terakhir {fmt_ts(c[-1][0])})")
print(f"  EMA 200 (W1)      : {e200:,.2f} [APROKSIMASI KUAT: hanya 40 candle]")
print(f"  EMA 50 (W1)       : {e50:,.2f} — harga {'DI ATAS' if last > e50 else 'DI BAWAH'} EMA 50")
print(f"  Posisi vs EMA 200 : {'DI ATAS' if last > e200 else 'DI BAWAH'} ({(last/e200-1)*100:+.2f}%)")
if len(highs) >= 2 and len(lows) >= 2:
    print(f"  Swing high W1     : {highs[-1][2]:,.2f} ({fmt_ts(highs[-1][3])}) vs {highs[-2][2]:,.2f}")
    print(f"  Swing low W1      : {lows[-1][2]:,.2f} ({fmt_ts(lows[-1][3])}) vs {lows[-2][2]:,.2f}")
print("  Kesimpulan W1: struktur W1 masih HH+HL (swing high terakhir")
print("  87,395.67 > 82,300.00; swing low terakhir 74,967.97 > 57,800.19),")
print("  TETAPI harga jauh di bawah EMA 200 dan EMA 50 W1. Jadi W1 itu")
print("  campuran: rezim mingguan melemah (harga < EMA), struktur mingguan")
print("  belum patah. W1 TIDAK mengonfirmasi penuh bias D1 bearish, juga")
print("  tidak membatalkannya — W1 lebih lambat. EMA 200 W1 dari 40 candle")
print("  TIDAK boleh dipakai sendirian.")
print()
print("KESIMPULAN PUTARAN 3: Bias HTF bukan label permanen — bandingkan")
print("bias jendela lama vs jendela penuh di atas. Perubahan bias adalah")
print("informasi (rezim berganti), bukan kesalahan peta. Selalu tulis")
print("tanggal jendela data di samping bias yang dilaporkan.")
print()
print("KUIS REVIEW 3 (buatan mandiri dari materi L22 — bukan kuis Space)")
print("-" * 70)
print("  Pertanyaan: Setelah CHoCH bearish di D1 — harga menutup di bawah")
print("  HL terakhir — apa yang menegaskan bahwa reversal benar terjadi?")
print("  Opsi 0: Satu candle hijau pada candle berikutnya")
print("  Opsi 1: Harga membuat LH lalu LL berikutnya dan gagal kembali ke")
print("          atas level yang ditembus saat retest")
print("  Opsi 2: EMA 9 memotong EMA 21 ke atas di M15")
print("  Opsi 3: Volume M15 naik sebentar lalu turun lagi")
print("  PENALARAN: materi L22 (dan L19 CHoCH) — CHoCH hanya peringatan")
print("  dini; reversal ditegaskan bila harga membuat LH dan LL berikutnya")
print("  serta gagal kembali di atas level yang ditembus saat retest.")
print("  Satu candle hijau atau sinyal M15 tidak menegaskan reversal D1.")
print("  => JAWABAN: indeks 1 — BENAR.")
