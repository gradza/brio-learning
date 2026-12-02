#!/usr/bin/env python3
"""Hand-check satu trade yang diperpanjang (arm kondisional) terhadap
candle mentah — sanity check sensitivitas timeout.

Pemakaian:
  python3 verify_timeout.py B-5d cond SOL <entry_ts>
Menampilkan: ringkasan trade, lalu untuk tiap cek timeout (48 jam, 72 jam,
96 jam) candle 15M pertama yang melewati deadline + nilai EMA21-15M /
bias 4H / swept level + R berjalan + keputusan yang dihitung ulang secara
independen dari candle mentah (harus cocok dengan extensions/timeout_fail
yang tercatat di sensitivity_timeout_4h.json).
"""
import bisect
import json
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, ".")
import fvg_engine as E

WIB = timezone(timedelta(hours=7))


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


def h4_index_at(p, ts):
    """Indeks candle 4H terakhir yang sudah close pada close candle 15M
    ber-open-time ts (A-T1) — sama seperti pointer st['h4_i'] di engine."""
    return bisect.bisect_right(p["h4_closes"], ts + E.MS_15M) - 1


def main():
    tag, arm, sym, entry_ts = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    res = json.load(open("sensitivity_timeout_4h.json"))["results"]
    key = f"{tag}@{arm}"
    tr = [t for t in res[key]["trades"]
          if t["symbol"] == sym and t["entry_ts"] == entry_ts]
    if not tr:
        print("trade tidak ditemukan")
        return 1
    t = tr[0]
    print(f"TRADE {key} {sym} {t['direction']} entry {t['entry']} "
          f"SL {t['sl']} TP {t['tp']} risk {t['risk']:.6g} tp_r {t['tp_r']} "
          f"-> {t['reason']} {t['outcome_R']}R hold {t['hold_hours']}h "
          f"ext={t.get('extensions')} r_at_48h={t.get('r_at_first_check')} "
          f"fail={t.get('timeout_fail')}")
    if "sweep_level" in t:
        print(f"  sweep_level={t['sweep_level']} pattern={t.get('pattern')}")
    pre = E.precompute(sym)
    c15 = pre["c15"]
    ei = pre["c15_idx"][t["entry_ts"]]
    show(c15, ei - 1, ei + 3, "candle 15M sekitar fill",
         {ei: f"<- FILL @ {t['entry']}"})
    # --- hitung ulang tiap cek timeout secara independen
    d = t["direction"]
    deadline = t["entry_ts"] + 48 * 3600000
    for check_no in (1, 2, 3):
        if t["exit_ts"] <= deadline:
            print(f"cek #{check_no}: trade sudah exit ({t['reason']}) "
                  f"sebelum deadline {fmt(deadline)} — tidak ada cek")
            break
        # candle 15M pertama dengan ts > deadline
        ci = bisect.bisect_right([c["ts"] for c in c15], deadline)
        if ci >= len(c15):
            print(f"cek #{check_no}: di luar data")
            break
        c = c15[ci]
        r_now = ((c["c"] - t["entry"]) if d == "long"
                 else (t["entry"] - c["c"])) / t["risk"]
        h4i = h4_index_at(pre, c["ts"])
        bias = pre["bias4h"][h4i] if h4i >= 0 else None
        ema21 = pre["ema21_15"][ci]
        if tag.startswith("N-"):
            ema_ok = (ema21 is not None
                      and (c["c"] > ema21 if d == "long" else c["c"] < ema21))
            trend = (bias == d and ema_ok)
            detail = (f"bias4h={bias} ema21_15={ema21} close={c['c']} "
                      f"(sisi benar EMA21: {'ya' if ema_ok else 'tidak'})")
        else:
            lvl = t["sweep_level"]
            lvl_ok = (c["c"] > lvl if d == "long" else c["c"] < lvl)
            trend = (bias == d and lvl_ok)
            detail = (f"bias4h={bias} sweep_level={lvl} close={c['c']} "
                      f"(sisi benar swept level: {'ya' if lvl_ok else 'tidak'})")
        gate = r_now > 0
        print(f"cek #{check_no} deadline {fmt(deadline)}: candle {fmt(c['ts'])} "
              f"R berjalan {r_now:+.2f} | profit_gate={'LOLOS' if gate else 'GAGAL'} | "
              f"tren={'LOLOS' if trend else 'GAGAL'} | {detail}")
        show(c15, ci - 1, ci + 2, f"candle 15M cek #{check_no}",
             {ci: "<- candle cek"})
        if not gate or not trend:
            print(f"  -> keputusan hitung ulang: TUTUP (cocok: "
                  f"{'ya' if t.get('timeout_fail') in ('profit_gate', 'trend') or t['reason'] != 'timeout' else 'cek manual'})")
            break
        if (t.get("extensions") or 0) < check_no:
            print("  -> keputusan hitung ulang: TUTUP (max_ext) — "
                  "trade tercatat tidak diperpanjang lagi di cek ini")
            break
        print("  -> keputusan hitung ulang: PERPANJANG 24 jam")
        deadline += 24 * 3600000
    xi = pre["c15_idx"].get(t["exit_ts"])
    if xi is not None:
        show(c15, xi - 2, xi + 1, "candle 15M sekitar exit",
             {xi: f"<- EXIT {t['reason']} {t['outcome_R']}R @ {t['exit_price']}"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
