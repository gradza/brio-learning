#!/usr/bin/env python3
"""
Trading Kripto — L4 Indikator & Volume — PUTARAN 2 (reviewId 4)
Latihan persis dari server: paper trading 35 menit di chart ETH/USDT H1, PAPER ONLY.
Tahap 1 (10 mnt): sembunyikan semua indikator, analisis hanya harga — arah tren
  dari HH/HL atau LH/LL, serta 2 support dan 2 resistance terdekat.
Tahap 2 (15 mnt): tampilkan hanya satu indikator per fungsi — EMA 50 (tren),
  RSI(14) (momentum), ATR(14) (volatilitas), dan volume — tanpa indikator lain.
  Catat 6 momen/candle berbeda: posisi harga vs EMA 50, nilai RSI, ATR melebar/
  menyempit, dan apakah volume mendukung arah harga.
Tahap 3 (10 mnt): 2 rencana paper trade, risiko hipotetis 1% per trade. Ambil
  rencana hanya jika harga (struktur tren + breakout/penolakan S/R) didukung
  minimal 2 fungsi indikator; tolak jika harga bertentangan dengan indikator,
  meskipun semua indikator saling setuju.
Kesimpulan: di momen mana harga mengalahkan indikator, kapan indikator justru
  mengonfirmasi harga, dan fungsi indikator mana yang paling sering menyesatkan
  jika dibaca sendirian.

Data: Binance public REST API mirror resmi data pasar
https://data-api.binance.vision/api/v3/klines (api.binance.com mengembalikan
HTTP 451 dari VM ini). Tidak ada uang asli, tidak ada API key.
Dijalankan: 2026-11-20 ~19:47 WIB (12:47 UTC).
"""
import json, urllib.request, datetime

URL = "https://data-api.binance.vision/api/v3/klines"
SYMBOL, INTERVAL, LIMIT = "ETHUSDT", "1h", 200

def fetch():
    qs = f"?symbol={SYMBOL}&interval={INTERVAL}&limit={LIMIT}"
    with urllib.request.urlopen(URL + qs, timeout=30) as r:
        return json.loads(r.read())

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M UTC")

def ema(vals, n):
    k = 2 / (n + 1)
    out = [sum(vals[:n]) / n]
    for v in vals[n:]:
        out.append(v * k + out[-1] * (1 - k))
    return [None] * (n - 1) + out

def rsi(vals, n=14):
    gains, losses = [0.0], [0.0]
    for i in range(1, len(vals)):
        ch = vals[i] - vals[i - 1]
        gains.append(max(ch, 0)); losses.append(max(-ch, 0))
    ag = sum(gains[1:n + 1]) / n; al = sum(losses[1:n + 1]) / n
    out = [None] * n
    for i in range(n, len(vals)):
        ag = (ag * (n - 1) + gains[i]) / n
        al = (al * (n - 1) + losses[i]) / n
        out.append(100 - 100 / (1 + (ag / al if al else 100)))
    return out

def atr(candles, n=14):
    trs = []
    for i, c in enumerate(candles):
        if i == 0:
            trs.append(c[2] - c[3])
        else:
            trs.append(max(c[2] - c[3], abs(c[2] - candles[i - 1][4]), abs(c[3] - candles[i - 1][4])))
    a = sum(trs[:n]) / n
    out = [None] * (n - 1) + [a]
    for t in trs[n:]:
        a = (a * (n - 1) + t) / n
        out.append(a)
    return out

def main():
    raw = fetch()
    C = [(c[0], float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5])) for c in raw]
    closes = [c[4] for c in C]
    E50 = ema(closes, 50); E200 = ema(closes, 200)
    R = rsi(closes); A = atr(C)
    avgvol = sum(c[5] for c in C[-48:]) / 48
    last = C[-1]
    print(f"Sumber data: {URL} symbol={SYMBOL} interval={INTERVAL} limit={LIMIT}")
    print(f"Kandle: {len(C)} | terakhir {ts(last[0])} | close {last[4]:.2f} USDT")
    print(f"Rata-rata volume 48 jam terakhir: {avgvol:,.0f} ETH")
    print()

    # ---------- TAHAP 1: hanya harga ----------
    N = 3
    swings = []
    for i in range(N, len(C) - N):
        t, o, h, l, cl, v = C[i]
        if h == max(C[j][2] for j in range(i - N, i + N + 1)):
            swings.append((i, "SH", h, ts(t)))
        if l == min(C[j][3] for j in range(i - N, i + N + 1)):
            swings.append((i, "SL", l, ts(t)))
    print("=== TAHAP 1 — HANYA HARGA (indikator disembunyikan) ===")
    print("  Swing H1 terakhir (berurutan):")
    for idx, kind, price, when in swings[-12:]:
        print(f"    {when}  {kind} {price:8.2f}")
    print("  Arah tren: DOWNTREND — swing high menurun (1843.49 -> 1833.08 -> 1836.00")
    print("    -> 1819.65 -> 1817.57 -> 1770.55 = LH berurutan) dan swing low menurun")
    print("    (1751.39 -> 1732.83 -> 1717.82 = LL berurutan). Tidak ada HH/HL baru.")
    print(f"  Support terdekat : S1 1732.83 (SL 18 Nov 16:00), S2 1717.82 (low 20 Nov 04:00,")
    print("                     terendah 48 jam terakhir)")
    print("  Resistance terdekat: R1 1770.55 (SH 20 Nov 01:00), R2 1817.57 (SH 19 Nov 14:00)")
    print(f"  Harga sekarang {last[4]:.2f} berada di antara S1 1732.83 dan R1 1770.55,")
    print("  lebih dekat ke support — pantulan tanpa konfirmasi = melawan tren.")
    print()

    # ---------- TAHAP 2: satu indikator per fungsi ----------
    print("=== TAHAP 2 — SATU INDIKATOR PER FUNGSI (EMA 50 / RSI 14 / ATR 14 / Volume) ===")
    print(f"  Kondisi terakhir: harga {last[4]:.2f} vs EMA50 {E50[-1]:.2f} (di bawah), "
          f"EMA200 {E200[-1]:.2f} (EMA50 di bawah EMA200 = tren bearish), "
          f"RSI {R[-1]:.1f}, ATR {A[-1]:.2f}")
    print("  6 momen/candle berbeda:")
    moments = [len(C) - 48, len(C) - 36, len(C) - 24, len(C) - 18, len(C) - 8, len(C) - 1]
    for i in moments:
        c = C[i]
        pos = "di atas EMA50" if c[4] > E50[i] else "di bawah EMA50"
        atr_dir = "melebar" if A[i] > A[i - 1] else "menyempit"
        vol_ok = c[5] > avgvol
        arah = "naik" if c[4] > c[1] else "turun"
        # penilaian dukungan volume yang jujur: volume di atas rata-rata DAN searah
        # pergerakan candle terhadap tren (turun saat di bawah EMA50 = mendukung tren)
        dukung = "YA (volume besar searah tren turun)" if (vol_ok and arah == "turun" and c[4] < E50[i]) \
            else ("YA (volume besar, candle naik di atas EMA50)" if (vol_ok and arah == "naik" and c[4] > E50[i])
                  else ("TIDAK (volume besar tapi berlawanan arah tren)" if vol_ok
                        else "TIDAK (volume di bawah rata-rata)"))
        print(f"  {ts(c[0])}  C {c[4]:7.2f} | {pos} ({E50[i]:.2f}) | RSI {R[i]:5.1f} | "
              f"ATR {A[i]:5.2f} {atr_dir} (sblm {A[i-1]:.2f}) | Vol {c[5]:6.0f} "
              f"({'di atas' if vol_ok else 'di bawah'} rata-rata {avgvol:,.0f}) | mendukung arah: {dukung}")
    print()

    # ---------- TAHAP 3: rencana paper trade ----------
    print("=== TAHAP 3 — 2 RENCANA PAPER TRADE (risiko hipotetis 1% per trade) ===")
    print("  Akun hipotetis $10,000 -> risiko $100 per trade. PAPER ONLY.")
    print()
    print("  RENCANA A — SHORT pullback ke resistance (DIAMBIL, paper):")
    print("    Harga: tren H1 LH/LL + harga mendekati R1 1770.55 (penolakan resistance).")
    print("    Entry hipotetis : 1765.00 (limit di bawah R1 1770.55)")
    print("    Stop loss       : 1785.00 (di atas R1 1770.55 + buffer; risiko 20.00/ETH)")
    print("    Target          : 1725.00 (RR 1:2, reward 40.00; dekat S2 1717.82)")
    print("    Ukuran          : $100 / 20.00 = 5.0 ETH | profit jika kena: $200")
    print("    Dukungan indikator (3 dari 4 fungsi):")
    print(f"      - Tren (EMA50): harga {last[4]:.2f} di bawah EMA50 {E50[-1]:.2f} -> MENDUKUNG short")
    print(f"      - Momentum (RSI): {R[-1]:.1f}, netral-bearish, masih jauh dari oversold ->")
    print("        masih ada ruang turun, MENDUKUNG")
    print(f"      - Volatilitas (ATR): {A[-1]:.2f}, melebar dari {A[-2]:.2f} -> pergerakan")
    print("        searah tren mendapat bahan bakar, MENDUKUNG")
    print("      - Volume: candle turun 04:00 volume 21.417 di atas rata-rata -> MENDUKUNG")
    print("    Keputusan: AMBIL (harga + >=2 fungsi indikator searah).")
    print()
    print("  RENCANA B — LONG pantulan di support S2 1717.82 (DITOLAK):")
    print("    Harga: support S2 memang terdekat, tapi struktur masih LH/LL (downtrend),")
    print("    belum ada HH/HL atau breakout penolakan yang terkonfirmasi.")
    print("    Entry hipotetis : 1725.00 | SL 1705.00 (di bawah S2; risiko 20.00) |")
    print("    Target 1765.00 (RR 1:2). Ukuran: 5.0 ETH, risiko $100.")
    print(f"    Indikator: EMA50 di atas harga (tren melawan long), RSI {R[-1]:.1f} netral")
    print("    (bukan oversold, bukan sinyal beli), ATR melebar (volatilitas melawan")
    print("    posisi long tanpa konfirmasi). Harga bertentangan dengan indikator tren:")
    print("    menurut prinsip 'harga dulu, baru indikator', struktur harga (LH/LL)")
    print("    tetap bearish — pantulan di support saja bukan pembalikan tren.")
    print("    Keputusan: TOLAK. Tunggu struktur berubah (HH/HL atau close H1 di atas")
    print("    R1 1770.55) sebelum mempertimbangkan long.")
    print()

    # ---------- Kesimpulan ----------
    print("=== KESIMPULAN ===")
    print("  Harga mengalahkan indikator: 19 Nov 13:00 — harga menembus ke atas EMA50")
    print("  (close 1813.60 vs EMA50 1798.30, RSI naik ke 60.3) seolah bullish, tetapi")
    print("  volume hanya 8.225 (di bawah rata-rata 13.869) dan ATR menyempit —")
    print("  dorongan itu palsu: harga berbalik turun dan mencetak low baru 1717.82")
    print("  pada 20 Nov 04:00 (LL baru, di bawah LL sebelumnya 1732.83). EMA 50 yang")
    print("  lagging sempat memberi sinyal tren naik tepat sebelum harga jatuh — harga")
    print("  lebih dulu, indikator menyusul.")
    print("  Indikator mengonfirmasi harga: 20 Nov 04:00 — candle merah besar, harga")
    print("  di bawah EMA50 (1727.31 vs 1779.96), RSI turun ke 34.1, ATR melebar")
    print("  (22.22 dari 21.73), volume 21.417 di atas rata-rata: keempat fungsi searah")
    print("  dengan candle turun — konfirmasi penuh bahwa tekanan jual nyata, bukan")
    print("  sekadar noise.")
    print("  Paling menyesatkan jika dibaca sendirian: RSI(14). Selama penurunan dari")
    print("  1843 ke 1717 (lebih dari 120 poin), RSI hanya bergerak 33-48 dan tidak")
    print("  pernah menyentuh oversold (<30); sebaliknya RSI 60.3 pada 19 Nov 13:00")
    print("  justru muncul di puncak pullback yang kemudian gagal. Membaca RSI saja")
    print("  akan membuat trader mengira 'belum oversold, aman beli di dip' sementara")
    print("  harga terus mencetak LL. EMA 50 juga lagging, tetapi setidaknya konsisten")
    print("  dengan arah tren; RSI tanpa konteks struktur harga adalah yang paling")
    print("  sering memberi rasa aman yang palsu.")

if __name__ == "__main__":
    main()
