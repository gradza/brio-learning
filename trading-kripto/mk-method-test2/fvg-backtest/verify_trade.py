#!/usr/bin/env python3
"""Hand-check satu trade T2-5 terhadap candle mentah (sanity check).

Pemakaian:
  python3 verify_trade.py N-5b LTC 1704614400000
Menampilkan: candle 4H pembentuk FVG 4H + zona; candle 15M di sekitar
sentuhan, pola 15M, fill, dan exit — beserta level entry/SL/TP trade.
"""
import sys
from datetime import datetime, timezone

sys.path.insert(0, ".")
import fvg_engine as E

WIB = timezone(__import__("datetime").timedelta(hours=7))


def fmt(ts):
    return datetime.fromtimestamp(ts / 1000, WIB).strftime("%d %b %H:%M")


def show(candles, i0, i1, label, marks=None):
    print(f"--- {label} ---")
    marks = marks or {}
    for i in range(max(0, i0), min(len(candles), i1)):
        c = candles[i]
        m = marks.get(i, "")
        print(f"  [{i}] {fmt(c['ts'])} O {c['o']:<12g} H {c['h']:<12g} "
              f"L {c['l']:<12g} C {c['c']:<12g} {m}")


def main():
    tag, sym, entry_ts = sys.argv[1], sys.argv[2], int(sys.argv[3])
    res = __import__("json").load(open("fvg_results.json"))
    tr = [t for t in res[tag]["trades"]
          if t["symbol"] == sym and t["entry_ts"] == entry_ts]
    if not tr:
        print("trade tidak ditemukan")
        return 1
    t = tr[0]
    print(f"TRADE {tag} {sym} {t['direction']} entry {t['entry']} "
          f"SL {t['sl']} TP {t['tp']} risk {t['risk']:.6g} "
          f"-> {t['reason']} {t['outcome_R']}R hold {t['hold_hours']}h")
    print(f"  fvg4h [{t['fvg4h_lo']}, {t['fvg4h_hi']}] touch {fmt(t['touch_ts'])} "
          f"pat15 [{t['pat_lo']}, {t['pat_hi']}] form {fmt(t['pat_form_ts'])}")
    pre = E.precompute(sym)
    h4, c15 = pre["h4"], pre["c15"]
    fvg_type = "void" if tag.startswith("N-5b") or tag.startswith("B-5b") else "strict"
    f4 = pre["fvg4h_void"] if fvg_type == "void" else pre["fvg4h_strict"]
    # FVG 4H yang dipakai: cari yang zonanya cocok
    f = [x for x in f4 if abs(x["lo"] - t["fvg4h_lo"]) < 1e-9
         and abs(x["hi"] - t["fvg4h_hi"]) < 1e-9]
    if f:
        f = f[0]
        print(f"  FVG 4H form_i={f['form_i']} kind={f['kind']} "
              f"fill_i={f['fill_i']} (4H idx)")
        show(h4, f["form_i"] - 3, f["form_i"] + 2, "candle 4H pembentuk FVG",
             {f["form_i"]: "<- formasi (candle ke-3 / ujung void)"})
    ti = pre["c15_idx"][t["touch_ts"]]
    show(c15, ti - 2, ti + 3, "candle 15M sekitar sentuhan",
         {ti: "<- sentuhan pertama"})
    pi = pre["c15_idx"][t["pat_form_ts"]]
    show(c15, pi - 4, pi + 2, "candle 15M sekitar formasi pola 15M",
         {pi: "<- formasi pola"})
    ei = pre["c15_idx"][t["entry_ts"]]
    show(c15, ei - 1, ei + 3, "candle 15M sekitar fill",
         {ei: f"<- FILL @ {t['entry']}"})
    xi = pre["c15_idx"].get(t["exit_ts"])
    if xi is not None:
        show(c15, xi - 2, xi + 1, "candle 15M sekitar exit",
             {xi: f"<- EXIT {t['reason']} {t['outcome_R']}R @ {t['exit_price']}"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
