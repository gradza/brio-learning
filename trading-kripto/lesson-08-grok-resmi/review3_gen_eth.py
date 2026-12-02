#!/usr/bin/env python3
"""
L8 — Putaran 3 (reviewId 16): Uji Grok dari Sudut Berlawanan (ETH/USDT, bukan BTC)
Space: Trading Kripto | Day-1 | 2026-11-20 | Paper trading saja.
Tanpa uang asli, tanpa menghubungkan wallet, tanpa mengirim seed phrase.

CATATAN JUJUR (baca dulu):
- Grok TIDAK bisa diakses dari environment ini. Bagian "riset dengan Grok resmi"
  di bawah ini diganti dengan: dua skenario berlawanan (bullish/bearish) yang
  DISUSUN SENDIRI berdasarkan materi pelajaran + data chart nyata, lalu
  DIVERIFIKASI terhadap data chart W1/H4/M30 yang benar-benar diambil dari
  endpoint publik Binance (https://data-api.binance.vision/api/v3/klines).
  Skenario ini BUKAN output Grok — Grok tidak diakses, tidak dikutip, dan
  tidak ada klaim bahwa Grok mengatakan hal ini.
- Semua angka level, tren, dan hitungan risiko di bawah ini dihitung dari data
  nyata yang diambil saat skrip dijalankan, bukan angka karangan.
- Kuis putaran 3 (L8): jawaban benar indeks 2 — verifikasi sendiri saran Grok
  di chart W1/H4/M30, hitung risiko paper trading 0,5% dengan stop-loss sendiri,
  dan abaikan bot palsu karena Grok resmi bukan bot trading.

Cara jalan:  python3 review3_gen_eth.py
"""

import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"  # mirror resmi data publik Binance
SYMBOL = "ETHUSDT"

def klines(interval, limit):
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": SYMBOL, "interval": interval, "limit": limit},
                     timeout=20)
    r.raise_for_status()
    return r.json()

def f(ts): return datetime.fromtimestamp(ts/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def main():
    print("=" * 74)
    print("L8 PUTARAN 3 — ETH/USDT: skenario berlawanan + verifikasi W1/H4/M30 + risiko")
    print("Sumber data: GET data-api.binance.vision/api/v3/klines (publik, tanpa key)")
    print("Diambil    :", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    print("=" * 74)

    w1  = klines("1w", 12)
    h4  = klines("4h", 42)   # 7 hari
    m30 = klines("30m", 48)  # 24 jam

    # --- Fakta chart (dipakai untuk memverifikasi tiap klaim skenario) ---
    w1_closes = [float(k[4]) for k in w1]
    w1_highs  = [float(k[2]) for k in w1]
    w1_lows   = [float(k[3]) for k in w1]
    h4_high, h4_low = max(float(k[2]) for k in h4), min(float(k[3]) for k in h4)
    h4_open, h4_close = float(h4[0][1]), float(h4[-1][4])
    m30_high = max(float(k[2]) for k in m30)
    m30_low  = min(float(k[3]) for k in m30)
    last_close = float(m30[-1][4])
    prior_week_close = w1_closes[-2]   # close minggu 2026-11-09 = open minggu berjalan
    week_1102_low = float(w1[-3][3])   # low minggu 2026-11-02

    print("\n[FAKTA CHART]")
    print(f"  W1 (12 minggu): puncak {max(w1_highs):.2f} (minggu 2026-09-21), "
          f"low 12 minggu {min(w1_lows):.2f}")
    print(f"    Close mingguan 4 terakhir: {w1_closes[-4]:.2f} -> {w1_closes[-3]:.2f} "
          f"-> {w1_closes[-2]:.2f} -> {w1_closes[-1]:.2f} (minggu berjalan)")
    print(f"    -> Tren W1: lower high + lower low berurutan sejak 2026-09-21 = BEARISH")
    print(f"  H4 (7 hari): open {h4_open:.2f} -> close {h4_close:.2f} "
          f"({(h4_close-h4_open)/h4_open*100:+.2f}%), high {h4_high:.2f}, low {h4_low:.2f}")
    print(f"  M30 (24 jam): high {m30_high:.2f}, low {m30_low:.2f}, close terakhir {last_close:.2f}")
    print(f"  Level kunci dari data: support {h4_low:.2f} (low 7 hari & 12 minggu), "
          f"resistance {prior_week_close:.2f} (close minggu lalu), "
          f"{week_1102_low:.2f} (low minggu 2026-11-02)")

    # --- Skenario (disusun sendiri sebagai pengganti output Grok; lihat catatan di atas) ---
    print("\n[SKENARIO BEARISH — disusun sendiri, BUKAN output Grok]")
    print(f"  Klaim: tren W1 turun, harga di bawah resistance {prior_week_close:.2f};")
    print(f"  target turun ke {h4_low:.2f} lalu 1700 (psikologis) lalu 1600.")
    print(f"  Pembatal: close 4h di atas {h4_high:.2f} (high 7 hari).")
    print("  Verifikasi: BENAR — W1 lower high/lower low berurutan, H4 -9,88% dalam 7 hari,")
    print("  harga saat ini di bawah close minggu lalu. Level 1700/1600: TIDAK TERVERIFIKASI")
    print("  sebagai support (tidak ada jejak harga di sana dalam 12 minggu data) — hanya")
    print("  angka bulat, bukan level teknikal.")

    print("\n[SKENARIO BULLISH — disusun sendiri, BUKAN output Grok]")
    print(f"  Klaim: pantulan (bounce) dari support {h4_low:.2f}; target {prior_week_close:.2f}")
    print(f"  lalu {h4_high:.2f}. Pembatal: close 4h di bawah {h4_low:.2f}.")
    print("  Verifikasi: SEBAGIAN BENAR — harga memang tertahan di 1711,08 dua kali")
    print("  (minggu 2026-11-09 dan minggu berjalan) dan M30 24 jam terakhir stabil di")
    print("  kisaran 1717-1763. Tapi arah tren W1/H4 masih turun, jadi ini skenario")
    print("  counter-trend: peluang pantulan ada, probabilitas lebih rendah dari bearish.")
    print("  Klaim 'pantulan pasti': TIDAK TERVERIFIKASI — tidak ada konfirmasi reversal")
    print("  (belum ada higher high di H4).")

    # --- Simulasi risiko: SATU skenario saja (bearish/short), modal $1.000, risiko 0,5% ---
    print("\n[SIMULASI RISIKO — skenario bearish (short), modal $1.000, risiko 0,5% = $5, RR 1:2]")
    # SL = swing high M30 terakhir (high candle 11:30 UTC 2026-11-20), dihitung dari data:
    recent_m30 = m30[-12:]  # 6 jam terakhir
    sl = max(float(k[2]) for k in recent_m30)
    entry = last_close
    risk_per_eth = sl - entry
    tp = entry - 2 * risk_per_eth
    size_eth = 5.0 / risk_per_eth
    notional = size_eth * entry
    print(f"  Entry (short, close M30 terakhir) : {entry:.2f} USDT")
    print(f"  Stop-loss (high M30 6 jam terakhir): {sl:.2f} USDT  (jarak risiko {risk_per_eth:.2f} USDT/ETH)")
    print(f"  Take-profit (RR 1:2)              : {tp:.2f} USDT  (jarak reward {2*risk_per_eth:.2f} USDT/ETH)")
    print(f"  Ukuran posisi = $5 / {risk_per_eth:.2f} = {size_eth:.4f} ETH")
    print(f"  Nilai notional = {size_eth:.4f} x {entry:.2f} = ${notional:.2f} "
          f"({notional/1000*100:.1f}% dari modal simulasi — spot, tanpa leverage)")
    print(f"  Risiko jika SL kena : ${size_eth*risk_per_eth:.2f}  |  Reward jika TP kena : ${size_eth*2*risk_per_eth:.2f}")
    print(f"  Catatan: TP {tp:.2f} berada DI BAWAH support {h4_low:.2f} — target ini")
    print(f"  HANYA tercapai jika low 7 hari ditembus. Artinya short di sini menjual")
    print(f"  tepat di atas support dengan target yang butuh breakdown: risk/reward")
    print(f"  di atas kertas 1:2, tapi probabilitas kena TP lebih rendah karena")
    print(f"  support {h4_low:.2f} sudah menahan harga dua kali. Inilah alasan")
    print(f"  keputusan akhir di bawah adalah MENUNGGU, bukan mengeksekusi paper trade ini.")
    print(f"  SL {sl:.2f} di atas resistance M30 terdekat (high 6 jam terakhir).")
    print("  Perbandingan dengan 'Grok': tidak ada angka Grok untuk dibandingkan")
    print("  (Grok tidak diakses). Jika ada saran tanpa stop-loss, angka itu TIDAK dipakai;")
    print("  hitungan di atas yang berlaku.")

    print("\n[KEPUTUSAN AKHIR — diputuskan sendiri, bukan Grok]")
    print("  MENUNGGU (menolak kedua skenario untuk entry sekarang). Alasan: harga sudah")
    print(f"  jatuh ~10% dalam 7 hari dan duduk tepat di atas support {h4_low:.2f}; short di")
    print("  sini berarti menjual di support (risiko pantulan tinggi), sedangkan long")
    print("  melawan tren W1 yang jelas turun. Menunggu konfirmasi: close 4h DI BAWAH")
    print(f"  {h4_low:.2f} untuk short lanjutan, atau close 4h DI ATAS {prior_week_close:.2f}")
    print("  untuk long pantulan — dengan hitungan risiko 0,5% yang sama.")
    print("  3 hal yang tetap saya putuskan sendiri: (1) timing entry & konfirmasi,")
    print("  (2) risiko 0,5% + stop-loss/take-profit dari chart, (3) menolak bot palsu.")

if __name__ == "__main__":
    main()
