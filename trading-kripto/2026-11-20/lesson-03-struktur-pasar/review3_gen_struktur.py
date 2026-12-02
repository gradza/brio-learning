#!/usr/bin/env python3
"""
PUTARAN 3 (reviewId 9) — Lesson 3: Struktur Pasar — ETH/USDT H4 vs H1.
Paper trading saja, tanpa uang asli, tanpa API key live.

Sumber data: Binance public REST API (mirror resmi data-api.binance.vision,
karena api.binance.com mengembalikan HTTP 451 dari VM ini).
Endpoint: https://data-api.binance.vision/api/v3/klines
Diambil: ETH/USDT 4h (120 candle) + 1h (200 candle), 2026-11-20 ~19:00 WIB.
Metode swing: ZigZag deviasi 1,5% (H4) / 1,2% (H1) pada close, ekstrem
bergantian high/low. Label HH/HL/LH/LL dibandingkan dengan swing sejenis
sebelumnya.
Jalankan: python3 review3_gen_struktur.py  (menulis review3_gen_hasil.txt)
"""
import json, math, os
import requests
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = "https://data-api.binance.vision/api/v3/klines"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review3_gen_hasil.txt")

def fetch(symbol, interval, limit):
    r = requests.get(BASE, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=30)
    r.raise_for_status()
    out = []
    for c in r.json():
        out.append({
            "t": datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc),
            "o": float(c[1]), "h": float(c[2]), "l": float(c[3]),
            "c": float(c[4]), "v": float(c[5]),
        })
    return out

def zigzag(candles, pct):
    """Ekstrem high/low bergantian; reversal dikonfirmasi saat close bergerak
    >= pct dari ekstrem berjalan."""
    pivots, cur, direction = [], None, None
    for i, k in enumerate(candles):
        if cur is None:
            cur = (i, "L", k["l"]); direction = "up"; continue
        if direction == "up":
            if k["h"] > cur[2]:
                cur = (i, "H", k["h"])
            elif k["c"] < cur[2] * (1 - pct):
                pivots.append((candles[cur[0]]["t"], "H", cur[2]))
                cur = (i, "L", k["l"]); direction = "down"
        else:
            if k["l"] < cur[2]:
                cur = (i, "L", k["l"])
            elif k["c"] > cur[2] * (1 + pct):
                pivots.append((candles[cur[0]]["t"], "L", cur[2]))
                cur = (i, "H", k["h"]); direction = "up"
    pivots.append((candles[cur[0]]["t"], cur[1], cur[2]))  # ekstrem berjalan (pending)
    return pivots

def label_swings(pivots):
    """Beri label HH/HL/LH/LL pada tiap pivot vs pivot sejenis sebelumnya."""
    last = {}
    rows = []
    for t, kind, price in pivots:
        prev = last.get(kind)
        if prev is None:
            lab = "— (swing pertama)"
        elif kind == "H":
            lab = "HH" if price > prev else "LH"
        else:
            lab = "HL" if price > prev else "LL"
        last[kind] = price
        rows.append((t, kind, price, lab))
    return rows

def fmt(t):
    return t.astimezone(WIB).strftime("%d %b %H:%M WIB")

def main():
    eth4 = fetch("ETHUSDT", "4h", 120)
    eth1 = fetch("ETHUSDT", "1h", 200)
    last_close = eth4[-1]["c"]
    last_t = eth4[-1]["t"]

    zz4 = zigzag(eth4, 0.015)
    lab4 = label_swings(zz4)
    highs4 = [r for r in lab4 if r[1] == "H"]
    lows4 = [r for r in lab4 if r[1] == "L"]
    # 6 swing high + 6 swing low terakhir yang TERKONFIRMASI (bukan pending)
    h6 = highs4[-7:-1] if len(highs4) > 6 else highs4[:-1]
    l6 = lows4[-6:]  # low terakhir 1.717,82 sudah terkonfirmasi (pending-nya high)
    pending_h = highs4[-1]

    zz1 = zigzag(eth1, 0.012)
    lab1 = label_swings(zz1)

    lines = []
    lines.append("=" * 72)
    lines.append("PUTARAN 3 (reviewId 9) — L3 STRUKTUR PASAR — ETH/USDT")
    lines.append("Paper trading, tanpa uang asli. Data: Binance public REST API")
    lines.append("https://data-api.binance.vision/api/v3/klines (mirror resmi).")
    lines.append(f"Candle berjalan: {fmt(last_t)}, harga terakhir {last_close:.2f} USDT")
    lines.append("  (candle 12:00 UTC masih berjalan; close di atas adalah harga live")
    lines.append("   saat fetch, bukan close final)")
    lines.append("Metode swing: ZigZag deviasi 1,5% (H4) / 1,2% (H1), close konfirmasi.")
    lines.append("=" * 72)

    lines.append("\n--- 1) ETH/USDT H4 — 6 SWING HIGH TERAKHIR (berurutan) ---")
    for t, k, p, lab in h6:
        lines.append(f"  {fmt(t)}  SH {p:9.2f}  -> {lab}")
    lines.append(f"  (pending, belum final) {fmt(pending_h[0])}  SH {pending_h[2]:9.2f}  -> {pending_h[3]}")
    lines.append("\n--- 2) ETH/USDT H4 — 6 SWING LOW TERAKHIR (berurutan) ---")
    for t, k, p, lab in l6:
        lines.append(f"  {fmt(t)}  SL {p:9.2f}  -> {lab}")

    lines.append("\n--- 3) TITIK TRANSISI STRUKTUR (INVALIDATION) ---")
    lines.append("  Sejak HH terakhir 2.450,00 (04 Nov 19:00 WIB) semua swing high")
    lines.append("  berikutnya LH dan semua swing low berikutnya LL: downtrend H4.")
    lines.append("  Transisi penegas leg turun saat ini: 15 Nov 07:00 WIB, SL 1.711,08")
    lines.append("  (LL, -8,9% dari low sebelumnya 1.878,00) — menembus area low")
    lines.append("  1.878,00–1.895,95 tempat relief rally 13–14 Nov sempat tertahan.")
    lines.append("  Sejak itu tidak ada lagi HH yang bertahan: high 1.843,49 (17 Nov)")
    lines.append("  hanya HH marjinal +0,03% vs 1.842,85 (praktis double top), lalu")
    lines.append("  LH berurutan 1.836,00 -> 1.817,57 -> 1.763,33 (pending).")
    lines.append("  GARIS INVALIDATION: 1.817,57 (swing high H4 terakhir, 19 Nov")
    lines.append("  19:00 WIB). Close H4 DI ATAS 1.817,57 = HH pertama setelah")
    lines.append("  rangkaian LH/LL -> bias turun batal.")

    lines.append("\n--- 4) PERBANDINGAN ETH/USDT H1 ---")
    lines.append("  H1 (12 swing terakhir; baris terakhir = candle berjalan):")
    for t, k, p, lab in lab1[-12:]:
        tag = "  <-- candle berjalan" if (t, k, p, lab) == lab1[-1] else ""
        lines.append(f"  {fmt(t)}  {'SH' if k=='H' else 'SL'} {p:9.2f}  -> {lab}{tag}")
    lines.append("  KESIMPULAN: H1 MENGONFIRMASI bias H4. Setelah HH 1.817,57")
    lines.append("  (19 Nov), H1 mencetak LH berurutan (1.791,57 -> 1.770,55 ->")
    lines.append("  1.763,33) dan LL berurutan (1.736,28 -> 1.717,82).")
    lines.append("  Satu-satunya HH di H1, 1.817,57 (19 Nov), adalah bounce")
    lines.append("  counter-trend yang gagal bertahan dan langsung diikuti LL —")
    lines.append("  di skala H4 ia tetap LH. Jadi tidak ada pertentangan: H1")
    lines.append("  hanya menunjukkan noise pantulan di dalam downtrend H4.")

    lines.append("\n--- 5) RENCANA PAPER TRADE (berdasarkan struktur) ---")
    entry, sl, tp = 1791.57, 1822.00, 1717.82
    risk, reward = sl - entry, entry - tp
    lines.append("  Arah       : SHORT (searah bias turun H4 + H1)")
    lines.append(f"  Entry      : {entry:.2f} — retest level LH H1 1.791,57")
    lines.append("                 (ex-support yang menjadi resistance; HANYA jika")
    lines.append("                 harga naik kembali ke sana & tertolak. Harga saat")
    lines.append(f"                 ini {last_close:.2f} — JANGAN kejar/chase.)")
    lines.append(f"  Stop-loss  : {sl:.2f} (di atas garis invalidation 1.817,57 + buffer)")
    lines.append(f"  Target     : {tp:.2f} (swing low terakhir 20 Nov 11:00 WIB)")
    lines.append(f"  Risiko     : {risk:.2f} USDT | Reward: {reward:.2f} USDT")
    lines.append(f"  Risk:Reward: 1 : {reward/risk:.2f}  (>= 1:2, syarat terpenuhi)")
    lines.append("  Batal      : close H4 di atas 1.817,57 -> rencana dibatalkan,")
    lines.append("                 tidak ada entry short lagi dari level ini.")

    lines.append("\n--- 6) KESIMPULAN (dua paragraf) ---")
    lines.append("  Paragraf 1 — Bias tren utama saat ini adalah TURUN di ETH/USDT,")
    lines.append("  baik di H4 maupun H1. Sejak puncak 2.450,00 pada 4 November, harga")
    lines.append("  mencetak rangkaian Lower High dan Lower Low yang konsisten: enam")
    lines.append("  swing high terakhir H4 semuanya LH (kecuali satu HH marjinal")
    lines.append("  +0,03% yang praktis double top), enam swing low terakhir semuanya")
    lines.append("  LL kecuali satu HL kecil, dan harga saat ini "
                 f"{last_close:.2f} berada di")
    lines.append("  bawah swing high terakhir 1.817,57 serta di bawah swing low")
    lines.append("  1.732,83. Pantulan-pantulan intraday di H1, termasuk ke 1.817,57")
    lines.append("  pada 19 November, selalu gagal membentuk higher high yang bertahan")
    lines.append("  dan langsung diikuti lower low baru — ciri klasik downtrend, bukan")
    lines.append("  reversal. Selama harga di bawah 1.817,57, setiap retest ke atas")
    lines.append("  adalah peluang short, bukan sinyal beli.")
    lines.append("  Paragraf 2 — Agar bias turun ini batal, harga harus mencetak close")
    lines.append("  H4 di atas garis invalidation 1.817,57 (swing high 19 November),")
    lines.append("  yang akan menjadi Higher High pertama setelah rangkaian LH/LL,")
    lines.append("  lalu dikonfirmasi dengan Higher Low di atas 1.717,82 — barulah")
    lines.append("  struktur berbalik ke HH/HL dan rencana short di atas gugur.")
    lines.append("  Sebaliknya, selama penembusan itu belum terjadi, penembusan ke")
    lines.append("  bawah 1.717,82 justru memperkuat bias turun dan membuka jalan ke")
    lines.append("  level psikologis 1.700. Karena itu paper trade hanya dieksekusi")
    lines.append("  sebagai short on retest 1.791,57 dengan stop-loss di atas")
    lines.append("  1.817,57; tanpa retest, tanpa trade.")

    lines.append("\n--- KUIS PUTARAN 3 (reviewId 9) ---")
    lines.append("  Soal: harga mencetak puncak baru lebih tinggi, lalu turun tetapi")
    lines.append("  berhenti DI ATAS lembah sebelumnya, kemudian naik dan menembus")
    lines.append("  puncak tersebut. Label lembah saat koreksi + bias?")
    lines.append("  JAWABAN: indeks 2 — \"Higher Low (HL) — bias uptrend\"")
    lines.append("  (lembah koreksi lebih tinggi dari lembah sebelumnya = HL).")

    text = "\n".join(lines) + "\n"
    with open(OUT, "w") as f:
        f.write(text)
    print(text)

if __name__ == "__main__":
    main()
