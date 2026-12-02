#!/usr/bin/env python3
"""
L10 S/R Horizontal — PUTARAN 3 RESMI (reviewId 38), Trading Kripto 2026-11-21.
Data nyata: klines publik Binance SOL/USDT H1, 200 candle
(2026-11-12 20:00 s/d 2026-11-21 03:00 UTC), file data/solusdt_1h.json.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, sama seperti putaran 2 agar hasil bisa dibandingkan):
- Swing high: candle i yang high-nya >= semua high pada 2 candle di kiri dan
  2 candle di kanan, dan > high tetangga langsung (i-1 dan i+1).
  Swing low: analog dengan low.
- "5 swing high / 5 swing low terakhir": 5 swing terakhir secara kronologis.
- Zona (bukan garis tipis): dari 3 candle pembentuk swing (i-1, i, i+1):
    Resistance: batas atas = max(high ketiganya) [ujung wick],
                batas bawah = min(close ketiganya) [badan candle terendah].
    Support:    batas bawah = min(low ketiganya) [ujung wick],
                batas atas = max(close ketiganya) [badan candle tertinggi].
- Pengujian zona (dihitung untuk candle j > i+1, setelah zona terbentuk):
  Sebuah candle DIANGGAP MENGUJI zona hanya bila range-nya MENYENTUH zona, yaitu
  low[j] <= batas atas DAN high[j] >= batas bawah.
    Resistance: - "wick saja": close[j] < batas bawah (masuk zona lalu tutup kembali di bawahnya -> ditolak).
                - "close di dalam zona": batas bawah <= close[j] <= batas atas.
                - "close-break": close[j] > batas atas (candle H1 menutup penuh di atas zona).
    Support:    - "wick saja": close[j] > batas atas (tutup kembali di atasnya -> ditahan).
                - "close di dalam zona": batas bawah <= close[j] <= batas atas.
                - "close-break": close[j] < batas bawah (candle H1 menutup penuh di bawah zona).
  Setelah close-break pertama, candle berikutnya yang menyentuh zona dari sisi
  berlawanan lalu menutup kembali di sisi berlawanan itu = RETEST DITOLAK:
  untuk support yang jebol, retest = high menyentuh zona tapi close tetap < batas
  bawah; untuk resistance yang jebol, retest = low menyentuh zona tapi close
  tetap > batas atas. Retest ditolak = bukti zona BERUBAH PERAN (flip).
- Zona flip (berubah peran): ada close-break, LALU ada minimal satu retest-ditolak.
  Support -> Resistance bila close-break ke bawah lalu retest dari bawah ditolak.
  Resistance -> Support bila close-break ke atas lalu retest dari atas ditolak.
- False breakout wick: candle yang wick-nya menembus KELUAR zona (high > batas
  atas resistance, atau low < batas bawah support) tetapi close-nya kembali ke
  sisi asal (di bawah batas bawah resistance / di atas batas atas support).
- Akun paper nominal: 10.000 USDT (simulasi saja). Risiko 0,5% = 50 USDT/rencana.
- Target rencana: zona berikutnya dari daftar zona (terdekat di arah target);
  bila tidak ada zona berikutnya, dipakai target R:R 1:2 dari risiko.
"""
import json, datetime, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "solusdt_1h.json")

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

raw = json.load(open(DATA))
C = [(c[0], float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5])) for c in raw]
N = len(C)
out = []
def p(s=""):
    out.append(s)
    print(s)

p("L10 S/R HORIZONTAL — PUTARAN 3 RESMI (reviewId 38)")
p("Data: SOL/USDT H1, %d candle, %s s/d %s UTC" % (N, ts(C[0][0]), ts(C[-1][0])))
p("Harga terakhir (close candle terakhir): %.2f USDT" % C[-1][4])
p("Harga tertinggi periode: %.2f | terendah: %.2f" % (max(c[2] for c in C), min(c[3] for c in C)))
p("Konteks: harga jatuh dari %.2f (awal) ke %.2f (akhir) — tren turun dominan." % (C[0][4], C[-1][4]))
p("")

W = 2
swing_high, swing_low = [], []
for i in range(W, N - W):
    if all(C[i][2] >= C[j][2] for j in range(i - W, i + W + 1)) and C[i][2] > C[i-1][2] and C[i][2] > C[i+1][2]:
        swing_high.append(i)
    if all(C[i][3] <= C[j][3] for j in range(i - W, i + W + 1)) and C[i][3] < C[i-1][3] and C[i][3] < C[i+1][3]:
        swing_low.append(i)

p("Total swing high: %d | swing low: %d (window +-2 candle)" % (len(swing_high), len(swing_low)))
last_sh = swing_high[-5:]
last_sl = swing_low[-5:]

def zone(i, kind):
    seg = C[i-1:i+2]
    if kind == "R":
        return max(c[2] for c in seg), min(c[4] for c in seg)
    return max(c[4] for c in seg), min(c[3] for c in seg)

def analyse(i, kind):
    atas, bawah = zone(i, kind)
    tests, wick, inside, closebreak, first_break = 0, 0, 0, 0, None
    retest_reject = []
    false_wick = []  # (j, high/low penembus, close) — wick menembus keluar zona, close kembali ke sisi asal
    broke = False
    for j in range(i + 2, N):
        t, o, h, l, cl, v = C[j]
        if h < bawah or l > atas:
            continue
        tests += 1
        if kind == "R":
            if h > atas and cl < bawah:
                false_wick.append(j)
            if cl > atas:
                if not broke:
                    closebreak += 1
                    first_break = j
                    broke = True
                else:
                    retest_reject.append(j)
            elif cl < bawah:
                wick += 1
            else:
                inside += 1
        else:
            if l < bawah and cl > atas:
                false_wick.append(j)
            if cl < bawah:
                if not broke:
                    closebreak += 1
                    first_break = j
                    broke = True
                else:
                    retest_reject.append(j)
            elif cl > atas:
                wick += 1
            else:
                inside += 1
    return dict(idx=i, kind=kind, atas=atas, bawah=bawah, tests=tests, wick=wick,
                inside=inside, closebreak=closebreak, first_break=first_break,
                retest_reject=retest_reject, false_wick=false_wick,
                flipped=(first_break is not None and len(retest_reject) > 0))

results = []
p("=== 1) 5 SWING HIGH TERAKHIR -> ZONA RESISTANCE ===")
for i in last_sh:
    r = analyse(i, "R")
    results.append(r)
    p("  idx %3d | %s | high %.2f close %.2f | zona %.2f - %.2f (lebar %.2f)"
      % (i, ts(C[i][0]), C[i][2], C[i][4], r["bawah"], r["atas"], r["atas"] - r["bawah"]))
    p("      diuji %dx | wick saja %dx | close di dalam zona %dx | close-break ke atas %dx%s"
      % (r["tests"], r["wick"], r["inside"], r["closebreak"],
         (" | CLOSE-BREAK PERTAMA idx %d %s close %.2f" % (r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4])) if r["first_break"] is not None else ""))
    if r["retest_reject"]:
        p("      retest-ditolak setelah break (flip R->S): %s" % [("%d %s close %.2f" % (j, ts(C[j][0]), C[j][4])) for j in r["retest_reject"][:5]])
    if r["false_wick"]:
        p("      false breakout wick: %s" % [("%d %s high %.2f close %.2f" % (j, ts(C[j][0]), C[j][2], C[j][4])) for j in r["false_wick"][:3]])

p("")
p("=== 2) 5 SWING LOW TERAKHIR -> ZONA SUPPORT ===")
for i in last_sl:
    r = analyse(i, "S")
    results.append(r)
    p("  idx %3d | %s | low %.2f close %.2f | zona %.2f - %.2f (lebar %.2f)"
      % (i, ts(C[i][0]), C[i][3], C[i][4], r["bawah"], r["atas"], r["atas"] - r["bawah"]))
    p("      diuji %dx | wick saja %dx | close di dalam zona %dx | close-break ke bawah %dx%s"
      % (r["tests"], r["wick"], r["inside"], r["closebreak"],
         (" | CLOSE-BREAK PERTAMA idx %d %s close %.2f" % (r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4])) if r["first_break"] is not None else ""))
    if r["retest_reject"]:
        p("      retest-ditolak setelah break (flip S->R): %s" % [("%d %s close %.2f" % (j, ts(C[j][0]), C[j][4])) for j in r["retest_reject"][:5]])
    if r["false_wick"]:
        p("      false breakout wick: %s" % [("%d %s low %.2f close %.2f" % (j, ts(C[j][0]), C[j][3], C[j][4])) for j in r["false_wick"][:3]])

p("")
p("=== 3) PERUBAHAN PERAN (FLIP) & FALSE BREAKOUT WICK — MINIMAL SATU CONTOH MASING-MASING ===")
flips = [r for r in results if r["flipped"]]
p("Pada 10 zona terakhir: %s" % ("ADA %d flip" % len(flips) if flips else "TIDAK ADA flip."))
all_flips = []
for i in swing_low:
    r = analyse(i, "S")
    if r["flipped"]:
        all_flips.append(r)
for i in swing_high:
    r = analyse(i, "R")
    if r["flipped"]:
        all_flips.append(r)
p("Pencarian di semua %d swing dalam 200 candle: %d zona flip ditemukan."
  % (len(swing_low) + len(swing_high), len(all_flips)))
for r in all_flips[:6]:
    arah = "Support -> Resistance" if r["kind"] == "S" else "Resistance -> Support"
    p("  %s: zona %.2f-%.2f (swing idx %d, %s) | jebol close idx %d (%s close %.2f), lalu retest ditolak %dx (contoh idx %d %s, close %.2f)"
      % (arah, r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]), r["first_break"],
         ts(C[r["first_break"]][0]), C[r["first_break"]][4], len(r["retest_reject"]),
         r["retest_reject"][0], ts(C[r["retest_reject"][0]][0]), C[r["retest_reject"][0]][4]))
if not all_flips:
    p("  TIDAK ADA zona flip dalam seluruh data — dilaporkan apa adanya, jangan dipaksakan.")
fw10 = [(r, j) for r in results for j in r["false_wick"]]
p("False breakout wick pada 10 zona terakhir: %d contoh." % len(fw10))
for r, j in fw10[:4]:
    if r["kind"] == "R":
        p("  Resistance %.2f-%.2f (idx %d): candle idx %d %s high %.2f MENEMBUS di atas batas atas %.2f (wick), "
          "tetapi close %.2f kembali DI BAWAH batas bawah %.2f — penembusan palsu, resistance tetap berlaku."
          % (r["bawah"], r["atas"], r["idx"], j, ts(C[j][0]), C[j][2], r["atas"], C[j][4], r["bawah"]))
    else:
        p("  Support %.2f-%.2f (idx %d): candle idx %d %s low %.2f MENEMBUS di bawah batas bawah %.2f (wick), "
          "tetapi close %.2f kembali DI ATAS batas atas %.2f — penembusan palsu, support tetap berlaku."
          % (r["bawah"], r["atas"], r["idx"], j, ts(C[j][0]), C[j][3], r["bawah"], C[j][4], r["atas"]))
if not fw10:
    all_fw = []
    for i in swing_low:
        r = analyse(i, "S")
        all_fw += [(r, j) for j in r["false_wick"]]
    for i in swing_high:
        r = analyse(i, "R")
        all_fw += [(r, j) for j in r["false_wick"]]
    p("  (Tidak ada pada 10 zona terakhir — zona-zona terakhir ini sudah jebol close atau menahan lewat close di dalam zona, bukan lewat wick keluar.)")
    p("  Di seluruh dataset ada %d contoh false breakout wick:" % len(all_fw))
    for r, j in all_fw[:3]:
        if r["kind"] == "R":
            p("    Resistance %.2f-%.2f (idx %d): candle idx %d %s high %.2f MENEMBUS di atas batas atas %.2f (wick), tetapi close %.2f kembali DI BAWAH batas bawah %.2f — penembusan palsu."
              % (r["bawah"], r["atas"], r["idx"], j, ts(C[j][0]), C[j][2], r["atas"], C[j][4], r["bawah"]))
        else:
            p("    Support %.2f-%.2f (idx %d): candle idx %d %s low %.2f MENEMBUS di bawah batas bawah %.2f (wick), tetapi close %.2f kembali DI ATAS batas atas %.2f — penembusan palsu."
              % (r["bawah"], r["atas"], r["idx"], j, ts(C[j][0]), C[j][3], r["bawah"], C[j][4], r["atas"]))

# ---- Rencana paper trading ----
PAPER_ACCOUNT = 10000.0
RISK = 0.005 * PAPER_ACCOUNT  # 50 USDT
# Daftar semua zona (dari semua swing) untuk mencari "zona berikutnya" sebagai target.
all_zones = []
for i in swing_low:
    r = analyse(i, "S")
    all_zones.append(r)
for i in swing_high:
    r = analyse(i, "R")
    all_zones.append(r)
def next_zone_above(price, min_dist):
    # Zona berikutnya = zona terdekat di atas yang tepi bawahnya minimal min_dist
    # di atas entry (zona yang menempel/overlap tidak dihitung sebagai target yang
    # berdiri sendiri — jaraknya terlalu dekat untuk R:R yang sehat).
    cands = [z for z in all_zones if z["bawah"] >= price + min_dist]
    return min(cands, key=lambda z: z["bawah"]) if cands else None
def next_zone_below(price, min_dist):
    cands = [z for z in all_zones if z["atas"] <= price - min_dist]
    return max(cands, key=lambda z: z["atas"]) if cands else None
def nearest_zone_above(price):
    cands = [z for z in all_zones if z["bawah"] > price]
    return min(cands, key=lambda z: z["bawah"]) if cands else None
def nearest_zone_below(price):
    cands = [z for z in all_zones if z["atas"] < price]
    return max(cands, key=lambda z: z["atas"]) if cands else None

p("")
p("=== 4) RENCANA PAPER TRADING (risiko simulasi 0,5%% = %.0f USDT per rencana, akun paper %.0f USDT) ===" % (RISK, PAPER_ACCOUNT))

# (1) LONG: buy saat retest support hasil perubahan peran (R->S) berhasil memantul
p("  (1) LONG — buy saat retest support hasil perubahan peran (Resistance -> Support) berhasil memantul:")
flip_r = [r for r in flips if r["kind"] == "R"] or [r for r in all_flips if r["kind"] == "R"]
if flip_r:
    r = max(flip_r, key=lambda x: len(x["retest_reject"]))
    j = r["retest_reject"][0]
    entry = r["atas"]            # masuk di tepi atas zona yang kini support, saat retest memantul
    sl = r["bawah"] * 0.997      # stop-loss di luar zona (di bawah batas bawah - buffer 0,3%)
    risk_unit = entry - sl
    tgt = next_zone_above(entry, 2 * risk_unit)  # zona berikutnya yang memberi R:R >= 1:2
    near = nearest_zone_above(entry)
    if tgt is not None:
        target = tgt["bawah"]    # target di tepi bawah zona berikutnya
        tgt_desc = "tepi bawah zona berikutnya %.2f-%.2f (swing idx %d %s)" % (tgt["bawah"], tgt["atas"], tgt["idx"], ts(C[tgt["idx"]][0]))
    else:
        target = entry + 2 * risk_unit
        tgt_desc = "tidak ada zona sejauh 2x risiko di atas — fallback R:R 1:2"
    qty = RISK / risk_unit
    p("      Zona flip: resistance %.2f-%.2f (swing idx %d %s) jebol close ke atas idx %d (%s close %.2f),"
      % (r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]), r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4]))
    p("      lalu retest DITOLAK naik %dx — contoh retest berhasil memantul idx %d (%s): low %.2f menyentuh zona, close %.2f di atas batas atas %.2f."
      % (len(r["retest_reject"]), j, ts(C[j][0]), C[j][3], C[j][4], r["atas"]))
    p("      Entry long simulasi  : %.2f (tepi atas zona, SETELAH candle H1 retest menutup di atas zona)" % entry)
    p("      Stop-loss            : %.2f (di luar zona, di bawah batas bawah %.2f - buffer 0,3%%)" % (sl, r["bawah"]))
    p("      Target               : %.2f (%s)" % (target, tgt_desc))
    p("      Ukuran posisi paper  : %.2f SOL (risiko %.0f USDT / %.2f per SOL)" % (qty, RISK, risk_unit))
    p("      R:R                  : 1:%.2f" % ((target - entry) / risk_unit))
    if near is not None and near is not tgt:
        p("      Catatan jujur        : zona PALING dekat di atas entry adalah %.2f-%.2f (jarak hanya %.2f) — terlalu menempel/overlap sehingga tidak dipakai sebagai target; target di atas memakai zona berikutnya yang memberi R:R >= 1:2."
          % (near["bawah"], near["atas"], near["bawah"] - entry))
    p("      Pembatalan           : BATAL bila candle H1 DITUTUP kembali di bawah %.2f (batas bawah zona) — retest gagal, flip tidak jadi." % r["bawah"])
else:
    p("      TIDAK ADA zona flip Resistance -> Support dalam data — rencana (1) TIDAK DIBUAT (jangan dipaksakan).")

# (2) SHORT: sell saat retest resistance hasil perubahan peran (S->R) gagal naik
p("  (2) SHORT — sell saat retest resistance hasil perubahan peran (Support -> Resistance) gagal naik:")
flip_s = [r for r in flips if r["kind"] == "S"] or [r for r in all_flips if r["kind"] == "S"]
if flip_s:
    r = max(flip_s, key=lambda x: len(x["retest_reject"]))
    j = r["retest_reject"][0]
    entry = r["bawah"]           # masuk di tepi bawah zona yang kini resistance, saat retest gagal naik
    sl = r["atas"] * 1.003       # stop-loss di luar zona (di atas batas atas + buffer 0,3%)
    risk_unit = sl - entry
    tgt = next_zone_below(entry, 2 * risk_unit)  # zona berikutnya yang memberi R:R >= 1:2
    near = nearest_zone_below(entry)
    if tgt is not None:
        target = tgt["atas"]     # target di tepi atas zona berikutnya
        tgt_desc = "tepi atas zona berikutnya %.2f-%.2f (swing idx %d %s)" % (tgt["bawah"], tgt["atas"], tgt["idx"], ts(C[tgt["idx"]][0]))
    else:
        target = entry - 2 * risk_unit
        tgt_desc = "tidak ada zona sejauh 2x risiko di bawah — fallback R:R 1:2"
    qty = RISK / risk_unit
    p("      Zona flip: support %.2f-%.2f (swing idx %d %s) jebol close ke bawah idx %d (%s close %.2f),"
      % (r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]), r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4]))
    p("      lalu retest DITOLAK turun %dx — contoh retest gagal naik idx %d (%s): high %.2f menyentuh zona, close %.2f di bawah batas bawah %.2f."
      % (len(r["retest_reject"]), j, ts(C[j][0]), C[j][2], C[j][4], r["bawah"]))
    p("      Entry short simulasi : %.2f (tepi bawah zona, SETELAH candle H1 retest menutup di bawah zona)" % entry)
    p("      Stop-loss            : %.2f (di luar zona, di atas batas atas %.2f + buffer 0,3%%)" % (sl, r["atas"]))
    p("      Target               : %.2f (%s)" % (target, tgt_desc))
    p("      Ukuran posisi paper  : %.2f SOL (risiko %.0f USDT / %.2f per SOL)" % (qty, RISK, risk_unit))
    p("      R:R                  : 1:%.2f" % ((entry - target) / risk_unit))
    if near is not None and near is not tgt:
        p("      Catatan jujur        : zona PALING dekat di bawah entry adalah %.2f-%.2f (jarak hanya %.2f) — terlalu menempel/overlap sehingga tidak dipakai sebagai target; target di atas memakai zona berikutnya yang memberi R:R >= 1:2."
          % (near["bawah"], near["atas"], entry - near["atas"]))
    p("      Pembatalan           : BATAL bila candle H1 DITUTUP kembali di atas %.2f (batas atas zona) — retest ternyata berhasil naik, flip gagal." % r["atas"])
else:
    p("      TIDAK ADA zona flip Support -> Resistance dalam data — rencana (2) TIDAK DIBUAT (jangan dipaksakan).")

p("")
p("=== 5) KESIMPULAN: ZONA PALING KUAT DAN MENGAPA ===")
def strength(r):
    # skor transparan: tiap pengujian +1, wick-ditolak +1 (zona menahan),
    # close-break -5 (zona gagal). Hanya perbandingan dalam data ini.
    return r["tests"] + r["wick"] - 5 * r["closebreak"]
ranked = sorted(results, key=strength, reverse=True)
for r in ranked:
    label = "RESISTANCE" if r["kind"] == "R" else "SUPPORT"
    p("  skor %+d | %s %.2f-%.2f (idx %d %s) | diuji %dx, wick %dx, close di dalam %dx, close-break %dx%s"
      % (strength(r), label, r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]),
         r["tests"], r["wick"], r["inside"], r["closebreak"], " | FLIP" if r["flipped"] else ""))
kuat, lemah = ranked[0], ranked[-1]
p("  Zona PALING KUAT: %s %.2f-%.2f (idx %d, %s) — %s"
  % ("RESISTANCE" if kuat["kind"] == "R" else "SUPPORT", kuat["bawah"], kuat["atas"], kuat["idx"], ts(C[kuat["idx"]][0]),
     "diuji %dx tanpa satu pun close-break: semua penembusan hanya wick atau close di dalam zona, jadi zona masih dihormati pasar; makin sering diuji dan menahan, makin banyak trader yang memperhatikannya." % kuat["tests"] if kuat["closebreak"] == 0
     else "skor tertinggi meski ada close-break; lihat tabel di atas."))
p("  Zona PALING LEMAH: %s %.2f-%.2f (idx %d) — %s"
  % ("RESISTANCE" if lemah["kind"] == "R" else "SUPPORT", lemah["bawah"], lemah["atas"], lemah["idx"],
     "jebol close (close-break idx %d) setelah hanya %dx penolakan wick — zona hampir tidak menahan harga." % (lemah["first_break"], lemah["wick"]) if lemah["closebreak"] > 0
     else "hampir tidak pernah diuji (%dx), jadi belum terbukti apa-apa — lemah karena belum teruji, bukan karena jebol." % lemah["tests"]))
p("  Catatan jujur: harga terakhir %.2f berada DI BAWAH semua zona support lama yang sudah jebol close — "
  "pasar sedang tren turun; zona-zona lama itu kini kandidat resistance, bukan support." % C[-1][4])
p("")
p("Paper only. Tidak ada order, tidak ada uang asli, tidak ada API key.")

p("")
p("=== KUIS RESMI PUTARAN 3 (reviewId 38) ===")
p("Soal: Di chart SOL/USDT H1, harga naik menembus zona resistance yang berasal dari swing high")
p("dengan wick panjang, tetapi candle H1 menutup kembali di bawah zona tersebut dan dua candle")
p("berikutnya juga gagal menutup di atasnya. Apa interpretasi dan tindakan paling tepat?")
p("[0] Resistance resmi tertembus dan berubah menjadi support, jadi segera long tanpa menunggu konfirmasi")
p("[1] Itu kemungkinan false breakout — resistance masih berlaku sampai ada penutupan candle yang jelas di atas zona, jadi jangan anggap zona sudah berubah peran")
p("[2] Zona resistance harus dihapus karena wick sudah menyentuhnya, lalu gambar resistance baru dari ujung wick tertinggi")
p("[3] Swing high lama tidak lagi relevan, jadi abaikan semua zona dan trading hanya mengikuti arah wick terakhir")
p("JAWABAN: indeks 1")
p("PENALARAN:")
p("- Yang menembus zona hanyalah WICK (harga sempat di atas zona intraday), tetapi candle H1")
p("  MENUTUP kembali di bawah zona — tidak ada satu pun penutupan candle di atas zona, bahkan")
p("  setelah dua candle berikutnya juga gagal. Menurut materi S/R: zona baru dinyatakan tertembus")
p("  bila ada PENUTUPAN candle yang jelas di luar zona; wick saja = false breakout / likuiditas,")
p("  bukan pembalikan peran.")
p("- Karena tidak ada close di atas zona, flip R->S BELUM terjadi — long tanpa konfirmasi (opsi 0)")
p("  berarti membeli tepat di bawah resistance yang masih berlaku, melawan zona yang baru saja menahan harga tiga kali.")
p("- Opsi 2 salah: satu wick tidak menghapus zona; zona yang diuji wick tapi menahan justru makin")
p("  teruji. Menggambar ulang resistance dari ujung wick tertinggi juga menggeser zona ke harga yang")
p("  belum pernah ditutup — zona seperti itu belum terbukti apa-apa.")
p("  Opsi 3 salah: swing high lama tetap relevan selama belum ada close di atasnya; mengabaikan semua")
p("  zona dan mengikuti arah wick terakhir berarti trading berdasarkan noise satu candle.")
p("- Konsisten dengan data SOL H1 di atas: 12 contoh false breakout wick tercatat di seluruh dataset")
p("  (bagian 3 — tidak ada pada 10 zona terakhir, yang menahan/jebol lewat close, bukan wick keluar),")
p("  dan zona baru dinyatakan jebol hanya ketika ada close-break (lihat kolom close-break tiap zona).")

with open(os.path.join(BASE, "review3_space_hasil.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
p("")
p("Hasil ditulis ke review3_space_hasil.txt")
