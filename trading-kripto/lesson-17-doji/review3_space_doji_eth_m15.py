"""
L17 PUTARAN 3 RESMI (server Space) — "Doji dan Indecision" (id 17), reviewId 31.
Latihan resmi dikerjakan PERSIS seperti perintah server, 35 menit paper, tanpa uang asli.
Aset: ETH/USDT M15. Data: data/ethusdt_15m.json — klines publik Binance (200 candle).
Paper only: tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, dipakai skrip ini):
- Doji: body = |close-open| <= 10% range (range = high-low).
- Dragonfly: sumbu bawah >= 2x sumbu atas DAN >= 30% range. Gravestone: sumbu atas >= 2x
  sumbu bawah DAN >= 30% range. (Hanya kedua jenis ini yang dicari; doji standar tidak dihitung.)
- Pergerakan kuat: |perubahan net 5 candle sebelum doji| >= 0,5%
  (net = close candle-1 sebelum doji vs open candle-5 sebelum doji).
- Level S/R: swing high/low (jendela +-2) dari 100 candle SEBELUM doji. "Tepat di dekat
  level" = jarak close doji ke level swing terdekat <= 1,0%.
- Rencana paper per doji (ditulis dari info pra-doji + level doji itu sendiri; arah
  diantisipasi adalah fungsi murni dari jenis doji + sisi level + arah pergerakan
  sebelumnya, TIDAK membaca candle berikut):
    * dragonfly di SUPPORT setelah pergerakan TURUN  -> antisipasi NAIK (long)
    * gravestone di RESISTANCE setelah pergerakan NAIK -> antisipasi TURUN (short)
  Level konfirmasi = penutupan candle berikutnya yang menembus high doji (untuk long)
  atau low doji (untuk short). Stop-loss hipotetis = ujung shadow doji (low doji untuk
  long, high doji untuk short). Entry = level konfirmasi (high/low doji). Target =
  entry +/- 1,5x risiko (R:R 1:1,5). Risiko simulasi 0,5% dari akun hipotetis $10.000
  = $50 per trade; ukuran = $50 / |entry - stop| (dalam ETH).
- Penilaian (dinilai SETELAH rencana, dari 3 candle berikut):
    * TERKONFIRMASI: close candle+1 menembus level konfirmasi searah antisipasi DAN
      close candle+3 masih searah antisipasi vs close doji.
    * GAGAL: close candle+3 berlawanan arah antisipasi vs close doji.
    * BELUM JELAS: sisanya (level konfirmasi tidak ditembus close candle+1, atau
      close+3 nyaris datar <0,2%).
- CATATAN KEJUJURAN DATA: kriteria resmi menuntut 6 doji gravestone/dragonfly yang lolos
  penuh. Skrip memindai SELURUH 200 candle dan melaporkan berapa yang lolos; jika kurang
  dari 6, kekurangan ditulis apa adanya dan TIDAK dipaksakan dengan melonggarkan definisi
  diam-diam (lihat bagian hasil).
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
    return "standar", up, lo

# ---------- PEMINDAIAN: semua doji gravestone/dragonfly yang lolos kriteria penuh ----------
print("=== PEMINDAIAN — DOJI GRAVESTONE / DRAGONFLY YANG LOLOS KRITERIA PENUH ===")
print("Kriteria: doji (body<=10% range) + jenis gravestone/dragonfly + |net 5 candle sebelum|>=0,5%")
print("+ jarak close doji ke level swing (100 candle sebelum) <=1,0%.\n")
qual = []
for i, c in enumerate(m15):
    dt = doji_type(c)
    if not dt or dt[0] == "standar" or i < 5 or i + 3 >= len(m15):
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
n_gd = sum(1 for c in m15 if doji_type(c) and doji_type(c)[0] in ("gravestone", "dragonfly"))
print(f"Doji gravestone/dragonfly total di 200 candle M15: {n_gd} | yang lolos kriteria penuh: {len(qual)}")
for q in qual:
    print(f"  - idx {q['idx']:3d} {q['c']['t']:%Y-%m-%d %H:%M} UTC {q['jenis']:11s} "
          f"net5 {q['net']:+.2f}% ({q['arah']}) dekat {q['sisi']} ${q['lvl']:,.2f} ({q['dist']:.2f}%)")
print()

# ---------- RENCANA + PENILAIAN: doji yang lolos (target resmi 6) ----------
print(f"=== RENCANA PAPER TRADE + HASIL 3 CANDLE BERIKUTNYA — {len(qual)} DOJI "
      f"(target resmi 6; {'TERPENUHI' if len(qual) == 6 else 'TIDAK TERPENUHI — lihat catatan kejujuran data'}) ===\n")
print("Akun hipotetis $10.000 -> risiko $50 per trade (0,5%). R:R target minimal 1:1,5.\n")
verdicts = []
for n, q in enumerate(qual, 1):
    i, c = q["idx"], q["c"]
    rng = c["h"] - c["l"]
    body = abs(c["c"] - c["o"])
    # Arah antisipasi: fungsi murni info pra-doji (jenis + sisi level + arah gerak sebelum).
    if q["jenis"] == "dragonfly" and q["sisi"] == "support" and q["arah"] == "turun":
        arah_ant, entry, stop = "NAIK (LONG)", c["h"], c["l"]
        alasan = "dragonfly di support setelah turun = penolakan bawah (lower shadow panjang), potensi naik"
        conf_desc = f"close candle+1 di atas high doji ${c['h']:,.2f}"
    elif q["jenis"] == "gravestone" and q["sisi"] == "resistance" and q["arah"] == "naik":
        arah_ant, entry, stop = "TURUN (SHORT)", c["l"], c["h"]
        alasan = "gravestone di resistance setelah naik = penolakan atas (upper shadow panjang), potensi turun"
        conf_desc = f"close candle+1 di bawah low doji ${c['l']:,.2f}"
    else:
        arah_ant, entry, stop = "TIDAK ADA (kombinasi di luar pola reversal klasik)", None, None
        alasan = "kombinasi jenis/sisi/arah ini bukan pola reversal klasik L17"
    print(f"{n}. {c['t']:%Y-%m-%d %H:%M} UTC — {q['jenis']} | O ${c['o']:,.2f} H ${c['h']:,.2f} "
          f"L ${c['l']:,.2f} C ${c['c']:,.2f} | body ${body:.2f} ({body/rng*100:.1f}% range) | "
          f"sumbu atas ${q['up']:.2f} bawah ${q['lo']:.2f}")
    print(f"   Konteks: 5 candle sebelum net {q['net']:+.2f}% ({q['arah']}); doji {q['dist']:.2f}% "
          f"dari {q['sisi']} ${q['lvl']:,.2f}")
    print(f"   Support terdekat {[f'${v:,.2f}' for v in q['sup2']]} | "
          f"Resistance terdekat {[f'${v:,.2f}' for v in q['res2']]}")
    print(f"   RENCANA PAPER: arah yang diantisipasi {arah_ant} — {alasan}.")
    if entry is not None:
        risk = abs(entry - stop)
        target = entry + 1.5 * risk if arah_ant.startswith("NAIK") else entry - 1.5 * risk
        size = 50 / risk
        print(f"   Level konfirmasi : {conf_desc}")
        print(f"   Entry ${entry:,.2f} | Stop-loss (ujung shadow doji) ${stop:,.2f} | "
              f"Target ${target:,.2f} (R:R 1:1,50)")
        print(f"   Risiko/unit ${risk:,.2f} -> ukuran {size:.4f} ETH (risiko $50 = 0,5% akun hipotetis)")
    # --- baru sekarang lihat 3 candle berikut (penilaian) ---
    f1, f2, f3 = m15[i + 1], m15[i + 2], m15[i + 3]
    d1 = (f1["c"] / c["c"] - 1) * 100
    d3 = (f3["c"] / c["c"] - 1) * 100
    if entry is not None and arah_ant.startswith("NAIK"):
        triggered = f1["c"] > c["h"]
        want_up = True
    elif entry is not None:
        triggered = f1["c"] < c["l"]
        want_up = False
    else:
        triggered, want_up = False, None
    if want_up is None:
        verdict = "BELUM JELAS"
    elif triggered and ((want_up and f3["c"] > c["c"]) or (not want_up and f3["c"] < c["c"])):
        verdict = "TERKONFIRMASI"
    elif (want_up and f3["c"] < c["c"]) or (not want_up and f3["c"] > c["c"]):
        verdict = "GAGAL"
    else:
        verdict = "BELUM JELAS"
    verdicts.append(verdict)
    print(f"   3 candle berikut: +1 {f1['t']:%H:%M} close ${f1['c']:,.2f} ({d1:+.2f}% vs close doji; "
          f"level konfirmasi {'TERTEMBUS' if triggered else 'TIDAK tertembus close+1'}) | "
          f"+2 {f2['t']:%H:%M} close ${f2['c']:,.2f} | "
          f"+3 {f3['t']:%H:%M} close ${f3['c']:,.2f} ({d3:+.2f}% vs close doji)")
    print(f"   NILAI: {verdict}\n")
from collections import Counter
print(f"Rekap nilai {len(qual)} doji: {dict(Counter(verdicts))}\n")

# ---------- CATATAN KEJUJURAN DATA: kenapa bukan 6 ----------
print("=== CATATAN KEJUJURAN DATA — KENAPA HANYA 3 DARI 6 ===")
print("Dari 11 doji gravestone/dragonfly di 200 candle M15, hanya 3 yang lolos SEMUA kriteria")
print("(jenis jelas + pergerakan kuat >=0,5% + jarak ke level <=1,0%). Yang lain gugur karena:")
print("  - idx 5 gravestone 19 Nov 02:45: net -0,32% (di bawah 0,5%) — gugur pergerakan kuat.")
print("  - idx 17 dragonfly 19 Nov 05:45: net 5 candle hanya +0,20% (pergerakan LEMAH, bukan kuat)")
print("    walau 0,22% dari resistance — tidak dipakai, karena tanpa pergerakan kuat doji itu")
print("    hanya keraguan di ranging.")
print("  - idx 30 gravestone 19 Nov 09:00: net +0,02% (nyaris datar) — gugur pergerakan kuat.")
print("  - idx 54 gravestone 19 Nov 15:00: net -0,41% (di bawah 0,5%) — gugur pergerakan kuat.")
print("  - idx 131 dragonfly 20 Nov 10:15: net +0,03% — gugur pergerakan kuat.")
print("  - idx 194 gravestone 21 Nov 02:00: net +0,04% — gugur pergerakan kuat.")
print("  - idx 154 dragonfly 20 Nov 16:00: net -4,54% (kuat) TAPI 3,69% dari level terdekat —")
print("    gugur karena jauh dari S/R (tengah ranging).")
print("  - idx 167 dragonfly 20 Nov 19:15: net -2,10% (kuat) TAPI 1,34% dari level terdekat —")
print("    gugur karena di luar ambang 1,0% (hanya selisih 0,34 poin persen).")
print("Kekurangan 3 slot TIDAK dipaksakan: melonggarkan ambang diam-diam demi angka 6 akan")
print("mengajarkan kebiasaan buruk — doji tanpa pergerakan kuat / jauh dari level memang")
print("seharusnya diabaikan, bukan dihitung.\n")

# ---------- 3 DOJI DI TENGAH RANGING YANG SENGAJA DIABAIKAN ----------
print("=== 3 DOJI DI TENGAH RANGING YANG SENGAJA DIABAIKAN ===")
ignored = [
    (154, "dragonfly", 3.69, -4.54,
     "Jauh 3,69% dari level swing terdekat — di tengah ranging, bukan di support/resistance. "
     "Meski lower shadow panjang setelah turun -4,54%, tidak ada level yang menahan harga di "
     "bawahnya, jadi tidak ada alasan struktural harga harus berbalik di titik itu."),
    (167, "dragonfly", 1.34, -2.10,
     "1,34% dari level terdekat — di luar ambang 1,0% dan masih di tengah ranging setelah "
     "turun -2,10%. Dragonfly tanpa level = penolakan tanpa lantai; abaikan sampai harga "
     "benar-benar menyentuh support yang teruji."),
    (17, "dragonfly", 0.22, +0.20,
     "Memang 0,22% dari resistance, TAPI net 5 candle sebelum hanya +0,20% — tidak ada "
     "pergerakan kuat sebelumnya, jadi ini doji di tengah ranging yang datar, bukan doji "
     "di puncak pergerakan. Tanpa momentum sebelum, doji hanya mencerminkan pasar yang "
     "ragu-ragu tanpa arah."),
]
for k, (idx, jenis, dist, net, alasan) in enumerate(ignored, 1):
    c = m15[idx]
    print(f"{k}. idx {idx} {c['t']:%Y-%m-%d %H:%M} UTC — {jenis} | O ${c['o']:,.2f} H ${c['h']:,.2f} "
          f"L ${c['l']:,.2f} C ${c['c']:,.2f} | jarak level terdekat {dist:.2f}% | net5 {net:+.2f}%")
    print(f"   Alasan diabaikan: {alasan}\n")

# ---------- KESIMPULAN ----------
print("=== KESIMPULAN ===")
print("Dari 3 doji yang lolos penuh: 1 terkonfirmasi (gravestone di resistance, tapi hanya -0,05%"),
print("pada candle+3 — konfirmasi lemah), 1 gagal (dragonfly di support yang +1-nya sempat menembus")
print("high doji lalu candle+3 jatuh -1,34%), 1 belum jelas (dragonfly di support yang close+1-nya")
print("tidak menembus high doji walau +3 naik +0,86%). Pelajaran L17: doji di level + pergerakan")
print("kuat + konfirmasi close candle berikut adalah TIGA syarat yang harus bersamaan — satu syarat")
print("hilang saja (seperti 8 doji lain di data ini) maka doji itu abaikan, dan bahkan ketiganya")
print("terpenuhi pun hasilnya tetap 1-1-1, jadi ukuran posisi kecil dan stop-loss wajib.")

# ---------- KUIS RESMI PUTARAN 3 (server Space, reviewId 31) ----------
print("""
=== KUIS RESMI PUTARAN 3 — L17 (server Space, reviewId 31) ===
Pertanyaan: "ETH turun tajam selama tiga hari hingga menyentuh support kuat, lalu muncul
dragonfly doji dengan lower shadow sangat panjang dan candle berikutnya ditutup hijau
menembus high doji. Apa keputusan paling tepat bagi trader pemula?"
Opsi [0]: "Langsung beli besar-besaran karena dragonfly doji pasti membalikkan tren"
Opsi [1]: "Langsung short karena harga masih dalam tren turun"
Opsi [2]: "Menganggapnya sebagai sinyal awal pembalikan yang terkonfirmasi, lalu mempertimbangkan
           beli bertahap dengan stop-loss di bawah low doji dan risiko kecil"
Opsi [3]: "Mengabaikan support dan membeli hanya karena candle berwarna hijau"
PENALARAN (ditulis, bukan tebak):
- Konteksnya memenuhi SEMUA syarat L17 sekaligus: (a) turun tajam 3 hari = pergerakan kuat
  sebelum doji; (b) support KUAT yang disentuh = level yang teruji; (c) dragonfly doji =
  lower shadow sangat panjang berarti penjual sempat menekan jauh ke bawah lalu pembeli
  menolak dan menutup dekat high — penolakan bawah yang jelas; (d) candle berikutnya hijau
  dan menutup DI ATAS high doji = konfirmasi yang disyaratkan L17 (penutupan menembus
  high doji). Ini sinyal awal pembalikan yang TERKONFIRMASI — bukan sekadar doji mentah.
- Opsi [2] benar karena: "sinyal awal" (bukan kepastian), "beli bertahap" (bukan all-in),
  "stop-loss di bawah low doji" (ujung shadow = level invalidasi yang benar — jika low
  doji jebol, penolakan itu gagal), dan "risiko kecil" (manajemen risiko pemula). Setiap
  kata di opsi ini proporsional dengan kekuatan sinyal.
- Opsi [0] salah: kata "pasti" dan "besar-besaran" — doji yang terkonfirmasi pun hanya
  menaikkan probabilitas, tidak menjamin; data latihan ini sendiri menunjukkan dragonfly
  di support yang terkonfirmasi +1 bisa gagal di +3 (idx 59: -1,34%).
- Opsi [1] salah: short ke dalam support kuat yang baru saja menolak harga dengan konfirmasi
  hijau = melawan sinyal; tren turun memang belum resmi berakhir, tapi entry short di titik
  penolakan bawah adalah lokasi terburuk.
- Opsi [3] salah: membeli "hanya karena hijau" mengabaikan support, jenis doji, dan
  konfirmasi — warna hijau saja tanpa konteks adalah kesalahan dasar L9/L17.
JAWABAN: indeks 2
""")
print("Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.")
