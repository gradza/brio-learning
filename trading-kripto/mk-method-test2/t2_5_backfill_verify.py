#!/usr/bin/env python3
"""Verifikasi backfill T2-5 (scan 1 jam vs scan 15 menit).

Keputusan Melatix 28 Nov 10:47 WIB: scan tiap 1 jam, backfill penuh.
Klaim yang diverifikasi: ledger 1 jam IDENTIK dengan ledger 15 menit,
karena tiap run memproses SEMUA candle 15M yang close sejak run terakhir
secara berurutan (accept_from_ts = candle terakhir run sebelumnya), dan
replay adalah fungsi deterministik dari jendela candle (accept_from_ts
hanya memfilter emisi event, bukan state machine-nya).

Tes:
 1. Sintetis arm sempit: event+blocked dari 1x replay (accept_from=-1)
    == gabungan replay per 4 candle (simulasi scan 1 jam)
    == gabungan replay per 1 candle (simulasi scan 15 menit).
 2. Sama untuk arm luas.
 3. Frozen interval: posisi yang SUDAH close (close_ts terisi) hanya
    membekukan [fill_ts, close_ts]; posisi open membekukan sampai sekarang.
    (Ini yang membuat monitoring SEBELUM replay di run_scan penting:
    posisi yang close di tengah jeda 1 jam tidak boleh membekukan pola
    setelah close-nya.)
 4. Data nyata (OKX, 10 simbol): kesetaraan yang sama pada candle asli.

Jalankan:  python3 t2_5_backfill_verify.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "fvg-backtest"))
import t2_5_engine as E
import t2_5_selfcheck as S


def _evset(evs):
    return {(e["direction"], e["signal_ts"], round(e["entry"], 6),
             round(e["sl"], 6), round(e["tp"], 6)) for e in evs}


def _blset(bls):
    return {(b["direction"], b["signal_ts"], b["reason"]) for b in bls}


def _equiv(replay_fn, prep, use_h1, n, label):
    """Bandingkan: 1x penuh vs langkah 4 candle vs langkah 1 candle."""
    evs_all, bls_all = replay_fn(prep, use_h1, [], -1)
    set_all = (_evset(evs_all), _blset(bls_all))
    c15 = prep["c15"]
    for step, name in ((4, "1 jam"), (1, "15 menit")):
        evs_u, bls_u = [], []
        for k in range(0, n, step):
            acc = c15[k]["ts"] if k > 0 else -1
            evs, bls = replay_fn(prep, use_h1, [], acc)
            evs_u.extend(evs)
            bls_u.extend(bls)
        got = (_evset(evs_u), _blset(bls_u))
        ok = got == set_all
        print(f"[{'OK ' if ok else 'FAIL'}] {label} {name}: "
              f"{len(set_all[0])} event, {len(set_all[1])} blocked "
              f"(gabungan {len(got[0])} event, {len(got[1])} blocked)")
        if not ok:
            print(f"       penuh={set_all}\n       {name}={got}")
            return False
    return True


def main():
    ok = True
    # --- 1. sintetis arm sempit (pola valid + fill + TP)
    h4, h1, c15 = S.narrow_arrays(after="fill_tp")
    prep = E.prepare_symbol(h4, h1, c15)
    ok &= _equiv(E.replay_narrow, prep, False, len(c15), "narrow N-5b")
    ok &= _equiv(E.replay_narrow, prep, True, len(c15), "narrow N-5b+1H")
    # --- 2. sintetis arm luas (pola valid + fill + TP)
    h4, h1, c15 = S.broad_arrays(after="fill_tp")
    prep = E.prepare_symbol(h4, h1, c15)
    ok &= _equiv(E.replay_broad, prep, False, len(c15), "broad B-5d")
    ok &= _equiv(E.replay_broad, prep, True, len(c15), "broad B-5d+1H")
    # --- 3. frozen interval: close membatasi, open tidak
    t0, t1, t2 = 1000, 2000, 3000
    f_closed = [(t0, t1)]
    f_open = [(t0, None)]
    c1 = (not E._in_frozen(f_closed, t2)) and E._in_frozen(f_closed, t1) \
        and E._in_frozen(f_closed, t0)
    c2 = E._in_frozen(f_open, t2) and E._in_frozen(f_open, t1)
    print(f"[{'OK ' if c1 and c2 else 'FAIL'}] frozen interval: "
          f"closed=[{t0},{t1}] membeku s.d. close saja; "
          f"open=[{t0},..] membeku sampai sekarang")
    ok &= c1 and c2
    # --- 4. data nyata OKX (10 simbol): kesetaraan replay
    try:
        import test2_engine as T2
        snap = T2.load_universe()
        syms = [s["symbol"] for s in snap["symbols"][:10]]
        n_ev = 0
        for sym in syms:
            inst = f"{sym}-USDT-SWAP"
            c15 = T2.fetch_candles(inst, bar="15m", limit=300)
            h1 = T2.fetch_candles(inst, bar="1H", limit=100)
            h4 = T2.fetch_candles(inst, bar="4H", limit=200)
            prep = E.prepare_symbol(h4, h1, c15)
            for fn, use_h1, label in ((E.replay_narrow, False, "N-5b"),
                                      (E.replay_broad, False, "B-5d")):
                evs_all, _ = fn(prep, use_h1, [], -1)
                n_ev += len(evs_all)
                evs_u = []
                for k in range(0, len(c15), 4):
                    acc = c15[k]["ts"] if k > 0 else -1
                    evs, _ = fn(prep, use_h1, [], acc)
                    evs_u.extend(evs)
                if _evset(evs_u) != _evset(evs_all):
                    print(f"[FAIL] data nyata {sym} {label}: "
                          f"1 jam != penuh")
                    ok = False
        print(f"[{'OK ' if ok else 'FAIL'}] data nyata OKX ({len(syms)} "
              f"simbol): replay 1 jam == replay penuh "
              f"({n_ev} event di jendela 75 jam)")
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] data nyata: {e!r}")
        ok = False
    print(f"[t2-5 backfill] {'LOLOS' if ok else 'GAGAL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
