#!/usr/bin/env python3
"""
L10 S/R Horizontal — PUTARAN 2 RESMI (reviewId 25), Trading Kripto 2026-11-21.
Data nyata: klines publik Binance SOL/USDT H1, 200 candle
(2026-11-12 20:00 s/d 2026-11-21 03:00 UTC), file data/solusdt_1h.json.
Paper trading saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit):
- Swing high: candle i yang high-nya >= semua high pada 2 candle di kiri dan
  2 candle di kanan, dan > high tetangga langsung (i-1 dan i+1).
  Swing low: analog dengan low.
- "4 swing high / 4 swing low terakhir": 4 swing terakhir secara kronologis.
- Zona (bukan garis tipis): dari 3 candle pembentuk swing (i-1, i, i+1):
    Resistance: batas atas = max(high ketiganya) [ujung wick],
                batas bawah = min(close ketiganya) [badan candle terendah].
    Support:    batas bawah = min(low ketiganya) [ujung wick],
                batas atas = max(close ketiganya) [badan candle tertinggi].
  Jadi lebar zona = rentang wick s/d body di sekitar swing.
- Pengujian zona (dihitung untuk candle j > i+1, setelah zona terbentuk):
  Sebuah candle DIANGGAP MENGUJI zona hanya bila range-nya MENYENTUH zona, yaitu
  low[j] <= batas atas DAN high[j] >= batas bawah (candle yang seluruhnya di luar
  zona tanpa menyentuhnya TIDAK dihitung — ini mencegah candle yang sudah jauh
  di bawah support jebol dihitung berulang kali sebagai "break" baru).
    Resistance: diuji bila high[j] >= batas bawah DAN low[j] <= batas atas.
      - "wick saja"  : close[j] < batas bawah (masuk zona lalu tutup kembali di bawahnya -> ditolak).
      - "close di dalam zona": batas bawah <= close[j] <= batas atas.
      - "close-break": close[j] > batas atas (candle H1 menutup penuh di atas zona).
    Support: diuji bila low[j] <= batas atas DAN high[j] >= batas bawah.
      - "wick saja"  : close[j] > batas atas (tutup kembali di atasnya -> ditahan).
      - "close di dalam zona": batas bawah <= close[j] <= batas atas.
      - "close-break": close[j] < batas bawah (candle H1 menutup penuh di bawah zona).
  Setelah close-break pertama, candle berikutnya yang menyentuh zona dari sisi
  berlawanan lalu menutup kembali di sisi berlawanan itu = RETEST DITOLAK
  (bukan close-break baru): untuk support yang jebol, retest = high menyentuh
  zona tapi close tetap < batas bawah; untuk resistance yang jebol, retest =
  low menyentuh zona tapi close tetap > batas atas.
- Zona flip (berubah peran): support -> resistance bila (a) ada close-break di
  bawah zona, lalu (b) ada candle berikutnya yang high-nya menyentuh zona dari
  bawah tapi close-nya tetap di bawah batas bawah (retest ditolak). Sebaliknya
  untuk resistance -> support.
- Pembatalan rencana: candle H1 ditutup kembali di sisi berlawanan zona.
- Akun paper nominal: 10.000 USDT (simulasi saja). Risiko 0,5% = 50 USDT/rencana.
"""
import json, datetime, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "solusdt_1h.json")

def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

raw = json.load(open(DATA))
# [open_time, open, high, low, close, volume, ...]
C = [(c[0], float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5])) for c in raw]
N = len(C)
out = []
def p(s=""):
    out.append(s)
    print(s)

p("L10 S/R HORIZONTAL — PUTARAN 2 RESMI (reviewId 25)")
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
last_sh = swing_high[-4:]
last_sl = swing_low[-4:]

def zone(i, kind):
    seg = C[i-1:i+2]
    if kind == "R":
        return max(c[2] for c in seg), min(c[4] for c in seg)  # atas (wick), bawah (body)
    return max(c[4] for c in seg), min(c[3] for c in seg)      # atas (body), bawah (wick)

def analyse(i, kind):
    """Kembalikan dict hasil pengujian zona swing pada idx i."""
    atas, bawah = zone(i, kind)
    tests, wick, inside, closebreak, first_break = 0, 0, 0, 0, None
    retest_reject = []   # candle setelah close-break yang menguji zona dari sisi berlawanan lalu ditolak
    broke = False
    for j in range(i + 2, N):
        t, o, h, l, cl, v = C[j]
        # uji hanya bila range candle menyentuh zona
        if h < bawah or l > atas:
            continue
        tests += 1
        if kind == "R":
            if cl > atas:
                if not broke:
                    closebreak += 1
                    first_break = j
                    broke = True
                else:
                    retest_reject.append(j)   # dari atas, menutup di atas -> resistance jadi support, ditolak naik
            elif cl < bawah:
                wick += 1
            else:
                inside += 1
        else:
            if cl < bawah:
                if not broke:
                    closebreak += 1
                    first_break = j
                    broke = True
                else:
                    retest_reject.append(j)   # dari bawah, menutup di bawah -> support jadi resistance, ditolak turun
            elif cl > atas:
                wick += 1
            else:
                inside += 1
    return dict(idx=i, kind=kind, atas=atas, bawah=bawah, tests=tests, wick=wick,
                inside=inside, closebreak=closebreak, first_break=first_break,
                retest_reject=retest_reject, flipped=(first_break is not None and len(retest_reject) > 0))

results = []
p("=== 1) 4 SWING HIGH TERAKHIR -> ZONA RESISTANCE ===")
for i in last_sh:
    r = analyse(i, "R")
    results.append(r)
    p("  idx %3d | %s | high %.2f close %.2f | zona %.2f - %.2f (lebar %.2f)"
      % (i, ts(C[i][0]), C[i][2], C[i][4], r["bawah"], r["atas"], r["atas"] - r["bawah"]))
    p("      diuji %dx | wick saja %dx | close di dalam zona %dx | close-break ke atas %dx%s"
      % (r["tests"], r["wick"], r["inside"], r["closebreak"],
         (" | CLOSE-BREAK PERTAMA idx %d %s close %.2f" % (r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4])) if r["first_break"] is not None else ""))
    if r["retest_reject"]:
        p("      retest-ditolak setelah break (flip R->S?): %s" % [("%d %s" % (j, ts(C[j][0]))) for j in r["retest_reject"][:5]])

p("")
p("=== 2) 4 SWING LOW TERAKHIR -> ZONA SUPPORT ===")
for i in last_sl:
    r = analyse(i, "S")
    results.append(r)
    p("  idx %3d | %s | low %.2f close %.2f | zona %.2f - %.2f (lebar %.2f)"
      % (i, ts(C[i][0]), C[i][3], C[i][4], r["bawah"], r["atas"], r["atas"] - r["bawah"]))
    p("      diuji %dx | wick saja %dx | close di dalam zona %dx | close-break ke bawah %dx%s"
      % (r["tests"], r["wick"], r["inside"], r["closebreak"],
         (" | CLOSE-BREAK PERTAMA idx %d %s close %.2f" % (r["first_break"], ts(C[r["first_break"]][0]), C[r["first_break"]][4])) if r["first_break"] is not None else ""))
    if r["retest_reject"]:
        p("      retest-ditolak setelah break (flip S->R): %s" % [("%d %s" % (j, ts(C[j][0]))) for j in r["retest_reject"][:5]])

p("")
p("=== 3) ZONA YANG BERUBAH PERAN (FLIP) ===")
flips = [r for r in results if r["flipped"]]
p("Pada 8 zona terakhir: %s" % ("ADA %d flip" % len(flips) if flips else "TIDAK ADA flip yang memenuhi definisi."))
# Cari juga di SELURUH swing dalam dataset (latihan meminta minimal satu zona flip):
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
all_flip_s = [r for r in all_flips if r["kind"] == "S"]

# ---- Rencana paper trading ----
PAPER_ACCOUNT = 10000.0
RISK = 0.005 * PAPER_ACCOUNT  # 50 USDT
p("")
p("=== 4) RENCANA PAPER TRADING (risiko simulasi 0,5%% = %.0f USDT per rencana, akun paper %.0f USDT) ===" % (RISK, PAPER_ACCOUNT))

# (a) Retest zona flip setelah breakout + close jelas
p("  (a) RETEST ZONA FLIP (short simulasi pada retest resistance hasil flip S->R):")
# Utamakan flip dari 8 zona terakhir; bila tidak ada, pakai flip dari seluruh dataset.
flip_last8 = [r for r in flips if r["kind"] == "S"]
flip_s = flip_last8 if flip_last8 else all_flip_s
flip_source = "8 zona terakhir" if flip_last8 else "seluruh dataset (8 zona terakhir tidak punya flip S->R)"
if flip_s:
    r = max(flip_s, key=lambda x: len(x["retest_reject"]))
    j = r["retest_reject"][0]
    entry = r["bawah"]            # masuk di tepi bawah zona yang kini resistance
    sl = r["atas"] * 1.003        # stop-loss di luar zona (di atas batas atas + buffer 0,3%)
    risk_unit = entry - sl if entry > sl else None
    # entry di bawah zona untuk short: SL harus DI ATAS entry. entry=bawah zona, SL=atas zona*1.003 -> benar, SL > entry.
    risk_unit = sl - entry
    target = entry - 2 * risk_unit
    qty = RISK / risk_unit
    p("      Zona flip: support %.2f-%.2f (swing idx %d %s) jebol close idx %d, retest ditolak idx %d (%s, high %.2f close %.2f)."
      % (r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]), r["first_break"], j, ts(C[j][0]), C[j][2], C[j][4]))
    p("      (Zona flip dari %s.)" % flip_source)
    p("      Entry short simulasi : %.2f (tepi bawah zona, saat retest ditolak + candle H1 tutup di bawah zona)" % entry)
    p("      Stop-loss            : %.2f (di luar zona, di atas batas atas %.2f + buffer 0,3%%)" % (sl, r["atas"]))
    p("      Target               : %.2f (rasio risk:reward 1:2, risiko %.2f USDT per SOL)" % (target, risk_unit))
    p("      Ukuran posisi paper  : %.2f SOL (risiko %.0f USDT / %.2f)" % (qty, RISK, risk_unit))
    p("      R:R                  : 1:%.1f" % ((entry - target) / risk_unit))
    p("      Pembatalan           : BATAL bila candle H1 DITUTUP kembali di atas %.2f (batas atas zona) — asumsi flip gagal." % r["atas"])
else:
    p("      TIDAK ADA zona flip S->R pada 8 zona terakhir — rencana (a) TIDAK DIBUAT (jangan dipaksakan).")
    p("      Yang ada: close-break support tanpa retest-ditolak yang tercatat; menunggu retest dulu sebelum short.")

# (b) Pantulan di dalam zona yang belum ditembus
p("  (b) PANTULAN DI ZONA UTUH (long simulasi pada support yang belum close-break):")
intact = [r for r in results if r["kind"] == "S" and r["closebreak"] == 0]
if intact:
    r = max(intact, key=lambda x: (x["tests"], -x["idx"]))
    entry = r["atas"]             # masuk di tepi atas zona saat pantulan terkonfirmasi (close di atas zona)
    sl = r["bawah"] * 0.997       # stop-loss di luar zona (di bawah batas bawah - buffer 0,3%)
    risk_unit = entry - sl
    target = entry + 2 * risk_unit
    qty = RISK / risk_unit
    p("      Zona utuh: support %.2f-%.2f (swing idx %d %s) | diuji %dx, wick saja %dx, close-break 0x — BELUM ditembus."
      % (r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]), r["tests"], r["wick"]))
    p("      Entry long simulasi  : %.2f (tepi atas zona, SETELAH candle H1 yang menyentuh zona menutup kembali di atas zona)" % entry)
    p("      Stop-loss            : %.2f (di luar zona, di bawah batas bawah %.2f - buffer 0,3%%)" % (sl, r["bawah"]))
    p("      Target               : %.2f (rasio risk:reward 1:2, risiko %.2f USDT per SOL)" % (target, risk_unit))
    p("      Ukuran posisi paper  : %.2f SOL (risiko %.0f USDT / %.2f)" % (qty, RISK, risk_unit))
    p("      R:R                  : 1:%.1f" % ((target - entry) / risk_unit))
    p("      Pembatalan           : BATAL bila candle H1 DITUTUP di bawah %.2f (batas bawah zona) — support gagal, asumsi pantulan batal." % r["bawah"])
else:
    p("      TIDAK ADA zona support utuh pada 4 swing low terakhir — rencana (b) TIDAK DIBUAT (jangan dipaksakan).")

p("")
p("=== 5) KESIMPULAN: ZONA TERKUAT & TERLEMAH ===")
def strength(r):
    # skor sederhana & transparan: tiap pengujian +1, wick-ditolak +1 (zona menahan),
    # close-break -5 (zona gagal). Bukan ukuran baku, hanya perbandingan dalam data ini.
    return r["tests"] + r["wick"] - 5 * r["closebreak"]
ranked = sorted(results, key=strength, reverse=True)
for r in ranked:
    label = ("RESISTANCE" if r["kind"] == "R" else "SUPPORT")
    p("  skor %+d | %s %.2f-%.2f (idx %d %s) | diuji %dx, wick %dx, close-break %dx%s"
      % (strength(r), label, r["bawah"], r["atas"], r["idx"], ts(C[r["idx"]][0]),
         r["tests"], r["wick"], r["closebreak"], " | FLIP" if r["flipped"] else ""))
kuat, lemah = ranked[0], ranked[-1]
p("  Zona PALING KUAT: %s %.2f-%.2f (idx %d) — %s"
  % ("RESISTANCE" if kuat["kind"] == "R" else "SUPPORT", kuat["bawah"], kuat["atas"], kuat["idx"],
     "diuji %dx tanpa satu pun close-break (semua penembusan hanya wick / close di dalam zona), jadi zona masih dihormati pasar." % kuat["tests"] if kuat["closebreak"] == 0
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
p("=== KUIS RESMI PUTARAN 2 (reviewId 25) ===")
p("Soal: Di chart BTC/USDT H1, harga turun menembus zona support $65.000-$64.200, tetapi")
p("candle H1 ditutup kembali di atas $65.000 dan candle berikutnya membentuk higher low.")
p("Apa interpretasi paling tepat tentang zona tersebut?")
p("[0] Support telah berubah menjadi resistance, sehingga zona itu kini harus dipakai untuk short.")
p("[1] Penembusan hanya berupa wick/false break; support masih dianggap valid sampai ada penutupan candle di bawah zona.")
p("[2] Zona support harus dihapus karena sekali ditembus wick, zona itu tidak lagi berguna.")
p("[3] Harga dipastikan akan langsung naik ke resistance berikutnya tanpa menguji ulang zona $65.000.")
p("JAWABAN: indeks 1")
p("PENALARAN:")
p("- Yang menembus zona hanyalah WICK (harga sempat di bawah $64.200 intraday), tetapi candle H1")
p("  MENUTUP kembali di atas $65.000 — tidak ada penutupan candle di bawah zona.")
p("- Menurut materi S/R: zona baru dinyatakan gagal bila ada PENUTUPAN candle di luar zona;")
p("  wick saja = false break / likuiditas, bukan pembalikan peran.")
p("- Candle berikutnya membentuk higher low = pembeli masih mempertahankan area itu; ini justru")
p("  memperkuat bahwa support masih valid, bukan melemahkannya.")
p("- Opsi 0 salah: flip S->R butuh close di bawah zona dulu, belum terjadi.")
p("  Opsi 2 salah: satu wick tidak menghapus zona; zona yang sering diuji wick tapi menahan justru teruji.")
p("  Opsi 3 salah: 'dipastikan langsung naik tanpa retest' adalah kepastian yang tidak bisa")
p("  disimpulkan dari satu false break; retest masih sangat mungkin terjadi.")
p("- Konsisten dengan data SOL H1 di atas: banyak zona support yang hanya ditembus wick lalu menahan,")
p("  dan baru dinyatakan jebol ketika ada close-break (lihat kolom close-break pada tiap zona).")

with open(os.path.join(BASE, "review2_space_hasil.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
p("")
p("Hasil ditulis ke review2_space_hasil.txt")
