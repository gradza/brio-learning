"""L22 Putaran 2 (REVIEW mandiri) — Bias HTF di H4 vs D1 untuk BTC, ETH, SOL.
Variasi dari putaran 1: putaran 1 memakai D1 sebagai HTF. Putaran 2 ini
memakai H4 sebagai HTF (200 candle penuh, EMA 200 tidak aproksimasi)
dan membandingkan bias H4 dengan bias D1 putaran 1: apakah keduanya
selaras atau bertentangan?

CATATAN: latihan & kuis review resmi Space TIDAK tersedia di sesi ini
karena generateReviewRound tidak bisa dipanggil dari subagent (namespace
artifact di sini hanya restore/share/unshare; app.db dilarang disentuh
oleh AGENTS.md Space). Latihan ini dibuat mandiri dari materi L22;
koordinator perlu memanggil generateReviewRound di Space untuk
latihan/kuis resmi dan menandai review ini.
Sumber data: data/*_4h.json (klines publik Binance, sudah diunduh).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))

def load(sym, tf="4h"):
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

def fmt_ts(ts):
    return datetime.datetime.fromtimestamp(ts, WIB).strftime("%Y-%m-%d %H:%M")

BIAS_D1_R1 = {"btcusdt": "BEARISH", "ethusdt": "NETRAL-BEARISH", "solusdt": "BEARISH"}

print("=" * 70)
print("L22 PUTARAN 2 — BIAS HTF DI H4 (200 candle, EMA 200 penuh) vs D1")
print("=" * 70)
print()
for sym in ["btcusdt", "ethusdt", "solusdt"]:
    c = load(sym)
    closes = [x[4] for x in c]
    last = closes[-1]
    e200 = ema(closes, 200)[-1]
    sw = swings(c)
    highs = [s for s in sw if s[1] == "H"]; lows = [s for s in sw if s[1] == "L"]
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
    d1 = BIAS_D1_R1[sym]
    def arah(b):
        if b.startswith("BEARISH") or b.startswith("NETRAL-BEARISH"): return "bearish"
        if b.startswith("BULLISH"): return "bullish"
        return "netral"
    selaras = "SELARAS (sama-sama condong bearish)" if arah(bias) == arah(d1) else "BERTENTANGAN"
    print(f"=== {sym.upper()}/USDT — H4 ({len(c)} candle, terakhir {fmt_ts(c[-1][0])} WIB) ===")
    print(f"  Close terakhir : {last:,.2f} USD")
    print(f"  EMA 200 (H4)   : {e200:,.2f} (penuh 200 candle, bukan aproksimasi)")
    print(f"  Posisi harga   : {'DI ATAS' if di_atas else 'DI BAWAH'} EMA 200 ({(last/e200-1)*100:+.2f}%)")
    print(f"  Swing high     : {h2[2]:,.2f} ({fmt_ts(h2[3])}) vs {h1[2]:,.2f} -> {'HH' if hh else 'LH'}")
    print(f"  Swing low      : {l2[2]:,.2f} ({fmt_ts(l2[3])}) vs {l1[2]:,.2f} -> {'HL' if hl else 'LL'}")
    print(f"  Struktur H4    : {struktur}")
    print(f"  => BIAS H4     : {bias}")
    print(f"  vs BIAS D1 putaran 1: {d1}  => {selaras}")
    if bias.startswith("BEARISH") or bias.startswith("NETRAL"):
        print(f"  PEMBATALAN H4: penutupan H4 di atas EMA 200 ({e200:,.2f}) dan di atas "
              f"swing high {h2[2]:,.2f} (LH terakhir) = BoS bullish H4.")
    else:
        print(f"  PEMBATALAN H4: penutupan H4 di bawah EMA 200 ({e200:,.2f}) dan di bawah "
              f"swing low {l2[2]:,.2f} (HL terakhir) = CHoCH bearish H4.")
    print()
print("KESIMPULAN: Bias H4 dibandingkan langsung dengan bias D1 putaran 1.")
print("Jika selaras, filter arah makin kuat (dua HTF sepakat). Jika")
print("bertentangan, ikuti D1 sebagai HTF yang lebih tinggi dan perlakukan")
print("H4 sebagai peringatan dini, bukan pembatalan D1.")
print()
print("KUIS REVIEW 2 (buatan mandiri dari materi L22 — bukan kuis Space)")
print("-" * 70)
print("  Pertanyaan: Struktur D1 membuat HH/HL, tetapi harga masih di")
print("  bawah EMA 200. Bagaimana bias HTF-nya?")
print("  Opsi 0: Bullish penuh — struktur saja sudah cukup")
print("  Opsi 1: Campuran — tunggu konfirmasi atau kurangi ukuran posisi")
print("          paper trading")
print("  Opsi 2: Bearish penuh — EMA 200 saja yang menentukan")
print("  Opsi 3: Abaikan EMA 200, pakai M15 saja untuk bias")
print("  PENALARAN: materi L22 — 'saat keduanya bertentangan, misalnya")
print("  struktur D1 naik tetapi harga masih di bawah EMA 200, biasnya")
print("  campuran dan lebih aman untuk menunggu konfirmasi atau mengurangi")
print("  ukuran posisi'. Opsi 0 mengabaikan rezim, opsi 2 mengabaikan")
print("  struktur, opsi 3 memakai TF rendah sebagai bias.")
print("  => JAWABAN: indeks 1 — BENAR.")
