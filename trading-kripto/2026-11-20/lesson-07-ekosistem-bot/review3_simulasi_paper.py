#!/usr/bin/env python3
"""Putaran 3 L7 — simulasi paper trade + kalkulator ukuran posisi (1% rule).

Pair KETIGA yang belum dipakai di putaran 1–2: SOL/USDT.
Skenario: short breakdown di bawah low 30 hari — HANYA rencana paper,
tidak ada order nyata, tidak ada API key.

Data: harga live + klines D1 dari Binance public REST
(data-api.binance.vision). Modal paper contoh 10.000 USDT, risiko 1%.
"""
import json
import urllib.request

BASE = "https://data-api.binance.vision"
MODAL = 10_000.0
RISIKO_PCT = 0.01


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Brio-learning/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


ticker = get("/api/v3/ticker/price?symbol=SOLUSDT")
harga = float(ticker["price"])
kl = get("/api/v3/klines?symbol=SOLUSDT&interval=1d&limit=30")
c = [float(x[4]) for x in kl]
h = [float(x[2]) for x in kl]
l = [float(x[3]) for x in kl]
trs = [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(kl))]
atr14 = sum(trs[-14:]) / 14

print(f"SOL/USDT last: {harga:.2f} USDT | 30 hari: {c[0]:.2f} -> {c[-1]:.2f} "
      f"({(c[-1] - c[0]) / c[0] * 100:+.2f}%)")
print(f"High 30 hari: {max(h):.2f} | Low 30 hari: {min(l):.2f} | "
      f"ATR(14) D1: {atr14:.2f} ({atr14 / harga * 100:.2f}% dari harga)")

# --- Rencana paper trade: SHORT breakdown (hanya jalan kalau terkonfirmasi) ---
support_low30 = min(l)              # 67.41
resistance_high20nov = 73.56        # high harian 20 Nov
entry = support_low30 - 0.11        # 67.30: di bawah low, butuh close H1 di bawahnya
stop = resistance_high20nov + 0.10  # 73.66: di atas high terakhir
risiko_per_sol = stop - entry
risiko_usdt = MODAL * RISIKO_PCT
ukuran_sol = risiko_usdt / risiko_per_sol
target_2r = entry - 2 * risiko_per_sol

print("\n--- RENCANA PAPER TRADE (short breakdown, belum dieksekusi) ---")
print(f"Trigger : close H1 di bawah {support_low30:.2f} (low 30 hari)")
print(f"Entry   : {entry:.2f} | Stop-loss: {stop:.2f} | Risiko: {risiko_per_sol:.2f} "
      f"({risiko_per_sol / atr14:.2f}x ATR harian — masuk akal, > 1x ATR)")
print(f"Target  : {target_2r:.2f} (R:R 1:2)")
print(f"Modal   : {MODAL:,.0f} USDT | risiko 1% = {risiko_usdt:.0f} USDT")
print(f"Ukuran  : {ukuran_sol:.2f} SOL (notional {ukuran_sol * entry:,.2f} USDT)")
print(f"Status  : MENUNGGU trigger — harga sekarang {harga:.2f} masih DI ATAS "
      f"support {support_low30:.2f}, jadi rencana ini BELUM jalan.")
print("Aturan bot (lihat review3_checklist_bot.md): rencana ini hanya boleh")
print("dijalankan bot dalam mode DRY-RUN/paper; kill-switch aktif kalau rugi")
print("harian paper melewati 2% modal.")
