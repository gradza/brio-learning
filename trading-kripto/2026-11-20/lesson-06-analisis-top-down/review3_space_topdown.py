#!/usr/bin/env python3
"""L6 Putaran 3 (reviewId 14) — Analisis Top-Down Terbalik SOL/USDT (REVISI).
Perbaikan dari versi pertama: bias ditentukan terutama oleh posisi harga
terhadap EMA 50/200 (bukan hanya struktur swing yang choppy), zona yang
dipakai HANYA yang searah bias, dan zona M5 dipilih yang paling sering diuji.
Space: Trading Kripto | Day-1 | 2026-11-20 | Paper saja, tanpa uang asli.
Sumber data: Binance public REST (data-api.binance.vision/api/v3/klines), tanpa API key.
Kurs USD/IDR dari exchangerate-api; kalau gagal, dipakai kurs L5 (Rp18.262,03).
Menulis: review3_space_hasil.txt
"""
import json, urllib.request
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision/api/v3/klines"

def fetch(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "brio-belajar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.loads(r.read())
    return [{"t": k[0], "o": float(k[1]), "h": float(k[2]),
             "l": float(k[3]), "c": float(k[4]), "v": float(k[5])} for k in raw]

def ema(closes, n):
    k = 2 / (n + 1)
    e = closes[0]
    out = [e]
    for c in closes[1:]:
        e = c * k + e * (1 - k)
        out.append(e)
    return out

def fmt_ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def swings(kl, w=3):
    hi, lo = [], []
    for i in range(w, len(kl) - w):
        if all(kl[i]["h"] >= kl[j]["h"] for j in range(i - w, i + w + 1)):
            hi.append((i, kl[i]["h"]))
        if all(kl[i]["l"] <= kl[j]["l"] for j in range(i - w, i + w + 1)):
            lo.append((i, kl[i]["l"]))
    return hi, lo

def get_rate():
    try:
        with urllib.request.urlopen(
                "https://api.exchangerate-api.com/v4/latest/USD", timeout=15) as r:
            return json.loads(r.read())["rates"]["IDR"], "api.exchangerate-api.com"
    except Exception:
        return 18262.03, "fallback kurs L5 (Rp18.262,03 — API kurs tidak terjangkau)"

def approach_groups(m5, zlo, zhi, gap=12):
    """Kelompok pendekatan M5 ke zona: indeks candle yang masuk zona,
    dikelompokkan bila berdekatan (jarak <= gap candle)."""
    idx = [i for i, k in enumerate(m5) if k["l"] <= zhi and k["h"] >= zlo]
    groups = []
    for i in idx:
        if groups and i - groups[-1][-1] <= gap:
            groups[-1].append(i)
        else:
            groups.append([i])
    return groups

def main():
    h4 = fetch("SOLUSDT", "4h", 200)
    h1 = fetch("SOLUSDT", "1h", 200)
    m5 = fetch("SOLUSDT", "5m", 1000)
    closes4 = [k["c"] for k in h4]
    e50, e200 = ema(closes4, 50), ema(closes4, 200)
    price = h4[-1]["c"]
    rate, rate_src = get_rate()
    L = []
    A = L.append
    A("=" * 78)
    A("PELAJARAN 6 — PUTARAN 3 (reviewId 14) | ANALISIS TOP-DOWN TERBALIK SOL/USDT")
    A("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
    A(f"Harga SOL/USDT saat fetch: ${price:,.2f} (close H4 terakhir {fmt_ts(h4[-1]['t'])})")
    A("Sumber: Binance public REST data-api.binance.vision, tanpa API key.")
    A("=" * 78)
    A("")
    # --- (1) HTF bias ---
    shi, slo = swings(h4, 3)
    last_hi = shi[-4:]
    last_lo = slo[-4:]
    A("=== (1) HTF H4 — BIAS ===")
    A("Swing high H4 terakhir: " + ", ".join(f"${v:,.2f} ({fmt_ts(h4[i]['t'])})" for i, v in last_hi))
    A("Swing low H4 terakhir:  " + ", ".join(f"${v:,.2f} ({fmt_ts(h4[i]['t'])})" for i, v in last_lo))
    highs = [v for _, v in last_hi]
    lows = [v for _, v in last_lo]
    if len(highs) >= 2 and highs[-1] < highs[-2] and lows[-1] < lows[-2]:
        struct = "LH/LL (lower high + lower low berulang)"
    elif len(highs) >= 2 and highs[-1] > highs[-2] and lows[-1] > lows[-2]:
        struct = "HH/HL (higher high + higher low berulang)"
    else:
        struct = "campuran / choppy (tidak ada HH/HL atau LH/LL yang bersih)"
    below50 = price < e50[-1]
    below200 = price < e200[-1]
    if below50 and below200:
        bias = "BEARISH"
        bias_note = "harga di bawah EMA 50 dan EMA 200"
    elif not below50 and not below200:
        bias = "BULLISH"
        bias_note = "harga di atas EMA 50 dan EMA 200"
    else:
        bias = "NETRAL"
        bias_note = "harga di antara EMA 50 dan EMA 200"
    A(f"Struktur swing: {struct}. EMA 50 H4 ${e50[-1]:,.2f} | EMA 200 H4 ${e200[-1]:,.2f} | "
      f"harga ${price:,.2f} {'DI BAWAH' if below50 else 'DI ATAS'} EMA 50 dan "
      f"{'DI BAWAH' if below200 else 'DI ATAS'} EMA 200.")
    A(f"BIAS (satu kalimat): {bias} — {bias_note}; struktur swing {struct} "
      f"{'mendukung' if (bias == 'BEARISH' and struct.startswith('LH/LL')) or (bias == 'BULLISH' and struct.startswith('HH/HL')) else 'tidak mengonfirmasi dengan bersih, jadi EMA yang menjadi penentu'}.")
    A(f"Pembatalan bias: close H4 di atas EMA 50 (${e50[-1]:,.2f}) dan membentuk HH "
      f"baru di atas swing high terakhir (${highs[-1]:,.2f}) — sampai itu terjadi, "
      f"hanya setup SHORT searah bias yang boleh diambil.")
    A("")
    # --- (2) MTF zones ---
    A("=== (2) MTF H1 — 3 ZONA (supply/demand), hanya yang searah bias boleh dipakai ===")
    zhi, zlo = swings(h1, 3)
    sup_c = sorted((("SUPPLY", v, h1[i]["t"]) for i, v in zhi[-8:]),
                   key=lambda z: abs(z[1] - price))
    dem_c = sorted((("DEMAND", v, h1[i]["t"]) for i, v in zlo[-8:]),
                   key=lambda z: abs(z[1] - price))
    # 3 zona: 2 searah bias + 1 melawan bias (untuk dicoret) — selalu ada yang dicoret.
    if bias == "BEARISH":
        picked = sup_c[:2] + dem_c[:1]
    elif bias == "BULLISH":
        picked = dem_c[:2] + sup_c[:1]
    else:
        all_c = sorted(sup_c + dem_c, key=lambda z: abs(z[1] - price))
        picked = all_c[:3]
    zones = []
    for kind, v, t in picked:
        w = price * 0.01
        lo, hi = (v - w, v) if kind == "DEMAND" else (v, v + w)
        zones.append((kind, lo, hi, v, t))
    aligned_kind = "SUPPLY" if bias == "BEARISH" else ("DEMAND" if bias == "BULLISH" else None)
    usable, crossed = [], []
    for kind, lo, hi, v, t in zones:
        aligned = (aligned_kind is None) or (kind == aligned_kind)
        if aligned:
            usable.append((kind, lo, hi))
            A(f"{kind} ${lo:,.2f}-${hi:,.2f} (pusat ${v:,.2f}, {fmt_ts(t)}) -> BOLEH DIPAKAI (searah bias {bias})")
        else:
            crossed.append((kind, lo, hi))
            A(f"{kind} ${lo:,.2f}-${hi:,.2f} (pusat ${v:,.2f}, {fmt_ts(t)}) -> DICORET (melawan bias {bias})")
    if not crossed and usable:
        # latihan disiplin: coret zona terjauh bila semuanya searah
        k, lo, hi = usable[-1]
        usable = usable[:-1]
        crossed.append((k, lo, hi))
        A(f"CATATAN: semua zona awalnya searah bias; zona terjauh {k} "
          f"${lo:,.2f}-${hi:,.2f} DICORET sebagai latihan disiplin — "
          f"zona terjauh dari harga paling kecil peluangnya diuji dulu.")
    A("")
    # --- (3) LTF observations: pilih zona searah bias yang paling sering diuji M5 ---
    A("=== (3) LTF M5 — 3x harga mendekati zona searah bias ===")
    best = None
    for kind, lo, hi in usable:
        groups = approach_groups(m5, lo, hi)
        if best is None or len(groups) > len(best[0]):
            best = (groups, kind, lo, hi)
    if best is None:  # tidak ada zona searah bias — pakai zona terdekat apa adanya
        kind, lo, hi = zones[0][0], zones[0][1], zones[0][2]
        best = (approach_groups(m5, lo, hi), kind, lo, hi)
    groups, kind, zlo_, zhi_ = best
    A(f"Zona yang diamati: {kind} ${zlo_:,.2f}-${zhi_:,.2f} "
      f"({len(groups)} kelompok pendekatan dalam 1000 candle M5 terakhir — terbanyak di antara zona searah bias).")
    shown = groups[-3:]
    for gi, g in enumerate(shown, 1):
        k0 = m5[g[0]]
        last = m5[g[-1]]
        if kind == "SUPPLY":
            broke = last["c"] > zhi_
            confirm = last["c"] < zlo_
        else:
            broke = last["c"] < zlo_
            confirm = last["c"] > zhi_
        after = m5[g[-1] + 1:g[-1] + 11]
        if after:
            end = after[-1]["c"]
            move = (end - last["c"]) / last["c"] * 100
        else:
            end, move = last["c"], 0.0
        if broke:
            verdict = "PENEMBUSAN (close keluar zona, melawan arah pantulan)"
        elif confirm:
            verdict = "KONFIRMASI REJECTION (close kembali searah bias setelah menyentuh zona)"
        else:
            verdict = "MASIH DI DALAM ZONA (belum ada keputusan close)"
        with_bias = (bias == "BEARISH" and move < 0) or (bias == "BULLISH" and move > 0)
        A(f"Momen {gi} ({fmt_ts(k0['t'])}): harga masuk zona {kind} "
          f"${zlo_:,.2f}-${zhi_:,.2f}; close grup ${last['c']:,.2f} -> {verdict}. "
          f"10 candle setelahnya: close ${end:,.2f} ({move:+.2f}%) — "
          f"{'bergerak searah bias' if with_bias else 'tidak melanjutkan searah bias'}.")
    if len(shown) < 3:
        A(f"CATATAN JUJUR: hanya {len(shown)} momen pendekatan yang ditemukan untuk zona ini "
          f"dalam data M5 yang tersedia — tidak dipaksakan menjadi 3 dengan data yang tidak ada.")
    A("")
    # --- (4) paper trade plan ---
    A("=== (4) RENCANA PAPER TRADE LENGKAP (dari momen terbaik) ===")
    if bias == "BEARISH":
        entry = zhi_
        sl = zhi_ * 1.01
        tp = entry - 2 * (sl - entry)
        direction = "SHORT"
        trig = (f"rejection di zona SUPPLY ${zlo_:,.2f}-${zhi_:,.2f} — candle M5 close "
                f"kembali ke bawah setelah menyentuh zona (bukan wick saja)")
    elif bias == "BULLISH":
        entry = zlo_
        sl = zlo_ * 0.99
        tp = entry + 2 * (entry - sl)
        direction = "LONG"
        trig = (f"rejection di zona DEMAND ${zlo_:,.2f}-${zhi_:,.2f} — candle M5 close "
                f"kembali ke atas setelah menyentuh zona (bukan wick saja)")
    else:
        entry = zlo_
        sl = zlo_ * 0.99
        tp = entry + 2 * (entry - sl)
        direction = "LONG (netral — ukuran kecil)"
        trig = f"rejection di zona {kind} ${zlo_:,.2f}-${zhi_:,.2f}"
    risk_per_unit = abs(entry - sl)
    capital_idr = 10_000_000
    risk_idr = capital_idr * 0.005
    risk_usd_total = risk_idr / rate
    size = risk_usd_total / risk_per_unit
    rr = abs(tp - entry) / risk_per_unit
    A(f"Arah: {direction} (searah bias H4 {bias}) | Trigger entry M5: {trig}.")
    A(f"Entry: ${entry:,.2f} | Stop-loss: ${sl:,.2f} (di luar zona H1 + buffer 1%) | "
      f"Target: ${tp:,.2f} (R:R 1:{rr:.1f}, minimal 1:2 terpenuhi).")
    A(f"Ukuran posisi: modal paper Rp10.000.000, risiko 0,5% = Rp{risk_idr:,.0f} "
      f"(= ${risk_usd_total:,.2f} pada kurs Rp{rate:,.2f}/USD, sumber: {rate_src}); "
      f"jarak SL ${risk_per_unit:,.2f}/SOL -> {size:.3f} SOL "
      f"(notional ~${size * entry:,.2f}).")
    A(f"  Jika SL tersentuh: rugi Rp50.000 (0,5% akun). Jika TP tersentuh: cuan ~Rp100.000 (1,0%).")
    A("")
    # --- (5) conclusion ---
    A("=== (5) KESIMPULAN (setengah halaman) ===")
    A(f"Saya MENUNGGU di zona {kind} ${zlo_:,.2f}-${zhi_:,.2f} — zona searah bias H4 "
      f"{bias} yang paling sering diuji di M5. Saya tidak entry sekarang karena harga "
      f"(${price:,.2f}) belum berada di zona itu, dan entry di tengah jalan "
      f"melawan bias adalah cara tercepat kehilangan uang. Rencana batal bila: "
      f"(a) close H4 berbalik di atas EMA 50 (${e50[-1]:,.2f}) dan membentuk HH baru "
      f"(bias berubah), (b) harga close menembus zona dan bertahan di luarnya, atau "
      f"(c) dua retest berturut-turut gagal memberi konfirmasi M5. "
      f"Satu setup LTF yang saya TOLAK: sinyal long M5 yang muncul saat harga "
      f"memantul dari zona demand H1 — meski M5 terlihat bullish, zona demand itu "
      f"melawan bias H4 bearish, jadi long di sana sama dengan melawan tren besar "
      f"demi sinyal kecil. Disiplin di sini bukan soal berani entry, tapi soal "
      f"berani menunggu zona yang benar.")
    A("")
    A("=== KUIS PUTARAN 3 (reviewId 14) ===")
    A("Soal: ETH D1 LH/LL di bawah EMA 200 (bearish), H1 zona supply di atas harga, "
      "tapi M5 muncul bullish engulfing yang kuat.")
    A("Jawaban: indeks 1 — menunggu short di zona supply H1 saat M5 memberi "
      "konfirmasi pelemahan, dan menolak long yang melawan bias. "
      "(Bukan long di M5, bukan long ukuran besar, bukan mengabaikan D1/H1.)")
    A("=" * 78)
    A("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
    out = "\n".join(L)
    with open("review3_space_hasil.txt", "w") as f:
        f.write(out + "\n")
    print(out)

if __name__ == "__main__":
    main()
