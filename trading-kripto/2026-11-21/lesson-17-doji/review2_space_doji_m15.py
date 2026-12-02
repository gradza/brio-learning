"""
L17 PUTARAN 2 RESMI (server Space) — "Doji dan Indecision" (id 17), reviewId 17.
Latihan resmi dikerjakan PERSIS seperti perintah server, 35 menit paper, tanpa uang asli.
Aset: ETH/USDT M15. Data: data/ethusdt_15m.json — klines publik Binance (200 candle).
Paper only: tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, dipakai skrip ini):
- Doji: body = |close-open| <= 10% range (range = high-low).
- Jenis doji: dragonfly jika sumbu bawah >= 2x sumbu atas DAN >= 30% range; gravestone jika
  sumbu atas >= 2x sumbu bawah DAN >= 30% range; long-legged jika range >= 1,5x rata-rata
  range seluruh 200 candle; selain itu standar.
- Pergerakan kuat: |perubahan net 5 candle sebelum doji| >= 0,5%
  (net = close candle-1 sebelum doji vs open candle-5 sebelum doji). Arah pergerakan = tanda net.
- Level S/R: swing high/low (jendela +-2) dari 100 candle SEBELUM doji. "Dekat level" =
  jarak close doji ke level swing terdekat <= 1,0%.
- 2 support & 2 resistance terdekat: untuk tiap doji, 2 swing low terbesar di bawah close
  (support) dan 2 swing high terkecil di atas close (resistance) dari 100 candle sebelumnya.
- PREDIKSI (ditulis SEBELUM melihat candle berikutnya — di skrip ini prediksi adalah fungsi
  murni dari info pra-doji: jenis doji + sisi level + arah pergerakan sebelumnya; kode
  prediksi TIDAK membaca candle setelah doji):
    * doji di SUPPORT setelah pergerakan TURUN  -> BERBALIK (naik)
    * doji di RESISTANCE setelah pergerakan NAIK -> BERBALIK (turun)
    * doji di SUPPORT setelah pergerakan NAIK    -> LANJUT (naik, support menahan)
    * doji di RESISTANCE setelah pergerakan TURUN -> LANJUT (turun, resistance menahan)
- SKOR (dinilai SETELAH prediksi, dari candle ke-3): benar jika arah close candle+3 vs
  close doji sesuai prediksi (berbalik = berlawanan arah pergerakan sebelumnya;
  lanjut = searah pergerakan sebelumnya). Salah jika sebaliknya; seri jika close+3 == close doji.
- CATATAN KEJUJURAN DATA: kriteria resmi menuntut 6 doji. Skrip memindai SELURUH 200 candle
  dan melaporkan berapa yang lolos penuh; jika kurang dari 6, kekurangan ditulis apa adanya
  dan TIDAK dipaksakan (lihat bagian hasil).
"""
import json, os
from datetime import datetime, timezone

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21")

def load(fn):
    with open(os.path.join(BASE, "data", fn)) as f:
        raw = json.load(f)
    return [{"t": datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc),
             "o": float(r[1]), "h": float(r[2]), "l": float(r[3]),
             "c": float(r[4]), "v": float(r[5])} for r in raw]

def swings(cs, w=2):
    sh, sl = [], []
    for i in range(w, len(cs) - w):
        if cs[i]["h"] == max(c["h"] for c in cs[i - w:i + w + 1]):
            sh.append((i, cs[i]["h"], cs[i]["t"]))
        if cs[i]["l"] == min(c["l"] for c in cs[i - w:i + w + 1]):
            sl.append((i, cs[i]["l"], cs[i]["t"]))
    return sh, sl

m15 = load("ethusdt_15m.json")
print(f"Data ETH/USDT M15: {len(m15)} candle, {m15[0]['t']} s.d. {m15[-1]['t']} (UTC)")
print(f"Close terakhir: ${m15[-1]['c']:,.2f}\n")
avg_range = sum(c["h"] - c["l"] for c in m15) / len(m15)
print(f"Rata-rata range M15: ${avg_range:,.2f} (ambang long-legged: ${1.5 * avg_range:,.2f})\n")

def doji_type(c):
    rng = c["h"] - c["l"]
    body = abs(c["c"] - c["o"])
    if rng == 0 or body > 0.10 * rng:
        return None
    up = c["h"] - max(c["o"], c["c"])
    lo = min(c["o"], c["c"]) - c["l"]
    if lo >= 2 * up and lo >= 0.30 * rng:
        return "dragonfly", up, lo
    if up >= 2 * lo and up >= 0.30 * rng:
        return "gravestone", up, lo
    if rng >= 1.5 * avg_range:
        return "long-legged", up, lo
    return "standar", up, lo

# ---------- TANDAI DULU 2 SUPPORT & 2 RESISTANCE TERDEKAT (acuan akhir data) ----------
sh_all, sl_all = swings(m15)
lc = m15[-1]["c"]
res_near = sorted(v for _, v, _ in sh_all if v > lc)[:2]
sup_near = sorted((v for _, v, _ in sl_all if v < lc), reverse=True)[:2]
print("=== LEVEL ACUAN — 2 SUPPORT & 2 RESISTANCE TERDEKAT (vs close terakhir "
      f"${lc:,.2f}) ===")
print(f"Resistance: R1 ${res_near[0]:,.2f} (+{(res_near[0]/lc-1)*100:.2f}%), "
      f"R2 ${res_near[1]:,.2f} (+{(res_near[1]/lc-1)*100:.2f}%)")
print(f"Support   : S1 ${sup_near[0]:,.2f} ({(sup_near[0]/lc-1)*100:.2f}%), "
      f"S2 ${sup_near[1]:,.2f} ({(sup_near[1]/lc-1)*100:.2f}%)\n")

# ---------- PREDIKSI: fungsi murni info pra-doji (tidak membaca candle berikut) ----------
def prediksi(jenis, sisi_level, arah_gerak):
    """sisi_level: 'support'/'resistance'; arah_gerak: 'naik'/'turun' (5 candle sebelum)."""
    if sisi_level == "support" and arah_gerak == "turun":
        return "BERBALIK (naik)", f"{jenis} di support setelah turun = penolakan bawah, potensi naik"
    if sisi_level == "resistance" and arah_gerak == "naik":
        return "BERBALIK (turun)", f"{jenis} di resistance setelah naik = penolakan atas, potensi turun"
    if sisi_level == "support" and arah_gerak == "naik":
        return "LANJUT (naik)", f"{jenis} di support setelah naik = support menahan, tren naik lanjut"
    return "LANJUT (turun)", f"{jenis} di resistance setelah turun = resistance menahan, tren turun lanjut"

# ---------- PEMINDAIAN: semua doji yang lolos kriteria penuh ----------
print("=== PEMINDAIAN — DOJI YANG LOLOS KRITERIA PENUH ===")
print("Kriteria: doji (body<=10% range) + |net 5 candle sebelum|>=0,5% + jarak ke level swing <=1,0%.\n")
qual = []
for i, c in enumerate(m15):
    dt = doji_type(c)
    if not dt or i < 10 or i + 3 >= len(m15):
        continue
    jenis, up, lo = dt
    prev = m15[i - 5:i]
    net = (prev[-1]["c"] / prev[0]["o"] - 1) * 100
    if abs(net) < 0.5:
        continue
    arah_gerak = "naik" if net > 0 else "turun"
    prior = m15[max(0, i - 100):i]
    sh, sl = swings(prior)
    levels = [("resistance", v) for _, v, _ in sh] + [("support", v) for _, v, _ in sl]
    near = sorted([(k, v, abs(c["c"] - v) / v * 100) for k, v in levels
                   if abs(c["c"] - v) / v <= 0.010], key=lambda x: x[2])
    if not near:
        continue
    sisi, lvl, dist = near[0]
    sup2 = sorted((v for _, v, _ in sl if v < c["c"]), reverse=True)[:2]
    res2 = sorted(v for _, v, _ in sh if v > c["c"])[:2]
    qual.append({"idx": i, "c": c, "jenis": jenis, "up": up, "lo": lo,
                 "net": net, "arah": arah_gerak, "sisi": sisi, "lvl": lvl, "dist": dist,
                 "sup2": sup2, "res2": res2})
print(f"Doji total di 200 candle M15: "
      f"{sum(1 for c in m15 if doji_type(c))} | yang lolos kriteria penuh: {len(qual)}")
for q in qual:
    print(f"  - idx {q['idx']:3d} {q['c']['t']:%Y-%m-%d %H:%M} UTC {q['jenis']:11s} "
          f"net5 {q['net']:+.2f}% ({q['arah']}) dekat {q['sisi']} ${q['lvl']:,.2f} ({q['dist']:.2f}%)")
print()

# ---------- UJI KONFIRMASI: 6 doji ----------
chosen = qual[:6]  # 6 pertama kronologis yang lolos penuh
print(f"=== UJI KONFIRMASI DOJI — {len(chosen)} DOJI DIPAKAI "
      f"(target resmi 6; {'TERPENUHI' if len(chosen) == 6 else 'TIDAK TERPENUHI — lihat catatan'}) ===\n")
benar = 0
salah_list = []
for n, q in enumerate(chosen, 1):
    i, c = q["idx"], q["c"]
    rng = c["h"] - c["l"]
    body = abs(c["c"] - c["o"])
    pred, alasan = prediksi(q["jenis"], q["sisi"], q["arah"])
    print(f"{n}. {c['t']:%Y-%m-%d %H:%M} UTC — {q['jenis']} | O ${c['o']:,.2f} H ${c['h']:,.2f} "
          f"L ${c['l']:,.2f} C ${c['c']:,.2f} | body ${body:.2f} ({body/rng*100:.1f}% range) | "
          f"sumbu atas ${q['up']:.2f} bawah ${q['lo']:.2f}")
    print(f"   Level: support terdekat {[f'${v:,.2f}' for v in q['sup2']]} | "
          f"resistance terdekat {[f'${v:,.2f}' for v in q['res2']]}")
    print(f"   Konteks: 5 candle sebelum net {q['net']:+.2f}% ({q['arah']}); doji {q['dist']:.2f}% "
          f"dari {q['sisi']} ${q['lvl']:,.2f}")
    print(f"   PREDIKSI (sebelum melihat candle berikut): {pred} — {alasan}.")
    # --- baru sekarang lihat 3 candle berikut (penilaian) ---
    f1, f2, f3 = m15[i + 1], m15[i + 2], m15[i + 3]
    d3 = (f3["c"] / c["c"] - 1) * 100
    arah3 = "naik" if f3["c"] > c["c"] else ("turun" if f3["c"] < c["c"] else "datar")
    if pred.startswith("BERBALIK"):
        want = "turun" if q["arah"] == "naik" else "naik"
    else:
        want = q["arah"]
    ok = (arah3 == want)
    benar += 1 if ok else 0
    if not ok:
        salah_list.append((n, c["t"], q["jenis"], pred, d3))
    print(f"   3 candle berikut: +1 {f1['t']:%H:%M} close ${f1['c']:,.2f} | "
          f"+2 {f2['t']:%H:%M} close ${f2['c']:,.2f} | "
          f"+3 {f3['t']:%H:%M} close ${f3['c']:,.2f} ({d3:+.2f}% vs close doji, arah {arah3})")
    print(f"   SKOR: {'BENAR' if ok else 'SALAH'} (prediksi {pred.split(' ')[0].lower()} "
          f"= arah candle ke-3 harus {want}; aktual {arah3})\n")
print(f"AKURASI: {benar}/{len(chosen)} = {benar/len(chosen)*100:.0f}% "
      f"(dinilai dari arah candle ke-3 vs close doji).\n")

print("=== KESIMPULAN ===")
for (n, t, jenis, pred, d3) in salah_list:
    print(f"Kasus GAGAL #{n}: {t:%Y-%m-%d %H:%M} UTC {jenis} — prediksi {pred}, "
          f"tetapi candle ke-3 bergerak {d3:+.2f}% (berlawanan). Bukti bahwa doji di level "
          f"pun bukan jaminan: konfirmasi candle berikut tetap wajib.")
print("Doji yang terkonfirmasi paling bisa diandalkan: doji jenis jelas (dragonfly di support "
      "setelah turun / gravestone di resistance setelah naik) yang muncul TEPAT di level yang "
      "sudah teruji, setelah pergerakan kuat, DAN dikonfirmasi candle berikut searah prediksi. "
      "Dalam uji ini skor dihitung dari arah candle ke-3 — sampel hanya 6 doji sehingga akurasi "
      "di atas BUKAN bukti statistik, melainkan latihan membaca konteks.")
print("Doji paling sering gagal: doji standar (body kecil tanpa ekor dominan) yang jauh dari "
      "level penting, setelah pergerakan lemah, atau doji di tengah ranging — di sana doji hanya "
      "mencerminkan keraguan sesaat tanpa tekanan jual/beli yang jelas, sehingga arah candle "
      "berikutnya acak. Aturan praktis L17: tanpa level + tanpa pergerakan kuat sebelumnya + "
      "tanpa konfirmasi, doji = abaikan, jangan entry.")
if len(qual) > 6:
    print(f"Catatan data: ada {len(qual)} doji lolos penuh; 6 pertama kronologis dipakai, "
          f"sisanya tidak diuji di sini.")
elif len(qual) < 6:
    print(f"Catatan data: hanya {len(qual)} doji lolos kriteria penuh dari 200 candle M15 — "
          "kekurangan TIDAK dipaksakan dengan melonggarkan definisi diam-diam.")

# ---------- KUIS RESMI PUTARAN 2 (server Space, reviewId 17) ----------
print("""
=== KUIS RESMI PUTARAN 2 — L17 (server Space, reviewId 17) ===
Pertanyaan: "BTC naik 12% dalam tiga hari hingga menyentuh resistance kuat yang sebelumnya
tiga kali menolak harga. Di puncak itu muncul gravestone doji berekor atas panjang, lalu
candle berikutnya ditutup merah di bawah badan doji. Sebagai trader pemula dengan posisi
long yang masih terbuka, apa langkah paling bijak berdasarkan konsep doji dan konfirmasi?"
Opsi [0]: "Langsung menambah posisi long karena doji berarti harga pasti berbalik naik"
Opsi [1]: "Menutup sebagian posisi / memperketat stop-loss dan menunggu konfirmasi lanjutan,
           karena doji plus candle merah memberi sinyal keraguan dan potensi pembalikan"
Opsi [2]: "Mengabaikan doji karena hanya satu candle dan langsung memasang short dengan
           leverage besar tanpa stop-loss"
Opsi [3]: "Membeli lagi di harga yang sama karena ekor atas panjang menunjukkan pembeli masih
           sangat kuat"
PENALARAN (ditulis, bukan tebak):
- Konteksnya lengkap dan semuanya mengarah ke keraguan di puncak: +12% dalam 3 hari (pergerakan
  kuat), resistance yang SUDAH 3x menolak harga (level teruji), gravestone doji = ekor atas
  panjang berarti pembeli sempat mendorong naik lalu DITOLAK ke bawah (bukan pembeli kuat —
  justru penjual menang di ujung candle), lalu candle merah menutup DI BAWAH badan doji =
  konfirmasi pertama bahwa tekanan jual berlanjut.
- Opsi [1] benar karena: (a) tidak panik jual semua — doji + 1 candle merah adalah sinyal
  keraguan/potensi pembalikan, bukan kepastian reversal; (b) menutup sebagian / memperketat
  stop adalah manajemen risiko yang proporsional untuk pemula dengan posisi terbuka;
  (c) menunggu konfirmasi lanjutan sesuai ajaran L17 (doji butuh konfirmasi).
- Opsi [0] salah: doji TIDAK berarti harga pasti berbalik naik; gravestone di puncak justru
  sinyal keraguan/bearish, dan menambah long di resistance 3x menolak = melawan sinyal.
- Opsi [2] salah ganda: mengabaikan konteks lalu short leverage besar TANPA stop-loss adalah
  kebalikan dari manajemen risiko; satu doji juga belum cukup untuk entry short agresif.
- Opsi [3] salah: ekor atas panjang pada gravestone menunjukkan penolakan dari atas (penjual
  menekan turun), bukan pembeli kuat; membeli lagi di resistance yang sama = menambah risiko
  di titik yang baru saja menolak harga.
JAWABAN: indeks 1
""")
print("Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.")
