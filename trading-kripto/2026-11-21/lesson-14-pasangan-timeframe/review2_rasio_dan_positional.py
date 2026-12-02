"""L14 Putaran 2 (REVIEW mandiri) — Uji koherensi rasio + peta positional W1/D1/H4.
Variasi dari putaran 1: putaran 1 memetakan 3 peta standar dari data penuh.
Putaran 2 ini (a) menghitung rasio antar-timeframe tiap peta dan menilai
aturan 4-6x, (b) menambah peta ke-4 positional W1/D1/H4 dan memeriksa
apakah W1 mengubah bias swing D1.

CATATAN: latihan & kuis review resmi Space TIDAK tersedia di sesi ini
karena generateReviewRound tidak bisa dipanggil dari subagent (namespace
artifact di sini hanya restore/share/unshare; app.db dilarang disentuh
oleh AGENTS.md Space). Latihan ini dibuat mandiri dari materi L14 agar
putaran tetap dikerjakan sebagai file nyata; koordinator perlu memanggil
generateReviewRound di Space untuk latihan/kuis resmi dan menandai
review ini.
Sumber data: data/*.json (klines publik Binance, sudah diunduh).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))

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
    return last, e200, struktur, b, len(c) < 200

TF_MENIT = {"1w": 10080, "1d": 1440, "4h": 240, "1h": 60, "15m": 15, "5m": 5, "1m": 1}

print("=" * 70)
print("L14 PUTARAN 2 — UJI RASIO KOHERENSI + PETA POSITIONAL W1/D1/H4")
print("=" * 70)
print()
print("A. RASIO ANTAR-TIMEFRAME TIAP PETA (aturan materi: ideal 4-6x)")
print("-" * 70)
peta = {
    "Scalping  M15/M5/M1": ["15m", "5m", "1m"],
    "Day       H4/H1/M15": ["4h", "1h", "15m"],
    "Swing     D1/H4/H1 ": ["1d", "4h", "1h"],
    "Positional W1/D1/H4": ["1w", "1d", "4h"],
}
for nama, tfs in peta.items():
    rasio = []
    for a, b in zip(tfs, tfs[1:]):
        r = TF_MENIT[a] / TF_MENIT[b]
        rasio.append(f"{a}->{b} = {r:g}x")
    ok = all(4 <= TF_MENIT[a] / TF_MENIT[b] <= 6 for a, b in zip(tfs, tfs[1:]))
    print(f"  {nama}: {', '.join(rasio)}  => {'KOHEREN (4-6x)' if ok else 'TIDAK IDEAL'}")
print()
print("  Catatan: M1 tidak ada datanya, jadi rasio M15->M5 = 3x (di bawah")
print("  ideal 4-6x) dan M5->M1 tidak bisa dihitung. Peta scalping tetap")
print("  dipakai dengan M5 sebagai TF terendah (lihat putaran 1).")
print("  W1->D1 = 7x, sedikit di atas 6x — masih dapat diterima untuk")
print("  positional karena W1 hanya dipakai sebagai bias mingguan.")
print()
print("B. PETA POSITIONAL BARU — W1/D1/H4 (BTC/USDT)")
print("-" * 70)
for tf, peran in [("1w", "BIAS"), ("1d", "STRUKTUR"), ("4h", "ENTRY")]:
    c = load("btcusdt", tf)
    last, e200, struktur, b, approx = bias_tf(c)
    t = datetime.datetime.fromtimestamp(c[-1][0], WIB).strftime("%Y-%m-%d %H:%M WIB")
    print(f"  {tf:3s} = {peran:9s} close {last:,.2f} | EMA200 {e200:,.2f} "
          f"({'DI BAWAH' if last < e200 else 'DI ATAS'}) | {struktur} | bias {b}"
          + ("  [EMA200 APROKSIMASI: %d candle]" % len(c) if approx else ""))
    print(f"      data terakhir: {t}, {len(c)} candle")
print()
print("  Perbandingan dengan putaran 1:")
print("  - Bias W1: NETRAL-BEARISH — harga jauh di bawah EMA 200 W1, TETAPI")
print("    struktur W1 masih HH+HL (swing high/low terakhir masih lebih")
print("    tinggi). Artinya rezim mingguan melemah (harga < EMA 200) namun")
print("    struktur mingguan belum patah ke LH+LL.")
print("  - Bias D1 putaran 1: BEARISH (LH+LL + harga < EMA 200). W1 TIDAK")
print("    membatalkan bias swing D1; W1 hanya lebih lambat — strukturnya")
print("    belum mengonfirmasi downtrend mingguan. Jika W1 kemudian membuat")
print("    LH+LL, konfirmasi bearish makin kuat; jika W1 kembali di atas")
print("    EMA 200 dengan HH+HL, barulah bias besar dipertanyakan.")
print("  - Pelajaran: TF yang lebih tinggi bergerak lebih lambat; jangan")
print("    memaksakan keselarasan penuh antar semua TF.")
print()
print("C. KUIS REVIEW 2 (buatan mandiri dari materi L14 — bukan kuis Space)")
print("-" * 70)
print("  Pertanyaan: Peta D1/H1/M15 dipakai untuk swing tanpa H4. Apa")
print("  masalah utamanya menurut materi?")
print("  Opsi 0: Tidak ada masalah, semua timeframe sama saja")
print("  Opsi 1: Rasio D1->H1 = 24x, H1 menampilkan banyak noise yang tidak")
print("          terlihat di D1 — perlu H4 sebagai jembatan")
print("  Opsi 2: M15 terlalu tinggi untuk dipakai di swing trading")
print("  Opsi 3: D1 terlalu rendah untuk menentukan bias")
print("  PENALARAN: materi L14 menulis persis contoh ini — jarak D1 ke H1")
print("  adalah 24x sehingga H1 penuh noise yang tak terlihat di D1, dan")
print("  menyarankan menambah H4 sebagai jembatan. Opsi 0 salah karena")
print("  rasio penting; opsi 2 salah karena M15 memang TF entry swing;")
print("  opsi 3 salah karena D1-lah TF bias swing.")
print("  => JAWABAN: indeks 1 — BENAR.")
