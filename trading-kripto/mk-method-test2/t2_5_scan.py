#!/usr/bin/env python3
"""T2-5 — scanner 4 varian (B-5d, B-5d+1H, N-5b, N-5b+1H).

Dijalankan cron tiap 1 jam, backfill penuh (keputusan Melatix 28 Nov 10:47 WIB),
28 Nov-2 Des 2026. Paper only.

Usage:
  python3 t2_5_scan.py           # scan only, print summary
  python3 t2_5_scan.py --paper   # scan + update 4 ledger + log
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2_5_engine as E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", action="store_true",
                    help="also update paper ledgers")
    args = ap.parse_args()
    run = E.run_scan(paper=args.paper)
    for s in run.get("signals", []):
        print(f"  SIGNAL [{s['variant']}] {s['symbol']} "
              f"{s['direction'].upper()} entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} TP {s['tp']:.6g} ({s['tp_r']}R)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
