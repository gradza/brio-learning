#!/usr/bin/env python3
"""
L8 PUTARAN 2 — review2_gen_sol.py
Trading Kripto, Day-1, 2026-11-20. Paper trading saja, tanpa uang asli.

CATATAN JUJUR — GROK TIDAK DIAKSES:
  Grok resmi tidak bisa diakses dari environment ini. Dua skenario berlawanan
  (bullish/bearish) di bawah ini DISUSUN SENDIRI berdasarkan materi pelajaran
  + data chart nyata SOL/USDT (H4, H1, M5) dari REST publik Binance
  (data-api.binance.vision), lalu diverifikasi poin demi poin terhadap data
  tersebut di review2_gen_hasil.txt. Ini pengganti output Grok, bukan
  output Grok. Grok TIDAK diminta mengeksekusi trade / memberi sinyal pasti.

Script ini: mengambil 20 candle SOL/USDT di H4, H1, M5; menghitung statistik
tren, support/resistance dari data; dan menghitung position sizing paper
trading untuk skenario yang dipilih (bearish) dengan modal virtual $10.000
dan risiko 0,5% ($50) per ide.
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = "https://data-api.binance.vision/api/v3/klines?symbol=SOLUSDT&interval={tf}&limit=20"


def fetch(tf: str):
    req = urllib.request.Request(BASE.format(tf=tf), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [{
        "t": datetime.fromtimestamp(k[0] / 1000, tz=WIB),
        "open": float(k[1]), "high": float(k[2]),
        "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
    } for k in data]


def stats(rows, label):
    first, last = rows[0], rows[-1]
    hi, lo = max(r["high"] for r in rows), min(r["low"] for r in rows)
    pct = (last["close"] - first["open"]) / first["open"] * 100
    closes = [r["close"] for r in rows]
    up = sum(1 for i in range(1, len(closes)) if closes[i] > closes[i - 1])
    print(f"\n== SOL/USDT {label} ({len(rows)} candle) "
          f"{first['t']:%Y-%m-%d %H:%M} s/d {last['t']:%Y-%m-%d %H:%M} WIB ==")
    print(f"Open pertama {first['open']:.2f} -> Close terakhir {last['close']:.2f} "
          f"=> {pct:+.2f}%")
    print(f"Tertinggi {hi:.2f} | Terendah {lo:.2f} | Rentang {hi - lo:.2f} "
          f"({(hi - lo) / hi * 100:.2f}% dari tertinggi)")
    print(f"Candle naik (close>close sebelumnya): {up}/{len(rows) - 1}")
    print(f"Volume total {sum(r['volume'] for r in rows):,.0f} SOL, "
          f"terbesar {max(r['volume'] for r in rows):,.0f} SOL "
          f"pada {max(rows, key=lambda r: r['volume'])['t']:%Y-%m-%d %H:%M} WIB "
          f"(close {max(rows, key=lambda r: r['volume'])['close']:.2f})")
    return {"pct": pct, "high": hi, "low": lo}


def main():
    print("Grok TIDAK diakses — skenario disusun sendiri, diverifikasi data nyata "
          "(lihat review2_gen_hasil.txt).")
    h4 = stats(fetch("4h"), "H4")
    h1 = stats(fetch("1h"), "H1")
    m5 = stats(fetch("5m"), "M5")

    print("\n--- POSITION SIZING PAPER TRADING (skenario terpilih: BEARISH) ---")
    modal, risiko = 10_000.0, 50.0  # $10.000, risiko 0,5% = $50
    entry, sl, tp1, tp2 = 72.00, 73.60, 69.50, 68.00
    risk_per_unit = sl - entry
    size = risiko / risk_per_unit
    notional = size * entry
    print(f"Modal virtual ${modal:,.0f} | risiko per ide ${risiko:.0f} (0,5%)")
    print(f"Entry (short, retest) {entry:.2f} | SL {sl:.2f} | TP1 {tp1:.2f} | TP2 {tp2:.2f}")
    print(f"Risiko per SOL: ${risk_per_unit:.2f}")
    print(f"Ukuran posisi: ${risiko:.0f} / ${risk_per_unit:.2f} = {size:.2f} SOL")
    print(f"Notional: {size:.2f} x ${entry:.2f} = ${notional:,.2f} "
          f"({notional / modal * 100:.1f}% dari modal)")
    print(f"R:R ke TP1: {(entry - tp1) / risk_per_unit:.2f} | ke TP2: {(entry - tp2) / risk_per_unit:.2f}")
    print(f"Jika SL kena: rugi ${size * risk_per_unit:.2f} (tepat = batas risiko $50)")
    print(f"Jika TP1 kena: untung ${size * (entry - tp1):,.2f} | "
          f"TP2 kena: ${size * (entry - tp2):,.2f}")
    print("\nLevel kunci dari data: H4 tertinggi 20 candle "
          f"{h4['high']:.2f}, terendah {h4['low']:.2f}; "
          f"H1 tertinggi {h1['high']:.2f}, terendah {h1['low']:.2f}; "
          f"M5 terendah {m5['low']:.2f}.")


if __name__ == "__main__":
    main()
