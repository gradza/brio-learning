"""L14 Putaran 1 — Tiga peta timeframe BTC/USDT (paper, data nyata Binance).
Sumber data: ~/workspace/brio-belajar/trading-kripto/2026-11-21/data/*.json
(kline publik Binance, sudah diunduh; tidak ada unduhan ulang, tanpa API key).

CATATAN JUJUR: data M1 TIDAK diunduh (tidak ada file btcusdt_1m.json).
Untuk peta scalping M15/M5/M1, M5 dipakai sebagai timeframe terendah
pengganti M1. Rasio M15->M5 = 3x (di bawah ideal 4-6x) — ditulis apa adanya.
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
    """EMA rekursif, seed = close pertama. Jika jumlah candle < period,
    hasilnya pendekatan (dicatat di output)."""
    k = 2 / (period + 1)
    out = [closes[0]]
    for c in closes[1:]:
        out.append(c * k + out[-1] * (1 - k))
    return out

def swings(candles, n=3):
    """Pivot high/low (window n di kiri-kanan). Kembalikan list
    (index, 'H'/'L', harga)."""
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

def struktur_terakhir(candles):
    """Klasifikasi dua swing terakhir: HH/HL, LH/LL, atau campuran/choppy."""
    sw = swings(candles)
    highs = [s for s in sw if s[1] == "H"]
    lows = [s for s in sw if s[1] == "L"]
    if len(highs) < 2 or len(lows) < 2:
        return "data swing tidak cukup", sw[-4:] if sw else []
    h1, h2 = highs[-2], highs[-1]
    l1, l2 = lows[-2], lows[-1]
    hh = h2[2] > h1[2]; hl = l2[2] > l1[2]
    lh = h2[2] < h1[2]; ll = l2[2] < l1[2]
    if hh and hl:
        return "HH + HL (uptrend)", [h1, h2, l1, l2]
    if lh and ll:
        return "LH + LL (downtrend)", [h1, h2, l1, l2]
    return f"campuran/choppy (H: {'naik' if hh else 'turun'}, L: {'naik' if hl else 'turun'})", [h1, h2, l1, l2]

def analisis_tf(sym, tf):
    c = load(sym, tf)
    closes = [x[4] for x in c]
    last = closes[-1]
    e200 = ema(closes, 200)[-1]
    e50 = ema(closes, 50)[-1]
    e200_10lalu = ema(closes, 200)[-11]
    struktur, sw = struktur_terakhir(c)
    t_akhir = datetime.datetime.fromtimestamp(c[-1][0], WIB).strftime("%Y-%m-%d %H:%M WIB")
    if last > e200 and "uptrend" in struktur:
        bias = "BULLISH"
    elif last < e200 and "downtrend" in struktur:
        bias = "BEARISH"
    elif last > e200:
        bias = "NETRAL (harga di atas EMA200, struktur tidak bersih)"
    elif last < e200:
        bias = "NETRAL-BEARISH (harga di bawah EMA200, struktur tidak bersih)"
    else:
        bias = "NETRAL"
    return {
        "tf": tf, "n": len(c), "close": last, "ema200": e200, "ema50": e50,
        "ema200_slope": "naik" if e200 > e200_10lalu else "turun",
        "struktur": struktur, "swings": sw, "bias": bias,
        "waktu_terakhir": t_akhir,
        "ema200_approx": len(c) < 200,
    }

def cetak(a):
    print(f"--- {a['tf']} ({a['n']} candle, terakhir {a['waktu_terakhir']}) ---")
    print(f"  Close terakhir : {a['close']:,.2f}")
    print(f"  EMA 200        : {a['ema200']:,.2f} (kemiringan {a['ema200_slope']})"
          + ("  [APROKSIMASI: hanya %d candle < 200]" % a['n'] if a['ema200_approx'] else ""))
    print(f"  EMA 50         : {a['ema50']:,.2f}")
    print(f"  Posisi harga vs EMA200: {'DI ATAS' if a['close'] > a['ema200'] else 'DI BAWAH'} "
          f"({(a['close']/a['ema200']-1)*100:+.2f}%)")
    print(f"  Struktur       : {a['struktur']}")
    for s in a['swings']:
        print(f"    swing {'HIGH' if s[1]=='H' else 'LOW '} terakhir: {s[2]:,.2f}")
    print(f"  => BIAS {a['tf']}: {a['bias']}")

print("=" * 70)
print("L14 PUTARAN 1 — PETA TIMEFRAME BTC/USDT (paper trading, data nyata)")
print("Data: klines publik Binance, file lokal di data/. Tanpa M1 (lihat catatan).")
print("=" * 70)

tf_data = {}
for tf in ["1d", "4h", "1h", "15m", "5m"]:
    tf_data[tf] = analisis_tf("btcusdt", tf)
    cetak(tf_data[tf])
    print()

peta = [
    ("SCALPING (holding menit-1 jam)", [("15m", "BIAS"), ("5m", "STRUKTUR"), ("5m*", "ENTRY (pengganti M1)")]),
    ("DAY TRADING (holding intraday)", [("4h", "BIAS"), ("1h", "STRUKTUR"), ("15m", "ENTRY")]),
    ("SWING (holding hari-minggu)", [("1d", "BIAS"), ("4h", "STRUKTUR"), ("1h", "ENTRY")]),
]
print("=" * 70)
print("TIGA PETA TIMEFRAME")
print("=" * 70)
for nama, peran in peta:
    print(f"\n### {nama}")
    for tf, peran_tf in peran:
        key = tf.rstrip("*")
        a = tf_data[key]
        print(f"  {tf:4s} = {peran_tf:28s} -> bias {a['bias']} "
              f"(close {a['close']:,.2f} vs EMA200 {a['ema200']:,.2f}; {a['struktur']})")
    bias_peta = tf_data[peran[0][0].rstrip('*')]['bias']
    print(f"  => BIAS PETA ({nama.split(' ')[0]}): {bias_peta} "
          f"(ditentukan timeframe bias: {peran[0][0]})")

print()
print("=" * 70)
print("KESALARASAN ANTAR PETA")
print("=" * 70)
for nama, peran in peta:
    print(f"  {nama.split(' (')[0]:12s} bias TF tertinggi: {tf_data[peran[0][0].rstrip('*')]['bias']}")
print()
print("KESIMPULAN: Ketiga peta SELARAS dalam arah besar — semua timeframe")
print("bearish atau netral-bearish (harga di bawah EMA 200 di semua TF,")
print("struktur LH+LL di D1/H4/H1/M5). Perbedaan hanya derajat: M15")
print("choppy (swing low terakhir naik) sehingga biasnya netral-bearish,")
print("bukan bearish bersih. Tidak ada konflik arah antar peta; pantulan")
print("M15/M5 ke atas adalah pullback dalam downtrend, bukan sinyal long.")
print("Sesuai materi L14: entry hanya searah bias HTF; jangan pindah")
print("timeframe untuk membenarkan keinginan entry.")
print()
print("KUIS PUTARAN 1 — L14")
print("  Pertanyaan: Pasangan timeframe paling koheren untuk swing trading")
print("  beberapa hari adalah?")
print("  Opsi 0: W1 untuk bias, lalu M1 untuk entry tanpa perantara")
print("  Opsi 1: D1/H4/H1 dengan D1 sebagai bias dan H1 sebagai eksekusi")
print("  Opsi 2: Hanya memakai M1 untuk semua keputusan")
print("  Opsi 3: D1/M1 tanpa timeframe perantara")
print("  Jawaban: indeks 1 — BENAR. D1/H4/H1 rasio ~6x antar tingkat,")
print("  D1 bias, H4 struktur, H1 eksekusi. Opsi 0/3 melompat tanpa")
print("  perantara; opsi 2 memakai satu TF saja.")
