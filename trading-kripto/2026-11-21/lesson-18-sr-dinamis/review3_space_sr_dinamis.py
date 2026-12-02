#!/usr/bin/env python3
"""
L18 S/R Dinamis: Trendline dan Channel — PUTARAN 3 RESMI (reviewId 37),
Trading Kripto 2026-11-21.
Data nyata: klines publik Binance SOL/USDT H1 (200 candle, 2026-11-12 20:00 s/d
2026-11-21 03:00 UTC) + SOL/USDT H4 (200 candle, 2026-10-18 20:00 s/d
2026-11-21 00:00 UTC, untuk perbandingan arah).
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, sama seperti putaran 2 agar hasil bisa dibandingkan):
- Swing low/high: candle i yang low/high-nya ekstrem vs 2 candle di kiri dan
  2 di kanan (window +-2, sama seperti L10).
- Trendline naik: dipilih dari TIGA swing low BERURUTAN yang low-nya makin
  tinggi. Garis = kuadrat terkecil (least squares) melalui ketiga titik.
  Syarat valid: tidak ada satu pun candle antara anchor-1 dan anchor-3 yang
  MENUTUP di bawah garis (minus toleransi 0,05 USDT). Dari semua triple yang
  memenuhi syarat, dipilih yang residual maksimumnya paling kecil (ketiga titik
  paling segaris).
- Garis channel atas: paralel dengan garis bawah, digeser ke atas melalui swing
  high TERTINGGI yang terjadi antara anchor-1 dan candle pertama yang menutup
  di bawah garis bawah (jebol). Offset = high jangkar - nilai garis bawah di idx itu.
- Garis tengah channel: tepat di tengah antara garis bawah dan garis atas:
  M(i) = (L(i) + U(i)) / 2.
- Sentuhan garis bawah/atas (dihitung sejak anchor-3 sampai jebol):
  candle MENYENTUH bila low/high mencapai garis dalam toleransi +-0,3% dan
  tidak terjun lebih dari 1,5% menembusnya.
    - "hanya wick" : close kembali ke dalam channel (pantulan).
    - "close-break": close di luar garis (garis jebol).
  Penghitungan sentuhan BERHENTI pada close-break pertama garis bawah
  (channel dinyatakan mati).
- Sentuhan garis tengah: candle MENYENTUH bila range candle MEMOTONG garis
  tengah (low <= M <= high) atau high/low-nya dalam 0,3% dari M.
    - "pantulan naik": close sebelumnya di bawah M, close candle ini di atas M
      (harga menembus ke atas lalu bertahan) atau low menyentuh M lalu close di atas M.
    - "pantulan turun": kebalikannya (close di bawah M setelah menyentuh dari atas).
    - "close menembus": close melintasi M tanpa kembali (dihitung sebagai tembus, bukan pantulan).
  Klasifikasi sederhana yang dipakai skrip: sentuhan tengah dicatat sebagai
  "close di atas M" / "close di bawah M" beserta sisi asal (close candle
  sebelumnya), sehingga pantulan vs tembus bisa dibedakan.
- False breakout: candle yang wick-nya menembus garis tetapi close-nya kembali
  ke dalam channel.
- Akun paper nominal: 10.000 USDT. Risiko 0,5% = 50 USDT per simulasi.
"""
import json, datetime, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

def load(name):
    raw = json.load(open(os.path.join(DATA, name)))
    return [(c[0], float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5])) for c in raw]

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

def swings(C, w=2):
    sh, sl = [], []
    for i in range(w, len(C) - w):
        if all(C[i][2] >= C[j][2] for j in range(i - w, i + w + 1)) and C[i][2] > C[i-1][2] and C[i][2] > C[i+1][2]:
            sh.append(i)
        if all(C[i][3] <= C[j][3] for j in range(i - w, i + w + 1)) and C[i][3] < C[i-1][3] and C[i][3] < C[i+1][3]:
            sl.append(i)
    return sh, sl

def lsq(pts):
    n = len(pts)
    sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0] ** 2 for p in pts); sxy = sum(p[0] * p[1] for p in pts)
    m = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    b = (sy - m * sx) / n
    return m, b

def best_rising_triple(C, sl):
    cands = []
    for k in range(len(sl) - 2):
        a, b, c = sl[k], sl[k + 1], sl[k + 2]
        la, lb, lc = C[a][3], C[b][3], C[c][3]
        if not (la < lb < lc):
            continue
        m, bb = lsq([(a, la), (b, lb), (c, lc)])
        resid = max(abs(L - (m * i + bb)) for i, L in [(a, la), (b, lb), (c, lc)])
        viol = [i for i in range(a, c + 1) if C[i][4] < m * i + bb - 0.05]
        if viol:
            continue
        cands.append((resid, (a, b, c), m, bb))
    cands.sort(key=lambda x: x[0])
    return cands

def analyse_channel(C, sh, sl, label):
    cands = best_rising_triple(C, sl)
    if not cands:
        return dict(label=label, ok=False, cands=[])
    resid, (a, b, c), m, bb = cands[0]
    L = lambda i: m * i + bb
    break_idx = None
    for i in range(c + 1, len(C)):
        if C[i][4] < L(i):
            break_idx = i
            break
    end = break_idx if break_idx is not None else len(C) - 1
    touches_lo, false_bo = [], None
    for i in range(c + 1, end + 1):
        li = L(i)
        low, cl = C[i][3], C[i][4]
        if low <= li * 1.003 and low >= li * 0.985:
            kind = "wick saja (pantulan)" if cl > li else "CLOSE-BREAK"
            vol_avg = sum(C[j][5] for j in range(max(0, i - 5), i)) / max(1, len(range(max(0, i - 5), i)))
            touches_lo.append((i, li, low, cl, kind, C[i][5], vol_avg))
            if false_bo is None and low < li and cl > li:
                false_bo = (i, li, low, cl)
        elif low < li * 0.985 and cl > li and false_bo is None:
            false_bo = (i, li, low, cl)
    hi_candidates = [i for i in sh if a <= i <= end]
    anchor_hi = max(hi_candidates, key=lambda i: C[i][2]) if hi_candidates else None
    offset = C[anchor_hi][2] - L(anchor_hi) if anchor_hi is not None else None
    U = (lambda i: L(i) + offset) if offset is not None else None
    M = (lambda i: (L(i) + U(i)) / 2) if offset is not None else None
    touches_hi, post_break_hi = [], []
    if U is not None:
        for i in range(anchor_hi + 1, len(C)):
            ui = U(i)
            high, cl = C[i][2], C[i][4]
            if high >= ui * 0.997 and high <= ui * 1.015:
                kind = "wick saja (pantulan)" if cl < ui else "CLOSE-BREAK"
                if break_idx is None or i <= break_idx:
                    touches_hi.append((i, ui, high, cl, kind))
                    if cl > ui:
                        break
                else:
                    post_break_hi.append((i, ui, high, cl, kind))
    # Sentuhan garis TENGAH sejak anchor-3 s/d jebol garis bawah.
    touches_mid = []
    if M is not None:
        for i in range(c + 1, end + 1):
            mi = M(i)
            low, high, cl = C[i][3], C[i][2], C[i][4]
            prev_cl = C[i - 1][4]
            if low <= mi <= high or abs(low - mi) <= mi * 0.003 or abs(high - mi) <= mi * 0.003:
                if prev_cl < mi and cl > mi:
                    kind = "tembus ke atas (close di atas M, datang dari bawah)"
                elif prev_cl > mi and cl < mi:
                    kind = "tembus ke bawah (close di bawah M, datang dari atas)"
                elif cl > mi:
                    kind = "pantulan naik (low menyentuh M, close di atas M)"
                else:
                    kind = "pantulan turun (high menyentuh M, close di bawah M)"
                touches_mid.append((i, mi, low, high, cl, kind))
    # Observasi garis atas SETELAH channel mati (bukan sentuhan channel):
    # cari close-break di atas garis atas di seluruh data setelah jangkar.
    upper_closebreak = None
    if U is not None:
        for i in range(anchor_hi + 1, len(C)):
            if C[i][4] > U(i):
                upper_closebreak = (i, U(i), C[i][4])
                break
    return dict(label=label, ok=True, cands=cands, anchors=(a, b, c), m=m, b=bb,
                resid=resid, break_idx=break_idx, end=end, touches_lo=touches_lo,
                false_bo=false_bo, anchor_hi=anchor_hi, offset=offset,
                touches_hi=touches_hi, post_break_hi=post_break_hi,
                touches_mid=touches_mid, upper_closebreak=upper_closebreak, L=L, U=U, M=M)

out = []
def p(s=""):
    out.append(s)
    print(s)

H1 = load("solusdt_1h.json")
H4 = load("solusdt_4h.json")
p("L18 S/R DINAMIS: TRENDLINE & CHANNEL — PUTARAN 3 RESMI (reviewId 37)")
p("Data H1: SOL/USDT, %d candle, %s s/d %s UTC | close terakhir %.2f"
  % (len(H1), ts(H1[0][0]), ts(H1[-1][0]), H1[-1][4]))
p("Data H4: SOL/USDT, %d candle, %s s/d %s UTC | close terakhir %.2f"
  % (len(H4), ts(H4[0][0]), ts(H4[-1][0]), H4[-1][4]))
p("")

sh1, sl1 = swings(H1)
p("H1: total swing high %d, swing low %d" % (len(sh1), len(sl1)))
r1 = analyse_channel(H1, sh1, sl1, "H1")

p("=== 1) CHANNEL NAIK H1 LENGKAP — TRENDLINE DARI TIGA SWING LOW ===")
p("Kandidat triple valid (berurutan, naik, tanpa close di bawah garis antar anchor), 5 residual terkecil:")
for resid, (a, b, c), m, bb in r1["cands"][:5]:
    p("  resid %.3f | idx %d low %.2f (%s) -> %d low %.2f (%s) -> %d low %.2f (%s) | slope %.4f"
      % (resid, a, H1[a][3], ts(H1[a][0]), b, H1[b][3], ts(H1[b][0]), c, H1[c][3], ts(H1[c][0]), m))
a, b, c = r1["anchors"]
m, bb = r1["m"], r1["b"]
p("DIPILIH: anchor idx %d (low %.2f, %s), idx %d (low %.2f, %s), idx %d (low %.2f, %s)"
  % (a, H1[a][3], ts(H1[a][0]), b, H1[b][3], ts(H1[b][0]), c, H1[c][3], ts(H1[c][0])))
p("Trendline (least squares 3 titik): harga = %.4f * idx + %.2f | kemiringan +%.4f USDT per candle H1"
  % (m, bb, m))
for i in (a, b, c):
    p("  deviasi anchor idx %d: low %.2f vs garis %.2f (selisih %+.2f)"
      % (i, H1[i][3], r1["L"](i), H1[i][3] - r1["L"](i)))
ah = r1["anchor_hi"]
p("Garis channel ATAS (paralel, jangkar swing high tertinggi): idx %d %s high %.2f | offset vertikal %.2f USDT"
  % (ah, ts(H1[ah][0]), H1[ah][2], r1["offset"]))
p("Garis TENGAH: M(i) = (garis bawah + garis atas)/2, offset %.2f USDT di atas garis bawah" % (r1["offset"] / 2))
p("Nilai ketiga garis pada anchor-3 (idx %d): bawah %.2f | tengah %.2f | atas %.2f"
  % (c, r1["L"](c), r1["M"](c), r1["U"](c)))
p("Nilai ketiga garis pada candle terakhir (idx %d): bawah %.2f | tengah %.2f | atas %.2f (harga terakhir %.2f — %s)"
  % (len(H1) - 1, r1["L"](len(H1) - 1), r1["M"](len(H1) - 1), r1["U"](len(H1) - 1), H1[-1][4],
     "DI BAWAH garis bawah" if H1[-1][4] < r1["L"](len(H1) - 1) else "di atas garis bawah"))
if r1["break_idx"] is not None:
    bi = r1["break_idx"]
    p("GARIS BAWAH JEBOL (close pertama di bawah garis): idx %d %s close %.2f (garis %.2f)"
      % (bi, ts(H1[bi][0]), H1[bi][4], r1["L"](bi)))
else:
    p("Garis bawah TIDAK PERNAH jebol close sampai akhir data.")

p("")
p("=== 2) SENTUHAN GARIS BAWAH (sejak anchor-3 s/d jebol) ===")
p("Jumlah sentuhan: %d (wick saja = pantulan, close-break = jebol)" % len(r1["touches_lo"]))
for i, li, low, cl, kind, vol, vol_avg in r1["touches_lo"]:
    p("  idx %3d %s | garis %.2f | low %.2f | close %.2f | %s | volume %.0f (rata-rata 5 candle sebelum: %.0f, %s)"
      % (i, ts(H1[i][0]), li, low, cl, kind, vol, vol_avg,
         "volume MENINGKAT" if vol > vol_avg else "volume tidak meningkat"))
if not r1["touches_lo"]:
    p("  (Tidak ada sentuhan garis bawah setelah anchor-3 sebelum jebol.)")

p("")
p("=== 3) SENTUHAN GARIS TENGAH (sejak anchor-3 s/d jebol) ===")
p("Jumlah sentuhan: %d" % len(r1["touches_mid"]))
for i, mi, low, high, cl, kind in r1["touches_mid"]:
    p("  idx %3d %s | garis tengah %.2f | low %.2f | high %.2f | close %.2f | %s"
      % (i, ts(H1[i][0]), mi, low, high, cl, kind))
if not r1["touches_mid"]:
    p("  (Tidak ada candle yang memotong/menyentuh garis tengah setelah anchor-3 sebelum jebol.)")
n_mid_up = len([t for t in r1["touches_mid"] if "ke atas" in t[5] or "naik" in t[5]])
n_mid_down = len([t for t in r1["touches_mid"] if "ke bawah" in t[5] or "turun" in t[5]])
p("Ringkasan garis tengah: %d sentuhan dengan close/pantulan ke atas, %d dengan close/pantulan ke bawah."
  % (n_mid_up, n_mid_down))

p("")
p("=== 4) SENTUHAN GARIS ATAS (setelah jangkar, sebelum garis bawah jebol) ===")
p("Jumlah sentuhan: %d" % len(r1["touches_hi"]))
for i, ui, high, cl, kind in r1["touches_hi"]:
    p("  idx %3d %s | garis %.2f | high %.2f | close %.2f | %s"
      % (i, ts(H1[i][0]), ui, high, cl, kind))
if not r1["touches_hi"]:
    p("  (0 sentuhan tambahan — jangkar idx %d sendiri adalah titik sentuh pertama garis atas; "
      "channel keburu jebol di garis bawah sebelum harga sempat menguji garis atas lagi.)" % ah)
if r1["upper_closebreak"] is not None:
    i, ui, cl = r1["upper_closebreak"]
    p("  Close-break DI ATAS garis atas (breakout channel ke atas) pertama: idx %d %s close %.2f di atas garis %.2f."
      % (i, ts(H1[i][0]), cl, ui))
else:
    p("  TIDAK ADA satu pun candle yang MENUTUP di atas garis atas channel dalam seluruh 200 candle —")
    p("  tidak ada breakout kuat ke atas; semua pendekatan ke garis atas (bila ada) hanya wick/penolakan.")
if r1["post_break_hi"]:
    i, ui, high, cl, kind = r1["post_break_hi"][0]
    p("  OBSERVASI (bukan sentuhan channel, karena garis bawah sudah jebol idx %d): idx %d %s high %.2f "
      "menyentuh garis atas %.2f (%s) — harga sempat naik kembali ke garis atas setelah channel mati."
      % (r1["break_idx"], i, ts(H1[i][0]), high, ui, kind))

p("")
p("=== 5) FALSE BREAKOUT GARIS BAWAH ===")
fb = r1["false_bo"]
if fb:
    i, li, low, cl = fb
    p("Contoh false breakout GARIS BAWAH: idx %d %s | garis %.2f | low %.2f (wick menembus %.2f di bawah garis)"
      " tetapi close %.2f KEMBALI DI ATAS garis — breakout palsu, garis tetap valid saat itu."
      % (i, ts(H1[i][0]), li, low, li - low, cl))
else:
    p("TIDAK ADA false breakout garis bawah yang memenuhi definisi (wick tembus + close kembali) "
      "pada periode channel ini — dilaporkan apa adanya.")

# ---- Rencana simulasi paper trading ----
PAPER_ACCOUNT = 10000.0
RISK = 0.005 * PAPER_ACCOUNT
p("")
p("=== 6) RENCANA SIMULASI (paper, tanpa eksekusi uang asli; risiko 0,5%% = %.0f USDT) ===" % RISK)
p("  Aturan: HANYA pertimbangkan long SETELAH ada penutupan candle H1 yang memantul di dekat garis bawah.")
bounces = [t for t in r1["touches_lo"] if "wick saja" in t[4]]
if bounces:
    i, li, low, cl, kind, vol, vol_avg = bounces[-1]
    entry = cl
    sl = li * 0.995
    tp1 = r1["M"](i)
    tp2 = r1["U"](i)
    risk_unit = entry - sl
    rr1 = (tp1 - entry) / risk_unit if risk_unit > 0 else 0
    rr2 = (tp2 - entry) / risk_unit if risk_unit > 0 else 0
    qty = RISK / risk_unit if risk_unit > 0 else 0
    p("  Contoh kerja dari data: sentuhan pantulan terakhir idx %d %s — garis bawah %.2f, low %.2f (wick), close %.2f di atas garis."
      % (i, ts(H1[i][0]), li, low, cl))
    p("  Entry long simulasi : %.2f (close candle pantulan — konfirmasi close di atas garis bawah)" % entry)
    p("  Stop-loss           : %.2f (di bawah garis bawah %.2f - buffer 0,5%%; berlaku SETELAH penutupan candle)" % (sl, li))
    p("  TP1                 : %.2f (garis TENGAH channel pada idx yang sama) | R:R 1:%.2f" % (tp1, rr1))
    p("  TP2                 : %.2f (garis ATAS channel pada idx yang sama) | R:R 1:%.2f" % (tp2, rr2))
    p("  Risiko              : %.2f USDT per SOL | ukuran posisi paper %.2f SOL (risiko %.0f USDT)" % (risk_unit, qty, RISK))
    p("  Pembatalan          : BATAL bila candle H1 berikutnya DITUTUP di bawah garis bawah %.2f — pantulan dinyatakan gagal." % li)
    if rr1 >= 1:
        p("  Penilaian TP1: R:R 1:%.2f — TP1 (garis tengah) layak sebagai target pertama." % rr1)
    else:
        p("  Penilaian TP1: R:R hanya 1:%.2f — TP1 terlalu dekat dari entry ini; pertimbangkan ambil sebagian di TP1 atau tunggu entry lebih dekat ke garis." % rr1)
    if rr2 >= 2:
        p("  Penilaian TP2: R:R 1:%.2f — TP2 (garis atas) memenuhi syarat minimal 1:2." % rr2)
    else:
        p("  Penilaian TP2: R:R hanya 1:%.2f — TP2 TIDAK mencapai 1:2 dari entry ini; jangan memaksakan target." % rr2)
else:
    p("  Tidak ada sentuhan pantulan (wick saja) sebelum jebol — rencana simulasi tidak bisa dicontohkan dari data.")
p("  KAPAN TIDAK MENGEJAR HARGA (ditulis eksplisit):")
p("    - Harga sudah berada di dekat garis ATAS: membeli di sana berarti membeli di resistance dinamis,")
p("      dengan jarak ke TP2 tinggal sedikit dan risiko ke garis bawah justru besar — R:R-nya rusak.")
p("    - Harga sudah menembus dan MENUTUP di atas garis atas tanpa retest: mengejar breakout tanpa")
p("      retest berarti membeli di harga yang sudah lari; tunggu retest garis atas sebagai support baru,")
p("      atau lewatkan saja.")
p("    - Candle H1 sudah MENUTUP di bawah garis bawah: asumsi pantulan gugur; jangan 'membeli karena murah'")
p("      di bawah garis yang sudah jebol close.")
p("    - Harga bergerak naik cepat (candle hijau besar berurutan) menjauhi garis bawah: entry long yang")
p("      telat = stop-loss jauh dari harga, risiko per SOL membengkak dan ukuran posisi mengecil — lewatkan.")

p("")
p("=== 7) PERBANDINGAN H4 — APAKAH CHANNEL H1 SEARAH DENGAN TREN H4? ===")
sh4, sl4 = swings(H4)
r4 = analyse_channel(H4, sh4, sl4, "H4")
h4_first, h4_last = H4[0][4], H4[-1][4]
h4_hi, h4_lo = max(c[2] for c in H4), min(c[3] for c in H4)
p("H4 (bacaan tren sederhana): close pertama %.2f -> close terakhir %.2f (%+.2f%%); tertinggi %.2f, terendah %.2f."
  % (h4_first, h4_last, 100 * (h4_last - h4_first) / h4_first, h4_hi, h4_lo))
if r4["ok"]:
    a4, b4, c4 = r4["anchors"]
    p("H4: channel naik TERBAIK (resid %.3f): anchor idx %d low %.2f (%s) -> %d low %.2f (%s) -> %d low %.2f (%s)"
      % (r4["resid"], a4, H4[a4][3], ts(H4[a4][0]), b4, H4[b4][3], ts(H4[b4][0]), c4, H4[c4][3], ts(H4[c4][0])))
    p("H4 slope: %+.4f USDT per candle H4 (positif = naik) | jebol garis bawah H4: %s"
      % (r4["m"], ("idx %d %s" % (r4["break_idx"], ts(H4[r4["break_idx"]][0]))) if r4["break_idx"] is not None else "tidak pernah"))
    p("H1 slope: %+.4f USDT per candle H1 (positif = naik)" % r1["m"])
    p("KESIMPULAN ARAH: %s"
      % ("SEARAH — H1 dan H4 sama-sama punya channel naik (slope positif) pada jendela channelnya."
         if r4["m"] > 0 and r1["m"] > 0 else
         "BERLAWANAN / TIDAK SELARAS — salah satu timeframe tidak punya channel naik yang valid."))
    p("Catatan: kedua channel SAMA-SAMA sudah jebol close jauh sebelum akhir data "
      "(H1 jebol %s; H4 jebol %s) — arah naik itu hanya berlaku pada jendela channelnya, "
      "bukan pada tren besar saat ini (SOL jatuh dari ~82 ke ~67,9 pada H1; H4 dari %.2f ke %.2f)."
      % (ts(H1[r1["break_idx"]][0]) if r1["break_idx"] is not None else "-",
         ts(H4[r4["break_idx"]][0]) if r4["break_idx"] is not None else "-", h4_first, h4_last))
else:
    p("H4: TIDAK ADA triple swing low naik yang valid (tanpa close di bawah garis antar anchor).")
    p("KESIMPULAN ARAH: TIDAK SELARAS — H4 tidak mengonfirmasi channel naik H1; channel H1 melawan tren H4.")

p("")
p("=== 8) KESIMPULAN 3 KALIMAT — KAPAN CHANNEL INI DIANGGAP TIDAK VALID LAGI ===")
p("1) Channel naik H1 ini TIDAK VALID LAGI sejak candle H1 idx %d (%s) MENUTUP di bawah garis bawah %.2f,"
  " karena penutupan di bawah garis — bukan wick — adalah bukti pembeli gagal mempertahankan support dinamis."
  % (r1["break_idx"], ts(H1[r1["break_idx"]][0]), r1["L"](r1["break_idx"])) if r1["break_idx"] is not None
  else "1) Channel naik H1 ini masih valid karena belum ada candle yang menutup di bawah garis bawah.")
p("2) Setelah jebol itu, garis bawah yang tadinya support berubah menjadi resistance dinamis, sehingga"
  " rencana long di garis bawah gugur dan yang boleh diamati hanyalah retest dari bawah — bila retest"
  " ditolak turun, channel lama terkonfirmasi mati sebagai support.")
p("3) Channel hanya boleh dipakai lagi bila harga menutup kembali DI ATAS garis bawah lalu memantul"
  " darinya (false break terkonfirmasi), atau bila digambar ulang dari tiga swing low baru yang"
  " benar-benar naik — tanpa salah satu dari itu, memakai garis lama berarti trading pada peta yang sudah kedaluwarsa.")
p("")
p("Paper only. Tidak ada order, tidak ada uang asli, tidak ada API key.")

p("")
p("=== KUIS RESMI PUTARAN 3 (reviewId 37) ===")
p("Soal: Harga sedang bergerak di dalam channel naik dan sudah dua kali memantul dari garis bawah.")
p("Pada sentuhan ketiga ke garis bawah, harga menembus garis itu dengan wick panjang ke bawah tetapi")
p("candle H1 ditutup kembali di atas garis, lalu candle berikutnya ditutup hijau dan menembus high")
p("sebelumnya. Apa interpretasi dan tindakan paling tepat untuk trader pemula dalam paper trading?")
p("[0] Trendline sudah tidak valid dan harus segera short dengan ukuran besar karena breakdown sudah terjadi.")
p("[1] Itu adalah fakeout / pengujian garis bawah yang gagal; trendline masih valid, pantulan terkonfirmasi oleh penutupan di atas garis dan bisa dipertimbangkan sebagai area pantulan, bukan sinyal jual.")
p("[2] Harga pasti akan langsung naik ke garis atas channel tanpa koreksi, jadi beli tanpa stop-loss.")
p("[3] Garis bawah harus digambar ulang mengikuti wick terendah agar harga tidak pernah menembusnya lagi.")
p("JAWABAN: indeks 1")
p("PENALARAN:")
p("- Yang menembus garis bawah hanyalah WICK (harga sempat di bawah garis intraday), tetapi candle H1")
p("  DITUTUP kembali di atas garis — menurut materi S/R dinamis, yang membatalkan trendline adalah")
p("  PENUTUPAN candle di luar garis, bukan wick. Jadi ini fakeout / pengujian yang gagal, bukan breakdown.")
p("- Konfirmasi berlapis: (a) ini sentuhan KETIGA yang menahan — garis yang sudah dua kali memantul")
p("  makin diperhatikan pasar; (b) candle berikutnya ditutup HIJAU dan menembus high sebelumnya —")
p("  pembeli bukan hanya bertahan, tapi melanjutkan naik. Dua bukti ini saling menguatkan bahwa")
p("  pantulan terkonfirmasi dan area itu bisa dipertimbangkan sebagai area pantulan (untuk long paper),")
p("  BUKAN sebagai sinyal jual.")
p("- Opsi 0 salah: tidak ada breakdown — tidak ada close di bawah garis; short besar melawan pantulan")
p("  yang baru terkonfirmasi dan melawan channel yang teruji adalah melawan arah setup, apalagi dengan ukuran besar.")
p("  Opsi 2 salah: 'pasti langsung naik ke garis atas tanpa koreksi' adalah kepastian yang tidak bisa")
p("  disimpulkan dari satu pantulan; dan beli tanpa stop-loss melanggar aturan risiko (SL di bawah garis bawah).")
p("  Opsi 3 salah: menggambar ulang garis mengikuti wick terendah adalah memaksakan garis agar 'tidak pernah")
p("  tertembus' — itu menghilangkan fungsi garis sebagai alat uji; wick yang menembus lalu kembali justru")
p("  informasi bahwa garis itu diuji dan menahan.")
p("- Konsisten dengan data SOL H1 di atas: garis bawah channel hanya dinyatakan jebol ketika ada candle")
p("  yang MENUTUP di bawah garis (idx %d, %s), sementara sentuhan wick sebelumnya tercatat sebagai pantulan."
  % (r1["break_idx"], ts(H1[r1["break_idx"]][0])) if r1["break_idx"] is not None else "-")

with open(os.path.join(BASE, "review3_space_hasil.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
p("")
p("Hasil ditulis ke review3_space_hasil.txt")
