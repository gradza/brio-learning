#!/usr/bin/env python3
"""Rekap kandidat yang lolos sinyal 15M tapi DIBLOKIR filter MTF-1H-EMA50.

Counterfactual: seandainya filter MTF tidak memblokir, trade baseline
(method #1: entry = close sinyal, SL baseline EMA21/candle-low, TP1 2R)
akan berakhir bagaimana? Simulasi mengikuti mekanik paper forward test:
- pending fill limit = close sinyal, jendela 1 jam (4 candle 15M);
  LONG terisi bila low <= entry, SHORT bila high >= entry.
- setelah terisi, exit dicek pada candle SETELAH candle fill:
  SL dulu (SL menang bila satu candle kena keduanya), lalu TP1.
- timeout 48 jam close di harga pasar.

Sumber kandidat: runs/*.json (checked[].failed_15m == mtf_1h_ema50_blocked).
Data harga: OKX USDT perps publik (bar 15m).
Jalankan: python3 blocked_rekap.py  (tulis BLOCKED-REKAP.md + blocked_rekap.json)
"""
import glob
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import requests

WORKDIR = os.path.dirname(os.path.abspath(__file__))
BASEDIR = os.path.join(os.path.dirname(WORKDIR), "mk-method")
sys.path.insert(0, BASEDIR)
import mk_rules as R  # noqa: E402

WIB = timezone(timedelta(hours=7))
OKX = "https://www.okx.com/api/v5/market/candles"
FILL_WINDOW_CANDLES = 4          # 1 jam
POSITION_MAX_CANDLES = 192       # 48 jam


def fetch_candles(inst_id, bar="15m", limit=100):
    r = requests.get(OKX, params={"instId": inst_id, "bar": bar, "limit": str(limit)},
                     timeout=20)
    r.raise_for_status()
    data = r.json()["data"]
    out = []
    for row in data:
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    out.sort(key=lambda c: c["ts"])
    return out


def fetch_older_candles(inst_id, before_ts_ms, limit=100):
    """Candle 15M yang LEBIH TUA dari before_ts_ms (OKX history-candles:
    param `after` mengembalikan candle yang lebih tua dari ts tersebut)."""
    r = requests.get("https://www.okx.com/api/v5/market/history-candles",
                     params={"instId": inst_id, "bar": "15m",
                             "after": str(before_ts_ms), "limit": str(limit)},
                     timeout=20)
    r.raise_for_status()
    data = r.json()["data"]
    out = []
    for row in data:
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    out.sort(key=lambda c: c["ts"])
    return out


def wib_str(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, WIB).strftime("%Y-%m-%d %H:%M")


def signal_open_ts(run_time_iso):
    """Candle 15M terakhir yang close saat run: open = floor15(run) - 15m."""
    dt = datetime.fromisoformat(run_time_iso)
    floored = dt.replace(minute=(dt.minute // 15) * 15, second=0, microsecond=0)
    sig_open = floored - timedelta(minutes=15)
    return int(sig_open.timestamp() * 1000)


def load_blocked():
    blocked = []
    for f in sorted(glob.glob(os.path.join(WORKDIR, "runs", "*.json"))):
        d = json.load(open(f))
        for c in d.get("checked", []):
            if "mtf_1h_ema50_blocked" in (c.get("failed_15m") or []):
                blocked.append({
                    "run_id": d["run_id"], "run_time": d["time_wib"],
                    "instId": c["instId"], "symbol": c["symbol"], "side": c["side"],
                    "mtf_dist_pct": (c.get("mtf") or {}).get("dist_pct"),
                    "signal_open_ts": signal_open_ts(d["time_wib"]),
                })
    # dedup: satu candle sinyal yang sama bisa tercatat 2x bila 2 run menilai
    # candle yang sama (tidak terjadi pada kadensi 15m, tapi jaga-jaga).
    seen, uniq = set(), []
    for b in blocked:
        k = (b["symbol"], b["side"], b["signal_open_ts"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(b)
    return uniq


def find_signal_idx(candles, signal_ts):
    """Index candle sinyal; toleransi +-1 candle bila derivasi waktu meleset."""
    for ts in (signal_ts, signal_ts - 900_000, signal_ts + 900_000):
        idx = next((i for i, c in enumerate(candles) if c["ts"] == ts), None)
        if idx is not None:
            return idx
    return None


def simulate(b):
    """Return dict hasil simulasi counterfactual baseline untuk satu kandidat."""
    # Jendela 300 candle terakhir hanya menjangkau ~75 jam ke belakang.
    # Sinyal lama (mis. 24 Nov) jatuh di luar jendela dan sebelumnya
    # langsung jadi error "candle sinyal tidak ditemukan". Anchor: page
    # back batch candle yang lebih tua sampai candle sinyal ditemukan DAN
    # ada >=30 candle sebelumnya (EMA21 butuh 21 close). Maks 10 batch
    # tambahan (~31 hari ke belakang) agar tidak paging tanpa henti.
    candles = fetch_candles(b["instId"], limit=300)
    idx = find_signal_idx(candles, b["signal_open_ts"])
    guard = 0
    while (idx is None or idx < 30) and guard < 10:
        older = fetch_older_candles(b["instId"], candles[0]["ts"], limit=300)
        older = [c for c in older if c["ts"] < candles[0]["ts"]]
        if not older:
            break
        candles = older + candles
        idx = find_signal_idx(candles, b["signal_open_ts"])
        guard += 1
    if idx is None:
        return dict(b, status="error",
                    note="candle sinyal tidak ditemukan di data OKX")
    closes = [c["c"] for c in candles[:idx + 1]]
    ema21 = R.ema(closes)
    atr14 = R.atr(candles[:idx + 1])
    ev = R.evaluate(candles[:idx + 1], idx, b["side"], ema21, atr14,
                    vol_mode="mult", avoid_on=True)
    if not ev["passed"]:
        return dict(b, status="error",
                    note=f"aturan 15M tidak lolos saat verifikasi ulang: {ev['failed']}")
    lv = R.compute_levels(candles[:idx + 1], idx, b["side"], ema21)
    entry, sl, tp1 = lv["entry"], lv["sl"], lv["tp1"]
    risk = lv["risk"]
    sig = candles[idx]
    res = dict(b, entry=entry, sl=sl, tp1=tp1, tp2=lv["tp2"], risk=risk,
               risk_pct=lv["risk_pct"], signal_close=sig["c"],
               signal_time_wib=wib_str(sig["ts"]))
    # --- fill: 4 candle setelah sinyal, limit = close sinyal
    fill_idx = None
    for j in range(idx + 1, min(idx + 1 + FILL_WINDOW_CANDLES, len(candles))):
        c = candles[j]
        if b["side"] == "long" and c["l"] <= entry:
            fill_idx = j
            break
        if b["side"] == "short" and c["h"] >= entry:
            fill_idx = j
            break
    if fill_idx is None:
        res.update(status="expired", outcome="tidak terisi",
                   note="limit (close sinyal) tidak pernah tersentuh dalam 1 jam")
        return res
    res["fill_time_wib"] = wib_str(candles[fill_idx]["ts"])
    # --- exit: candle setelah fill; SL dulu, lalu TP1; timeout 48 jam
    last_closed = max(i for i, c in enumerate(candles) if c.get("confirm") == "1")
    end = min(fill_idx + POSITION_MAX_CANDLES, last_closed)
    for j in range(fill_idx + 1, end + 1):
        c = candles[j]
        if b["side"] == "long":
            if c["l"] <= sl:
                res.update(status="closed", outcome="SL", result_R=-1.0,
                           exit_price=sl, exit_time_wib=wib_str(c["ts"]))
                return res
            if c["h"] >= tp1:
                res.update(status="closed", outcome="TP1", result_R=2.0,
                           exit_price=tp1, exit_time_wib=wib_str(c["ts"]))
                return res
        else:
            if c["h"] >= sl:
                res.update(status="closed", outcome="SL", result_R=-1.0,
                           exit_price=sl, exit_time_wib=wib_str(c["ts"]))
                return res
            if c["l"] <= tp1:
                res.update(status="closed", outcome="TP1", result_R=2.0,
                           exit_price=tp1, exit_time_wib=wib_str(c["ts"]))
                return res
    if end >= fill_idx + POSITION_MAX_CANDLES:
        c = candles[end]
        r = (c["c"] - entry) / risk if b["side"] == "long" else (entry - c["c"]) / risk
        res.update(status="closed", outcome="timeout_48h", result_R=round(r, 3),
                   exit_price=c["c"], exit_time_wib=wib_str(c["ts"]))
        return res
    # masih open
    last = candles[last_closed]
    r = ((last["c"] - entry) / risk if b["side"] == "long"
         else (entry - last["c"]) / risk)
    res.update(status="open", outcome="ongoing", unrealized_R=round(r, 3),
               last_price=last["c"], last_time_wib=wib_str(last["ts"]),
               dist_to_sl_R=round(abs(sl - last["c"]) / risk, 2),
               dist_to_tp1_R=round(abs(tp1 - last["c"]) / risk, 2))
    return res


def baseline_crosscheck(res):
    """Cek apakah sinyal yang sama diambil baseline #1 (ledger mk-method)."""
    try:
        led = json.load(open(os.path.join(BASEDIR, "paper_ledger.json")))
    except Exception:
        return None
    for p in led.get("positions", []):
        if (p.get("symbol") == res["symbol"]
                and p.get("direction") == res["side"]
                and abs(p.get("signal_ts", 0) - res["signal_open_ts"]) < 900_000):
            return {"ledger_status": p.get("status"),
                    "outcome_R": p.get("outcome_R"),
                    "close_reason": p.get("close_reason"),
                    "entry": p.get("entry"), "sl": p.get("sl"),
                    "tp1": p.get("tp1")}
    return None


_CANDLE_CACHE = {}


def last_close(inst_id):
    """Close candle 15M terakhir yang sudah close (OKX), cache per simbol."""
    if inst_id not in _CANDLE_CACHE:
        candles = fetch_candles(inst_id, limit=100)
        last = max((c for c in candles if c.get("confirm") == "1"),
                   key=lambda c: c["ts"], default=candles[-1])
        _CANDLE_CACHE[inst_id] = last
    return _CANDLE_CACHE[inst_id]


def load_ledger(path):
    led = json.load(open(path))
    return {(p["symbol"], p["direction"], p["signal_ts"]): p
            for p in led.get("positions", [])}


def compare_sl_pair(base_path, var_path, base_label, var_label):
    """Bandingkan pasangan sinyal yang sama di dua ledger yang hanya beda SL.

    saved: baseline kena SL (-1R) tapi varian SL-lebar TIDAK kena SL.
    both_sl: keduanya kena SL (varian hanya menunda, tetap -1R).
    reverse: baseline tidak kena SL tapi varian kena SL (SL lebar merugikan).
    Pasangan pending/expired di salah satu sisi dilewati.
    """
    A = load_ledger(base_path)
    B = load_ledger(var_path)
    saved, both_sl, reverse, matched = [], [], [], 0
    for k in sorted(set(A) & set(B), key=lambda k: A[k].get("signal_time_wib", "")):
        a, b = A[k], B[k]
        if a["status"] in ("pending", "expired") or b["status"] in ("pending", "expired"):
            continue
        matched += 1
        a_sl = a["status"] == "closed" and a.get("close_reason") == "sl"
        b_sl = b["status"] == "closed" and b.get("close_reason") == "sl"
        item = {"symbol": a["symbol"], "direction": a["direction"],
                "signal_time_wib": a.get("signal_time_wib"),
                "base_sl": a["sl"], "var_sl": b["sl"],
                "base_close_wib": a.get("close_time_wib"),
                "var_close_wib": b.get("close_time_wib"),
                "base_status": a["status"], "base_close_reason": a.get("close_reason"),
                "base_outcome_R": a.get("outcome_R"),
                "var_status": b["status"], "var_close_reason": b.get("close_reason"),
                "var_outcome_R": b.get("outcome_R")}
        if a_sl and not b_sl:
            if b["status"] == "open":
                last = last_close(b["instId"])
                r = ((last["c"] - b["entry"]) / b["risk"] if b["direction"] == "long"
                     else (b["entry"] - last["c"]) / b["risk"])
                item["var_unrealized_R"] = round(r, 2)
                item["var_last_price"] = last["c"]
            saved.append(item)
        elif a_sl and b_sl:
            both_sl.append(item)
        elif (not a_sl) and b_sl:
            reverse.append(item)
    return {"base_label": base_label, "var_label": var_label, "matched": matched,
            "saved": saved, "both_sl": both_sl, "reverse": reverse}


def main():
    blocked = load_blocked()
    results = []
    for b in blocked:
        try:
            res = simulate(b)
        except Exception as e:  # noqa: BLE001
            res = dict(b, status="error", note=f"exception: {e}")
        res["baseline"] = baseline_crosscheck(res) if "symbol" in res else None
        results.append(res)
    now = datetime.now(WIB)
    closed = [r for r in results if r["status"] == "closed"]
    open_ = [r for r in results if r["status"] == "open"]
    expired = [r for r in results if r["status"] == "expired"]
    errors = [r for r in results if r["status"] == "error"]
    total_closed_R = round(sum(r.get("result_R", 0) for r in closed), 2)
    sl_cmp = [
        compare_sl_pair(os.path.join(os.path.dirname(WORKDIR), "mk-method",
                                     "paper_ledger.json"),
                        os.path.join(os.path.dirname(WORKDIR), "mk-method-sl05atr",
                                     "paper_ledger.json"),
                        "#1 baseline", "#3 SL 0.5ATR"),
        compare_sl_pair(os.path.join(WORKDIR, "paper_ledger.json"),
                        os.path.join(os.path.dirname(WORKDIR), "mk-method-mtf-sl05atr",
                                     "paper_ledger.json"),
                        "#2 MTF", "#4 MTF + SL 0.5ATR"),
    ]
    with open(os.path.join(WORKDIR, "blocked_rekap.json"), "w") as f:
        json.dump({"updated_wib": now.isoformat(), "results": results,
                   "sl_comparison": sl_cmp}, f, indent=1)

    def fmt_price(x):
        return f"{x:.6g}"

    lines = [f"# Rekap sementara — sinyal 15M yang diblokir filter MTF",
             "",
             f"Diperbarui: {now.strftime('%Y-%m-%d %H:%M WIB')} | "
             f"Total kandidat terblokir: {len(results)} | "
             f"Sudah close: {len(closed)} (TP {sum(1 for r in closed if r['outcome'] == 'TP1')}, "
             f"SL {sum(1 for r in closed if r['outcome'] == 'SL')}) | "
             f"Masih ongoing: {len(open_)} | Tidak terisi: {len(expired)}",
             f"Total R (yang sudah close): **{total_closed_R:+.2f}R**",
             "",
             "Metode: counterfactual baseline method #1 — entry = close candle sinyal, "
             "SL baseline (EMA21 / low-high candle), TP1 2R. Fill limit 1 jam, SL dicek "
             "dulu tiap candle (SL menang bila satu candle kena keduanya), timeout 48 jam. "
             "Data: OKX USDT perps 15M. Kandidat diambil dari runs/*.json MTF.",
             ""]
    if closed:
        lines += ["## Sudah close", ""]
        for r in closed:
            bl = ""
            if r.get("baseline"):
                bl = (f" | Baseline #1: {r['baseline']['ledger_status']} "
                      f"({r['baseline'].get('outcome_R')}R, {r['baseline'].get('close_reason')})")
            lines.append(
                f"- **{r['symbol']} {r['side'].upper()}** — sinyal {r.get('signal_time_wib')} WIB "
                f"(run {r['run_id']}, MTF dist {r.get('mtf_dist_pct'):+.3f}%) | "
                f"entry {fmt_price(r['entry'])} SL {fmt_price(r['sl'])} TP1 {fmt_price(r['tp1'])} | "
                f"**{r['outcome']} {r['result_R']:+.2f}R** @ {fmt_price(r['exit_price'])} "
                f"({r['exit_time_wib']} WIB){bl}")
        lines.append("")
    if open_:
        lines += ["## Masih ongoing", ""]
        for r in open_:
            bl = ""
            if r.get("baseline"):
                bl = (f" | Baseline #1: {r['baseline']['ledger_status']} "
                      f"({r['baseline'].get('outcome_R')}R, {r['baseline'].get('close_reason')})")
            lines.append(
                f"- **{r['symbol']} {r['side'].upper()}** — sinyal {r.get('signal_time_wib')} WIB "
                f"(run {r['run_id']}, MTF dist {r.get('mtf_dist_pct'):+.3f}%) | "
                f"entry {fmt_price(r['entry'])} SL {fmt_price(r['sl'])} TP1 {fmt_price(r['tp1'])} | "
                f"harga terakhir {fmt_price(r['last_price'])} ({r['last_time_wib']} WIB) | "
                f"**unrealized {r['unrealized_R']:+.2f}R** | jarak ke SL {r['dist_to_sl_R']}R, "
                f"ke TP1 {r['dist_to_tp1_R']}R{bl}")
        lines.append("")
    if expired:
        lines += ["## Tidak terisi (limit tidak tersentuh 1 jam)", ""]
        for r in expired:
            lines.append(
                f"- **{r['symbol']} {r['side'].upper()}** — sinyal {r.get('signal_time_wib')} WIB "
                f"(run {r['run_id']}) | entry {fmt_price(r['entry'])} SL {fmt_price(r['sl'])} "
                f"TP1 {fmt_price(r['tp1'])}")
        lines.append("")
    if errors:
        lines += ["## Gagal diverifikasi", ""]
        for r in errors:
            lines.append(f"- **{r['symbol']} {r['side'].upper()}** — {r.get('note')}")
        lines.append("")
    lines += ["## Perbandingan SL: baseline vs SL 0.5ATR", "",
              "Pasangan sinyal yang sama di dua ledger yang hanya beda SL. "
              "'Diselamatkan' = baseline kena SL (-1R) tapi varian SL-lebar tidak kena SL. "
              "Keduanya kena SL = SL lebar hanya menunda, tetap -1R. "
              "'Kebalikan' = baseline lolos tapi varian kena SL (SL lebar merugikan).",
              ""]
    for cmp_ in sl_cmp:
        saved, both_sl, reverse = cmp_["saved"], cmp_["both_sl"], cmp_["reverse"]
        lines.append(f"### {cmp_['base_label']} vs {cmp_['var_label']} "
                     f"({cmp_['matched']} pasangan)")
        lines.append(f"- Diselamatkan SL lebar: **{len(saved)}** | "
                     f"Keduanya kena SL: **{len(both_sl)}** | "
                     f"Kebalikan (varian kena SL, baseline tidak): **{len(reverse)}**")
        for s in saved:
            if s["var_status"] == "open":
                var_now = (f"masih open, unrealized "
                           f"{s.get('var_unrealized_R', 0):+.2f}R "
                           f"(harga {fmt_price(s['var_last_price'])})")
            else:
                var_now = (f"{s['var_status']} {s.get('var_close_reason')} "
                           f"({s.get('var_outcome_R')}R @ {s.get('var_close_wib')} WIB)")
            lines.append(
                f"- DISELAMATKAN **{s['symbol']} {s['direction'].upper()}** — sinyal "
                f"{s['signal_time_wib']} WIB | baseline SL {fmt_price(s['base_sl'])} "
                f"kena {s['base_close_wib']} WIB (-1R) | varian SL {fmt_price(s['var_sl'])}: "
                f"{var_now}")
        for s in both_sl:
            lines.append(
                f"- Keduanya SL **{s['symbol']} {s['direction'].upper()}** — sinyal "
                f"{s['signal_time_wib']} WIB | baseline {s['base_close_wib']} WIB, "
                f"varian {s['var_close_wib']} WIB")
        for s in reverse:
            lines.append(
                f"- KEBALIKAN **{s['symbol']} {s['direction'].upper()}** — sinyal "
                f"{s['signal_time_wib']} WIB | baseline {s['base_status']} "
                f"({s.get('base_close_reason')}, {s.get('base_outcome_R')}R), "
                f"varian SL {s['var_close_wib']} WIB")
        lines.append("")
    with open(os.path.join(WORKDIR, "BLOCKED-REKAP.md"), "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
