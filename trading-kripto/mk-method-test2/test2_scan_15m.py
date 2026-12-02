#!/usr/bin/env python3
"""Test #2 MK — scanner grup 15M: T2-1b, T2-2a, T2-2b.

T2-1 STOP 30 Nov 2026 22:48 WIB atas keputusan Melatix (evaluasi final
30 Nov 22:00 WIB, verdict TIDAK TERBUKTI; ledger dibekukan di 194 posisi,
0 open — JANGAN disentuh). T2-1b/2a/2b DIPERPANJANG sejak 30 Nov 22:48 WIB.

Satu mesin sinyal entry 15M + layer filter per varian + layer SL (buffer
0,25%) + layer cap max-open 10/varian. Dijalankan cron per
15 menit (:01/:16/:31/:46 WIB).

Usage:
  python3 test2_scan_15m.py           # scan only, print summary
  python3 test2_scan_15m.py --paper   # scan + update 3 ledger + log
Paper trading only — TIDAK ADA real trading.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test2_engine as E

VARIANTS = ["T2-1b", "T2-2a", "T2-2b"]  # T2-1 STOP 30 Nov 22:48 WIB (Melatix)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", action="store_true",
                    help="also update paper ledgers")
    args = ap.parse_args()
    run = E.run_group("15M", VARIANTS, paper=args.paper)
    for s in run["signals"]:
        print(f"  SIGNAL [{s['variant']}] {s['symbol']} "
              f"{s['direction'].upper()} entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} TP {s['tp']:.6g} (risk {s['risk_pct']:.2f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
