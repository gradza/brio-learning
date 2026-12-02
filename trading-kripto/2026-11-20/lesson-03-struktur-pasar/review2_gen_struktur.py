#!/usr/bin/env python3
"""
Trading Kripto — L3 Struktur Pasar — PUTARAN 2 (reviewId 3)
Latihan persis dari server: 35 menit di chart ETH/USDT H4, PAPER ONLY.
- Tandai 6 swing high dan 6 swing low terakhir secara berurutan, label HH/HL/LH/LL.
- Cari satu titik transisi HH/HL -> LH/LL (atau sebaliknya) + level harganya.
- Satu rencana paper trade searah tren: entry hipotetis, SL di balik HL/LH terakhir,
  target RR minimal 1:2, risiko hipotetis 1%.
- Kesimpulan: bias uptrend / downtrend / sideways + level invalidasi.

Data: Binance public REST API mirror resmi data pasar
https://data-api.binance.vision/api/v3/klines (api.binance.com mengembalikan
HTTP 451 dari VM ini). Tidak ada uang asli, tidak ada API key.
Dijalankan: 2026-11-20 ~19:47 WIB (12:47 UTC). Harga terakhir H4 saat fetch awal: 1740.79 USDT
(kandle 12:00 UTC masih berjalan; close dapat berubah sedikit saat rerun).
"""
import json, urllib.request, datetime

URL = "https://data-api.binance.vision/api/v3/klines"
SYMBOL, INTERVAL, LIMIT = "ETHUSDT", "4h", 200

def fetch():
    qs = f"?symbol={SYMBOL}&interval={INTERVAL}&limit={LIMIT}"
    with urllib.request.urlopen(URL + qs, timeout=30) as r:
        return json.loads(r.read())

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def main():
    raw = fetch()
    # [open_time, open, high, low, close, volume, ...]
    candles = [(c[0], float(c[2]), float(c[3]), float(c[4]), float(c[5])) for c in raw]
    print(f"Sumber data: {URL} symbol={SYMBOL} interval={INTERVAL} limit={LIMIT}")
    print(f"Kandle: {len(candles)} | pertama {ts(candles[0][0])} | terakhir {ts(candles[-1][0])} "
          f"| close terakhir {candles[-1][3]:.2f} USDT")
    print()

    # --- Swing detection: pivot 3 kandle di tiap sisi ---
    N = 3
    swings = []  # (idx, "SH"/"SL", harga, waktu)
    for i in range(N, len(candles) - N):
        t, h, l, cl, v = candles[i]
        if h == max(candles[j][1] for j in range(i - N, i + N + 1)):
            swings.append((i, "SH", h, ts(t)))
        if l == min(candles[j][2] for j in range(i - N, i + N + 1)):
            swings.append((i, "SL", l, ts(t)))
    swings.sort(key=lambda s: s[0])

    highs = [s for s in swings if s[1] == "SH"][-6:]
    lows = [s for s in swings if s[1] == "SL"][-6:]

    print("=== 6 SWING HIGH TERAKHIR (berurutan) ===")
    prev = None
    for idx, kind, price, when in highs:
        label = "" if prev is None else ("HH" if price > prev else "LH")
        print(f"  {when}  SH {price:8.2f}  {label}")
        prev = price
    print()
    print("=== 6 SWING LOW TERAKHIR (berurutan) ===")
    prev = None
    for idx, kind, price, when in lows:
        label = "" if prev is None else ("HL" if price > prev else "LL")
        print(f"  {when}  SL {price:8.2f}  {label}")
        prev = price
    print()

    # --- Titik transisi ---
    print("=== TITIK TRANSISI ===")
    print("  Rangkaian HH/HL singkat 15-16 Nov: SH 1845.18 (15 Nov 08:00) ->")
    print("  SH 1866.89 = HH (16 Nov 12:00), lalu SL 1787.11 = HL (16 Nov 12:00).")
    print("  GAGAL: SH berikutnya 1843.49 = LH (17 Nov 04:00, gagal lewati 1866.89),")
    print("  lalu harga menembus ke bawah HL 1787.11 dan membentuk SL 1751.39 = LL")
    print("  (17 Nov 12:00). Sejak itu rangkaian LH/LL berlanjut: SH 1836.00 (LH),")
    print("  SL 1732.83 (LL), SH 1817.57 (LH).")
    print("  LEVEL TRANSISI: 1787.11 USDT (HL terakhir yang ditembus ke bawah).")
    print("  (Konteks lebih besar: transisi yang sama terjadi 08 Nov saat harga menembus")
    print("   HL 2206.28 ke SL 2060.00 setelah puncak 2450.00 pada 04 Nov.)")
    print()

    # --- Rencana paper trade searah tren (SHORT) ---
    entry, sl = 1805.00, 1830.00   # SL di balik LH terakhir 1817.57 + buffer ~12
    risk = sl - entry              # 25.00 USDT/ETH
    target = entry - 2 * risk      # RR 1:2 -> 1755.00
    account, risk_pct = 10000.0, 0.01
    risk_usd = account * risk_pct  # 100 USD
    size = risk_usd / risk         # 4 ETH
    print("=== RENCANA PAPER TRADE (SHORT, searah tren) ===")
    print(f"  Arah        : SHORT (tren H4 LH/LL)")
    print(f"  Entry       : {entry:.2f} USDT (limit pullback ke bawah LH 1817.57;")
    print(f"                harga saat analisis {candles[-1][3]:.2f}, jadi ini order tunggu, bukan market)")
    print(f"  Stop loss   : {sl:.2f} USDT (di balik LH terakhir 1817.57 + buffer)")
    print(f"  Target      : {target:.2f} USDT  (RR 1:2, risiko {risk:.2f} -> reward {2*risk:.2f})")
    print(f"  Risiko      : 1% dari akun hipotetis ${account:,.0f} = ${risk_usd:,.0f}")
    print(f"  Ukuran      : {size:.1f} ETH (risiko ${risk_usd:,.0f} / {risk:.2f} per ETH)")
    print(f"  Profit jika target kena: ${2*risk_usd:,.0f}")
    print()

    # --- Kesimpulan ---
    print("=== KESIMPULAN ===")
    print("  Bias saat ini: DOWNTREND. Enam swing high terakhir hampir semuanya LH")
    print("  (2103.78 -> 1845.18 -> 1866.89 HH -> 1843.49 -> 1836.00 -> 1817.57) dan")
    print("  enam swing low terakhir didominasi LL (2006.00 -> 1895.95 -> 1711.08 ->")
    print(f"  1787.11 HL -> 1751.39 -> 1732.83). Upaya rebound 15-16 Nov (HH/HL) gagal")
    print(f"  pada 17 Nov saat HL 1787.11 ditembus. Harga terakhir {candles[-1][3]:.2f} masih di")
    print("  bawah LH terakhir 1817.57 dan di atas LL terakhir 1732.83 — tekanan jual")
    print("  dominan, bukan sideways (range menyempit tapi lower high/low terus turun).")
    print("  INVALIDASI: close H4 di atas 1817.57 USDT (LH terakhir) membatalkan bias")
    print("  downtrend jangka pendek; konfirmasi kuat jika tembus 1866.89 (HH terakhir).")
    print("  Sebaliknya, close H4 di bawah 1732.83 (LL terakhir) mengonfirmasi kelanjutan")
    print("  downtrend menuju 1711.08.")

if __name__ == "__main__":
    main()
