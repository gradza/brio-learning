"""L22 Putaran 1 — Bias HTF (D1) BTC, ETH, SOL: struktur pasar + EMA 200.
Sumber data: ~/workspace/brio-belajar/trading-kripto/2026-11-21/data/*_1d.json
(kline publik Binance, sudah diunduh; tanpa API key, tanpa order).

CATATAN JUJUR: file D1 hanya berisi 120 candle (< 200). EMA 200 dihitung
rekursif dengan seed = close pertama, jadi nilainya APROKSIMASI (belum
sepenuhnya konvergen). Bias tetap ditentukan dari kombinasi struktur +
posisi harga vs EMA 200, dan keterbatasan ini dicatat di output.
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

def fmt_ts(ts):
    return datetime.datetime.fromtimestamp(ts, WIB).strftime("%Y-%m-%d")

def analisis(sym):
    c = load(sym)
    closes = [x[4] for x in c]
    last = closes[-1]
    e200s = ema(closes, 200)
    e200 = e200s[-1]
    e200_20lalu = e200s[-21]
    sw = swings(c)
    highs = [s for s in sw if s[1] == "H"]
    lows = [s for s in sw if s[1] == "L"]
    h1, h2 = highs[-2], highs[-1]
    l1, l2 = lows[-2], lows[-1]
    hh, hl = h2[2] > h1[2], l2[2] > l1[2]
    lh, ll = h2[2] < h1[2], l2[2] < l1[2]
    if hh and hl:
        struktur = "HH + HL (uptrend)"
    elif lh and ll:
        struktur = "LH + LL (downtrend)"
    else:
        struktur = (f"campuran/choppy — swing high terakhir "
                    f"{'lebih tinggi' if hh else 'lebih rendah'}, "
                    f"swing low terakhir {'lebih tinggi' if hl else 'lebih rendah'}")
    di_atas = last > e200
    if "uptrend" in struktur and di_atas:
        bias = "BULLISH"
    elif "downtrend" in struktur and not di_atas:
        bias = "BEARISH"
    elif di_atas:
        bias = "NETRAL (harga di atas EMA200 tapi struktur tidak bersih)"
    else:
        bias = "NETRAL-BEARISH (harga di bawah EMA200, struktur tidak bersih)"
    print(f"=== {sym.upper()}/USDT — D1 ({len(c)} candle, "
          f"{fmt_ts(c[0][0])} s/d {fmt_ts(c[-1][0])}) ===")
    print(f"  Close terakhir : {last:,.2f} USD")
    print(f"  EMA 200 (D1)   : {e200:,.2f} — kemiringan "
          f"{'naik' if e200 > e200_20lalu else 'turun'} "
          f"[APROKSIMASI: hanya 120 candle < 200]")
    print(f"  Posisi harga   : {'DI ATAS' if di_atas else 'DI BAWAH'} EMA 200 "
          f"({(last/e200-1)*100:+.2f}%)")
    print(f"  Swing high terakhir  : {h2[2]:,.2f} ({fmt_ts(h2[3])}), "
          f"sebelumnya {h1[2]:,.2f} ({fmt_ts(h1[3])}) -> "
          f"{'HH' if hh else 'LH'}")
    print(f"  Swing low terakhir   : {l2[2]:,.2f} ({fmt_ts(l2[3])}), "
          f"sebelumnya {l1[2]:,.2f} ({fmt_ts(l1[3])}) -> "
          f"{'HL' if hl else 'LL'}")
    print(f"  Struktur D1    : {struktur}")
    print(f"  => BIAS HTF    : {bias}")
    if bias.startswith("BULLISH"):
        batal = (f"Penutupan D1 di bawah EMA 200 ({e200:,.2f}) DAN di bawah "
                 f"swing low terakhir {l2[2]:,.2f} (HL terakhir) — "
                 f"itu CHoCH bearish di D1, bias berubah netral/bearish.")
    elif bias.startswith("BEARISH"):
        batal = (f"Penutupan D1 di atas EMA 200 ({e200:,.2f}) DAN di atas "
                 f"swing high terakhir {h2[2]:,.2f} (LH terakhir) — "
                 f"itu BoS bullish di D1, bias berubah netral/bullish.")
    else:
        batal = (f"Penutupan D1 yang meyakinkan di sisi berlawanan EMA 200 "
                 f"({e200:,.2f}) disertai penembusan swing "
                 f"{'low ' + format(l2[2], ',.2f') if di_atas else 'high ' + format(h2[2], ',.2f')} "
                 f"terakhir — sampai itu terjadi, bias tetap netral, jangan memaksakan arah.")
    print(f"  SKENARIO PEMBATALAN: {batal}")
    print()
    return bias

print("=" * 70)
print("L22 PUTARAN 1 — BIAS HTF D1: STRUKTUR PASAR + EMA 200 (paper, data nyata)")
print("Data: klines publik Binance D1, file lokal di data/.")
print("=" * 70)
print()
hasil = {}
for s in ["btcusdt", "ethusdt", "solusdt"]:
    hasil[s] = analisis(s)

print("=" * 70)
print("RINGKASAN BIAS HTF")
print("=" * 70)
for s, b in hasil.items():
    print(f"  {s.upper():8s}: {b}")
print()
print("KUIS PUTARAN 1 — L22")
print("  Pertanyaan: Bias long HTF paling kuat ketika kondisi apa terpenuhi?")
print("  Opsi 0: Harga D1 membuat HH/HL dan berada di atas EMA 200")
print("  Opsi 1: Harga di bawah EMA 200 tetapi M15 sedang naik")
print("  Opsi 2: Struktur turun tetapi ada satu candle hijau")
print("  Opsi 3: EMA 200 datar dan harga bergerak sideways")
print("  Jawaban: indeks 0 — BENAR. Struktur HH/HL + harga di atas EMA 200")
print("  adalah definisi bias long HTF terkuat menurut materi L22.")
print("  Opsi 1 melawan rezim besar, opsi 2 satu candle bukan struktur,")
print("  opsi 3 tidak memberi arah.")
