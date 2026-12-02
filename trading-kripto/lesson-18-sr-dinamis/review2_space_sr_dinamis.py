#!/usr/bin/env python3
"""
L18 S/R Dinamis: Trendline dan Channel — PUTARAN 2 RESMI (reviewId 27),
Trading Kripto 2026-11-21.
Data nyata: klines publik Binance SOL/USDT H1 (200 candle, 2026-11-12 20:00 s/d
2026-11-21 03:00 UTC) + SOL/USDT H4 (200 candle, untuk perbandingan arah).
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit):
- Swing low/high: candle i yang low/high-nya ekstrem vs 2 candle di kiri dan
  2 di kanan (sama seperti L10, window +-2).
- Trendline naik: dipilih dari TIGA swing low BERURUTAN (dalam daftar swing low)
  yang low-nya makin tinggi. Garis = kuadrat terkecil (least squares) melalui
  ketiga titik. Syarat valid: tidak ada satu pun candle antara anchor-1 dan
  anchor-3 yang MENUTUP di bawah garis (minus toleransi 0,05 USDT). Dari semua
  triple yang memenuhi syarat, dipilih yang residual maksimumnya paling kecil
  (ketiga titik paling segaris). "Dari sudut yang berbeda" = memakai 3 titik,
  bukan 2 seperti putaran 1.
- Garis channel atas: paralel dengan garis bawah, digeser ke atas melalui swing
  high TERTINGGI yang terjadi antara anchor-1 dan candle pertama yang menutup
  di bawah garis bawah (jebol). Offset = high jangkar - nilai garis bawah di idx itu.
- Sentuhan garis bawah (dihitung sejak anchor-3 sampai jebol):
  candle MENYENTUH bila low <= garis + 0,3% DAN low >= garis - 1,5% (wick
  mencapai garis tanpa terjun jauh menembusnya).
    - "hanya wick" : close > garis (menutup kembali di atas garis -> pantulan).
    - "close-break": close < garis (menutup penuh di bawah garis -> garis jebol).
  Sentuhan garis atas: analog (high >= garis - 0,3% dan high <= garis + 1,5%;
  wick saja bila close < garis; close-break bila close > garis).
  Penghitungan sentuhan BERHENTI pada close-break pertama (channel dinyatakan mati).
- False breakout: candle yang wick-nya menembus garis (low < garis bawah atau
  high > garis atas) tetapi close-nya kembali ke dalam channel.
- Volume: volume candle sentuhan dibandingkan dengan rata-rata volume 5 candle
  sebelumnya (apakah meningkat?).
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
    """Triple swing low berurutan, naik, tanpa close di bawah garis antar anchor,
    residual maksimum terkecil."""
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
    """Kembalikan dict hasil channel naik terbaik pada timeframe C."""
    cands = best_rising_triple(C, sl)
    if not cands:
        return dict(label=label, ok=False, cands=[])
    resid, (a, b, c), m, bb = cands[0]
    L = lambda i: m * i + bb
    # cari jebol garis bawah pertama SETELAH anchor-3 (close < garis)
    break_idx = None
    for i in range(c + 1, len(C)):
        if C[i][4] < L(i):
            break_idx = i
            break
    end = break_idx if break_idx is not None else len(C) - 1
    # sentuhan garis bawah sejak anchor-3 s/d sebelum jebol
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
            # wick menembus jauh tapi close kembali di atas garis -> false breakout juga
            false_bo = (i, li, low, cl)
    # jangkar garis atas: swing high tertinggi antara anchor-1 s/d jebol
    hi_candidates = [i for i in sh if a <= i <= end]
    anchor_hi = max(hi_candidates, key=lambda i: C[i][2]) if hi_candidates else None
    offset = C[anchor_hi][2] - L(anchor_hi) if anchor_hi is not None else None
    U = (lambda i: L(i) + offset) if offset is not None else None
    # sentuhan garis atas sejak jangkar s/d jebolnya garis bawah (channel mati saat jebol;
    # sentuhan setelah itu bukan lagi sentuhan channel, hanya observasi)
    touches_hi = []
    post_break_hi = []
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
    return dict(label=label, ok=True, cands=cands, anchors=(a, b, c), m=m, b=bb,
                resid=resid, break_idx=break_idx, end=end, touches_lo=touches_lo,
                false_bo=false_bo, anchor_hi=anchor_hi, offset=offset,
                touches_hi=touches_hi, post_break_hi=post_break_hi, L=L, U=U)

out = []
def p(s=""):
    out.append(s)
    print(s)

H1 = load("solusdt_1h.json")
H4 = load("solusdt_4h.json")
p("L18 S/R DINAMIS: TRENDLINE & CHANNEL — PUTARAN 2 RESMI (reviewId 27)")
p("Data H1: SOL/USDT, %d candle, %s s/d %s UTC | close terakhir %.2f"
  % (len(H1), ts(H1[0][0]), ts(H1[-1][0]), H1[-1][4]))
p("Data H4: SOL/USDT, %d candle, %s s/d %s UTC | close terakhir %.2f"
  % (len(H4), ts(H4[0][0]), ts(H4[-1][0]), H4[-1][4]))
p("")

sh1, sl1 = swings(H1)
p("H1: total swing high %d, swing low %d" % (len(sh1), len(sl1)))
r1 = analyse_channel(H1, sh1, sl1, "H1")

p("=== 1) CHANNEL NAIK H1 — TIGA SWING LOW (sudut baru, bukan 2 titik) ===")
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
p("Garis bawah (lower line) pada idx %d (anchor-3): %.2f | pada candle terakhir idx %d: %.2f (harga terakhir %.2f — %s)"
  % (c, r1["L"](c), len(H1) - 1, r1["L"](len(H1) - 1), H1[-1][4],
     "DI BAWAH garis" if H1[-1][4] < r1["L"](len(H1) - 1) else "di atas garis"))
if r1["break_idx"] is not None:
    bi = r1["break_idx"]
    p("GARIS BAWAH JEBOL (close pertama di bawah garis): idx %d %s close %.2f (garis %.2f)"
      % (bi, ts(H1[bi][0]), H1[bi][4], r1["L"](bi)))
else:
    p("Garis bawah TIDAK PERNAH jebol close sampai akhir data.")

p("")
p("=== 2) SENTUHAN GARIS BAWAH (sejak anchor-3 s/d jebol) ===")
p("Jumlah sentuhan: %d" % len(r1["touches_lo"]))
for i, li, low, cl, kind, vol, vol_avg in r1["touches_lo"]:
    p("  idx %3d %s | garis %.2f | low %.2f | close %.2f | %s | volume %.0f (rata-rata 5 candle sebelum: %.0f, %s)"
      % (i, ts(H1[i][0]), li, low, cl, kind, vol, vol_avg,
         "volume MENINGKAT" if vol > vol_avg else "volume tidak meningkat"))
if not r1["touches_lo"]:
    p("  (Tidak ada sentuhan garis bawah setelah anchor-3 sebelum jebol.)")

p("")
p("=== 3) GARIS CHANNEL ATAS (paralel) & SENTUHANNYA ===")
ah = r1["anchor_hi"]
p("Jangkar garis atas: swing high idx %d %s high %.2f | offset vertikal %.2f USDT"
  % (ah, ts(H1[ah][0]), H1[ah][2], r1["offset"]))
p("Garis atas pada idx %d: %.2f" % (ah, r1["U"](ah)))
p("Jumlah sentuhan garis atas SETELAH jangkar dan SEBELUM garis bawah jebol: %d" % len(r1["touches_hi"]))
for i, ui, high, cl, kind in r1["touches_hi"]:
    p("  idx %3d %s | garis %.2f | high %.2f | close %.2f | %s"
      % (i, ts(H1[i][0]), ui, high, cl, kind))
if not r1["touches_hi"]:
    p("  (0 sentuhan tambahan — jangkar idx %d sendiri adalah titik sentuh pertama garis atas; "
      "channel keburu jebol sebelum harga sempat menguji garis atas lagi.)" % ah)
if r1["post_break_hi"]:
    i, ui, high, cl, kind = r1["post_break_hi"][0]
    p("  OBSERVASI (bukan sentuhan channel, karena garis bawah sudah jebol idx %d): idx %d %s high %.2f "
      "menyentuh garis atas %.2f (%s) — harga sempat naik kembali ke garis atas setelah channel mati."
      % (r1["break_idx"], i, ts(H1[i][0]), high, ui, kind))

p("")
p("=== 4) FALSE BREAKOUT ===")
fb = r1["false_bo"]
if fb:
    i, li, low, cl = fb
    p("Contoh false breakout GARIS BAWAH: idx %d %s | garis %.2f | low %.2f (wick menembus %.2f di bawah garis)"
      " tetapi close %.2f KEMBALI DI ATAS garis — breakout palsu, garis tetap valid saat itu."
      % (i, ts(H1[i][0]), li, low, li - low, cl))
else:
    p("TIDAK ADA false breakout garis bawah yang memenuhi definisi (wick tembus + close kembali) "
      "pada periode channel ini — dilaporkan apa adanya.")

p("")
p("=== 5) PERBANDINGAN H4 — APAKAH ARAH CHANNEL SELARAS? ===")
sh4, sl4 = swings(H4)
r4 = analyse_channel(H4, sh4, sl4, "H4")
if r4["ok"]:
    a4, b4, c4 = r4["anchors"]
    p("H4: channel naik TERBAIK (resid %.3f): anchor idx %d low %.2f (%s) -> %d low %.2f (%s) -> %d low %.2f (%s)"
      % (r4["resid"], a4, H4[a4][3], ts(H4[a4][0]), b4, H4[b4][3], ts(H4[b4][0]), c4, H4[c4][3], ts(H4[c4][0])))
    p("H4 slope: %+.4f USDT per candle H4 (positif = naik) | jebol garis bawah H4: %s"
      % (r4["m"], ("idx %d %s" % (r4["break_idx"], ts(H4[r4["break_idx"]][0]))) if r4["break_idx"] is not None else "tidak pernah"))
    p("H1 slope: %+.4f USDT per candle H1 (positif = naik)" % r1["m"])
    p("KESIMPULAN: %s"
      % ("SELARAS — H1 dan H4 sama-sama punya channel naik (slope positif) pada periode yang tumpang tindih."
         if r4["m"] > 0 and r1["m"] > 0 else
         "TIDAK SELARAS — salah satu timeframe tidak punya channel naik yang valid (slope tidak positif / tidak ada triple)."))
    p("Catatan: kedua channel SAMA-SAMA sudah jebol close jauh sebelum akhir data "
      "(H1 jebol %s; H4 jebol %s) — arah naik itu hanya berlaku pada jendela channelnya, "
      "bukan pada tren besar saat ini (SOL jatuh dari ~82 ke ~67,8)."
      % (ts(H1[r1["break_idx"]][0]) if r1["break_idx"] is not None else "-",
         ts(H4[r4["break_idx"]][0]) if r4["break_idx"] is not None else "-"))
else:
    p("H4: TIDAK ADA triple swing low naik yang valid (tanpa close di bawah garis antar anchor).")
    p("KESIMPULAN: TIDAK SELARAS — H4 tidak mengonfirmasi channel naik H1.")

# ---- Rencana paper trading ----
PAPER_ACCOUNT = 10000.0
RISK = 0.005 * PAPER_ACCOUNT
p("")
p("=== 6) RENCANA TERTULIS (paper, tanpa eksekusi uang asli; risiko 0,5%% = %.0f USDT) ===" % RISK)
p("  (1) JIKA HARGA MEMANTUL DARI GARIS BAWAH (penutupan candle di atas garis):")
if r1["touches_lo"]:
    # contoh kerja: sentuhan pantulan (wick saja) TERAKHIR sebelum jebol
    bounces = [t for t in r1["touches_lo"] if "wick saja" in t[4]]
    if bounces:
        i, li, low, cl, kind, vol, vol_avg = bounces[-1]
        entry = cl                       # entry long simulasi pada close candle konfirmasi
        sl = li * 0.995                  # SL di bawah garis bawah (-0,5%)
        target = r1["U"](i)              # target di garis atas channel
        risk_unit = entry - sl
        rr = (target - entry) / risk_unit if risk_unit > 0 else 0
        qty = RISK / risk_unit if risk_unit > 0 else 0
        p("      Contoh kerja dari data: sentuhan pantulan terakhir idx %d %s — garis bawah %.2f, low %.2f (wick), close %.2f di atas garis."
          % (i, ts(H1[i][0]), li, low, cl))
        p("      Entry long simulasi : %.2f (close candle pantulan, konfirmasi close di atas garis)" % entry)
        p("      Stop-loss           : %.2f (di bawah garis bawah %.2f - buffer 0,5%%)" % (sl, li))
        p("      Target              : %.2f (garis atas channel pada idx yang sama)" % target)
        p("      Risiko              : %.2f USDT per SOL | R:R 1:%.2f | ukuran posisi paper %.2f SOL (risiko %.0f USDT)"
          % (risk_unit, rr, qty, RISK))
        if rr >= 2:
            p("      -> Memenuhi syarat minimal R:R 1:2 (target garis atas).")
        else:
            p("      -> JUJUR: R:R hanya 1:%.2f — target garis atas TIDAK mencapai 1:2 dari entry ini; "
              "rencana ini TIDAK layak dieksekusi apa adanya; perlu entry lebih dekat ke garis atau target lebih jauh." % rr)
            p("      -> Perbandingan: entry limit tepat di garis bawah (%.2f) akan memberi risiko %.2f dan R:R 1:%.2f,"
              " tetapi mengorbankan konfirmasi close — trade-off yang harus disadari, bukan jalan pintas."
              % (li, li - sl, (target - li) / (li - sl)))
        p("      Pembatalan: BATAL bila candle H1 berikutnya DITUTUP di bawah garis bawah %.2f." % li)
    else:
        p("      Tidak ada sentuhan pantulan (wick saja) sebelum jebol — rencana (1) tidak bisa dicontohkan dari data.")
else:
    p("      Tidak ada sentuhan garis bawah — rencana (1) tidak bisa dicontohkan dari data.")
p("  (2) JIKA CANDLE H1 MENUTUP PENUH DI BAWAH GARIS BAWAH:")
if r1["break_idx"] is not None:
    bi = r1["break_idx"]
    p("      Terjadi di data: idx %d %s close %.2f di bawah garis %.2f (selisih %+.2f)."
      % (bi, ts(H1[bi][0]), H1[bi][4], r1["L"](bi), H1[bi][4] - r1["L"](bi)))
    p("      Mengapa rencana long DIBATALKAN: penutupan penuh di bawah garis = pembeli gagal mempertahankan")
    p("      support dinamis; garis yang tadinya menopang kini menjadi resistance dinamis. Wick saja tidak")
    p("      cukup untuk membatalkan — tetapi CLOSE di bawah garis adalah konfirmasi bahwa asumsi 'pantulan'")
    p("      sudah gagal, jadi entry long di garis bawah tidak lagi punya dasar.")
    p("      Yang ditunggu selanjutnya (tanpa buru-buru short):")
    p("        a) Retest garis bawah dari bawah — bila candle H1 menutup kembali di bawah garis setelah")
    p("           menyentuhnya, garis terkonfirmasi jadi resistance dinamis (peluang short paper di retest).")
    p("        b) Bila harga malah menutup kembali DI ATAS garis, channel dinyatakan false break dan")
    p("           rencana long boleh dipertimbangkan ulang.")
    p("        c) Sambil menunggu, acu ke support horizontal berikutnya di bawah (pelajaran L10).")
else:
    p("      (Tidak terjadi dalam data — garis bawah belum pernah jebol close.)")

p("")
p("=== KESIMPULAN JUJUR ===")
p("- Channel naik H1 (3 swing low %s-%s) memang terbentuk dan sempat dihormati (%d pantulan wick di garis bawah +"
  " %d sentuhan garis atas setelah jangkar, lalu 1 close-break), tetapi SUDAH JEBOL close pada %s — channel ini MATI, bukan channel aktif."
  % (ts(H1[a][0]), ts(H1[c][0]),
     len([t for t in r1["touches_lo"] if "wick saja" in t[4]]), len(r1["touches_hi"]),
     ts(H1[r1["break_idx"]][0]) if r1["break_idx"] is not None else "tidak pernah"))
p("- Pelajaran utamanya: channel naik di tengah tren turun besar (SOL 82 -> 67,8) hanya jeda korektif;")
p("  garis bawah yang jebol close membatalkan bias long, dan retest-lah yang menentukan peran barunya.")
p("- Paper only. Tidak ada order, tidak ada uang asli, tidak ada API key.")

p("")
p("=== KUIS RESMI PUTARAN 2 (reviewId 27) ===")
p("Soal: Harga SOL/USDT bergerak di dalam channel naik yang sudah teruji. Harga baru saja menyentuh")
p("garis bawah channel untuk ketiga kalinya, membentuk wick panjang ke bawah tetapi candle H1 menutup")
p("kembali di atas garis, sementara volume meningkat. Apa tindakan paling tepat berdasarkan konsep S/R dinamis?")
p("[0] Langsung short besar karena wick menunjukkan harga pasti akan jatuh menembus garis bawah")
p("[1] Menunggu konfirmasi pantulan, lalu mempertimbangkan long paper trading dengan stop loss di bawah garis bawah dan target di garis atas channel")
p("[2] Membeli di garis atas channel karena harga pasti akan menembus ke atas")
p("[3] Menghapus trendline karena satu wick berarti channel sudah tidak valid")
p("JAWABAN: indeks 1")
p("PENALARAN:")
p("- Sentuhan KETIGA garis bawah + wick panjang ke bawah + close KEMBALI DI ATAS garis = pantulan")
p("  terkonfirmasi, bukan jebol: yang menembus garis hanya wick (false break / likuiditas), sedangkan")
p("  penutupan di atas garis berarti pembeli masih mempertahankan support dinamis.")
p("- Volume meningkat pada candle pantulan = partisipasi pembeli nyata, memperkuat sinyal pantulan")
p("  (bukan sekadar wick sepi). Tiga sentuhan yang menahan juga membuat garis makin diperhatikan.")
p("- Karena itu yang tepat adalah MENUNGGU konfirmasi pantulan dulu (close di atas garis), baru")
p("  mempertimbangkan long paper dengan SL di bawah garis (tempat asumsi dinyatakan salah oleh close)")
p("  dan target di garis atas channel — persis rencana (1) di atas.")
p("- Opsi 0 salah: wick ke bawah bukan bukti harga 'pasti jatuh'; short besar melawan pantulan yang")
p("  baru terkonfirmasi dan melawan channel yang teruji adalah melawan arah setup.")
p("  Opsi 2 salah: membeli di garis ATAS berarti membeli di resistance dinamis (tempat harga cenderung")
p("  memantul turun), bukan di support; 'pasti menembus' juga bukan kesimpulan yang valid.")
p("  Opsi 3 salah: satu wick tidak membatalkan trendline — yang membatalkan adalah PENUTUPAN candle")
p("  di luar garis. Garis yang sudah 3x menahan justru makin valid, bukan makin tidak valid.")
p("- Konsisten dengan data SOL H1 di atas: garis bawah channel hanya dinyatakan jebol ketika ada")
p("  candle yang MENUTUP di bawah garis (idx %d, %s), sementara sentuhan wick sebelumnya tercatat sebagai pantulan."
  % (r1["break_idx"], ts(H1[r1["break_idx"]][0])) if r1["break_idx"] is not None else "-")

with open(os.path.join(BASE, "review2_space_hasil.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
p("")
p("Hasil ditulis ke review2_space_hasil.txt")
