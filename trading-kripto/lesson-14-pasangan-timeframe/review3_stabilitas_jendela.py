"""L14 Putaran 3 (REVIEW mandiri) — Uji stabilitas peta pada jendela waktu lama.
Variasi dari putaran 1 & 2: putaran 1 memakai seluruh data (s/d 21 Nov
10:15 WIB), putaran 2 menguji rasio + W1. Putaran 3 ini memotong SEMUA
data di 2026-11-21 02:00 WIB (menghilangkan ~8 jam terakhir) lalu
menghitung ulang bias tiap timeframe dan ketiga peta — untuk menguji
apakah peta/bias stabil atau hanya artefak jam-jam terakhir. (Cutoff
dipilih 21 Nov 02:00 WIB karena data M5 baru mulai 20 Nov 17:40 WIB;
cutoff lebih awal membuat M5 kosong.)

CATATAN: latihan & kuis review resmi Space TIDAK tersedia di sesi ini
karena generateReviewRound tidak bisa dipanggil dari subagent (namespace
artifact di sini hanya restore/share/unshare; app.db dilarang disentuh
oleh AGENTS.md Space). Latihan ini dibuat mandiri dari materi L14;
koordinator perlu memanggil generateReviewRound di Space untuk
latihan/kuis resmi dan menandai review ini.
Sumber data: data/*.json (klines publik Binance, sudah diunduh).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))
CUTOFF = datetime.datetime(2026, 11, 21, 2, 0, tzinfo=WIB).timestamp()

def load(sym, tf):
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
            res.append((i, "H", h))
        if all(l <= candles[j][3] for j in range(i - n, i + n + 1) if j != i) and \
           any(l < candles[j][3] for j in range(i - n, i + n + 1) if j != i):
            res.append((i, "L", l))
    return res

def bias_tf(c):
    closes = [x[4] for x in c]
    last = closes[-1]
    e200 = ema(closes, 200)[-1]
    sw = swings(c)
    highs = [s for s in sw if s[1] == "H"]; lows = [s for s in sw if s[1] == "L"]
    if len(highs) >= 2 and len(lows) >= 2:
        up = highs[-1][2] > highs[-2][2] and lows[-1][2] > lows[-2][2]
        down = highs[-1][2] < highs[-2][2] and lows[-1][2] < lows[-2][2]
        struktur = "HH+HL (uptrend)" if up else ("LH+LL (downtrend)" if down else "campuran/choppy")
    else:
        struktur = "swing tidak cukup"
    if last > e200 and "uptrend" in struktur: b = "BULLISH"
    elif last < e200 and "downtrend" in struktur: b = "BEARISH"
    elif last > e200: b = "NETRAL"
    else: b = "NETRAL-BEARISH"
    return last, e200, struktur, b

print("=" * 70)
print("L14 PUTARAN 3 — STABILITAS PETA: DATA DIPOTONG DI 2026-11-21 02:00 WIB")
print("(putaran 1 memakai data penuh s/d 21 Nov 10:15; di sini ~8 jam terakhir dibuang)")
print("=" * 70)
print()
HASIL_R1 = {"1d": "BEARISH", "4h": "BEARISH", "1h": "BEARISH",
            "15m": "NETRAL-BEARISH", "5m": "BEARISH"}
for tf in ["1d", "4h", "1h", "15m", "5m"]:
    c_full = load("btcusdt", tf)
    c = [x for x in c_full if x[0] < CUTOFF]
    last, e200, struktur, b = bias_tf(c)
    t = datetime.datetime.fromtimestamp(c[-1][0], WIB).strftime("%Y-%m-%d %H:%M WIB")
    sama = "SAMA" if b == HASIL_R1[tf] else "BERUBAH"
    print(f"  {tf:4s} ({len(c)} candle, terakhir {t})")
    print(f"      close {last:,.2f} vs EMA200 {e200:,.2f} | {struktur} | bias {b}")
    print(f"      vs putaran 1 ({HASIL_R1[tf]}): {sama}")
print()
print("KESIMPULAN STABILITAS:")
print("  Bias tiap timeframe pada jendela lama dibandingkan dengan putaran 1")
print("  (lihat penanda SAMA/BERUBAH di atas). Jika mayoritas SAMA, peta")
print("  putaran 1 bukan artefak jam-jam terakhir — bias bearish sudah")
print("  terbentuk sebelum 21 Nov 02:00. Jika ada yang BERUBAH, perubahan itu")
print("  justru informasi: bias TF rendah bergerak lebih cepat daripada")
print("  bias HTF, sesuai sifat timeframe dalam materi.")
print()
print("KUIS REVIEW 3 (buatan mandiri dari materi L14 — bukan kuis Space)")
print("-" * 70)
print("  Pertanyaan: Bias D1 naik, tetapi H1 turun tajam. Interpretasi")
print("  yang benar menurut materi adalah?")
print("  Opsi 0: Otomatis sinyal short — H1 selalu menang atas D1")
print("  Opsi 1: Bisa jadi pullback dalam tren naik; tulis peran tiap TF")
print("          dan tunggu struktur H4 selaras sebelum menilai")
print("  Opsi 2: Abaikan D1 sepenuhnya, ikuti H1 saja")
print("  Opsi 3: Langsung beli karena H1 sudah murah")
print("  PENALARAN: materi L14 menegaskan 'jika bias D1 naik tetapi H1")
print("  turun tajam, itu bukan otomatis sinyal short; itu bisa berarti")
print("  pullback' dan 'tulis peran tiap timeframe sebelum trading agar")
print("  tidak berpindah timeframe hanya untuk membenarkan keinginan")
print("  entry'. Opsi 0/2/3 melanggar prinsip itu.")
print("  => JAWABAN: indeks 1 — BENAR.")
