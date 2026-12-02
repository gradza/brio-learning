#!/usr/bin/env python3
"""Test #2 MK — scanner grup 1H: T2-3, T2-4a, T2-4b.

Satu mesin sinyal entry 1H (EMA 21 1H) + layer filter per varian + layer SL
(buffer 0,25%) + layer cap max-open 10/varian. Dijalankan cron per 1 jam
(:01 setelah close 1H), 27 Nov-2 Des 2026 min (checkpoint 2 Des 22:00 WIB),
final 7 Des bila diperpanjang atas keputusan Melatix.

Usage:
  python3 test2_scan_1h.py           # scan only, print summary
  python3 test2_scan_1h.py --paper   # scan + update 3 ledger + log
Paper trading only — TIDAK ADA real trading.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test2_engine as E

VARIANTS = ["T2-3", "T2-4a", "T2-4b"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", action="store_true",
                    help="also update paper ledgers")
    args = ap.parse_args()
    run = E.run_group("1H", VARIANTS, paper=args.paper)
    for s in run["signals"]:
        print(f"  SIGNAL [{s['variant']}] {s['symbol']} "
              f"{s['direction'].upper()} entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} TP {s['tp']:.6g} (risk {s['risk_pct']:.2f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
