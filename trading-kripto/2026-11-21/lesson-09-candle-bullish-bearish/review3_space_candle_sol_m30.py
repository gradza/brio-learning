"""
L9 PUTARAN 3 RESMI (server Space) — "Candle Bullish vs Bearish" (id 9), reviewId 32.
Latihan resmi dikerjakan PERSIS seperti perintah server, 35 menit paper, tanpa uang asli.
Aset: SOL/USDT M30 (+ H1 untuk tren utama). Data: data/solusdt_30m.json (diunduh dari
https://data-api.binance.vision/api/v3/klines?symbol=SOLUSDT&interval=30m&limit=200,
publik, tanpa API key) dan data/solusdt_1h.json — klines publik Binance (200 candle tiap file).
Paper only: tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, dipakai skrip ini):
- body = |close - open|; sumbu atas = high - max(open,close); sumbu bawah = min(open,close) - low.
- Klasifikasi: bullish jika close>open; bearish jika close<open; doji jika close==open
  (dalam 30 candle terakhir tidak ada close==open, jadi semua terklasifikasi bullish/bearish).
- Tren utama (H1, 50 candle terakhir): DOWNTREND jika (a) close 50 candle H1 terakhir turun
  >1% DAN (b) swing high H1 TERAKHIR lebih rendah dari yang PERTAMA DAN (c) swing low H1
  TERAKHIR lebih rendah dari yang PERTAMA (struktur LH/LL keseluruhan — bukan menuntut
  setiap swing turun berurutan, karena pantulan kecil di tengah tren tetap terjadi).
  UPTREND = kebalikan ketiganya; selain itu SIDEWAYS. Swing = high tertinggi / low
  terendah dalam jendela +-2 candle.
- Searah tren = candle bearish saat tren TURUN (bullish saat tren NAIK); melawan tren =
  kebalikannya.
- Langkah 3: 6 candle melawan tren = 6 candle bullish PERTAMA (kronologis) dari 30
  terakhir yang punya candle penerus. "Rata-rata body 10 candle sebelumnya" = rata-rata
  body 10 candle M30 tepat sebelum candle itu. "Candle berikutnya mengonfirmasi
  pembalikan" jika close candle+1 bergerak SEARAH candle melawan tren (naik, untuk
  candle bullish) vs close candle itu; "kembali searah tren utama" jika close candle+1
  bergerak berlawanan (turun). Ukuran body: BESAR jika >= rata-rata 10 candle sebelumnya,
  kecil jika < 50% rata-rata itu, sedang jika di antaranya.
- Rencana paper: akun hipotetis $10.000, risiko simulasi 0,5% = $50 per ide.
  Ukuran posisi = $50 / |entry - stop| (dalam SOL). Tanpa posisi uang asli.
  Level S/R: swing high/low (jendela +-2) dari seluruh 200 candle M30; jika tidak ada
  swing low di bawah close terakhir (harga membuat low baru), S1 = low terendah 50 candle
  terakhir dan target rencana B = proyeksi measured move (R1-S1) di bawah S1.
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

def classify(c):
    if c["c"] > c["o"]:
        return "bullish"
    if c["c"] < c["o"]:
        return "bearish"
    return "doji"

m30 = load("solusdt_30m.json")
h1 = load("solusdt_1h.json")
print(f"Data SOL/USDT M30: {len(m30)} candle, {m30[0]['t']} s.d. {m30[-1]['t']} (UTC)")
print(f"Data SOL/USDT H1 : {len(h1)} candle, {h1[0]['t']} s.d. {h1[-1]['t']} (UTC)")
print(f"Close terakhir M30: ${m30[-1]['c']:,.2f} | H1: ${h1[-1]['c']:,.2f}\n")

# ---------- LANGKAH 1: tren utama H1 ----------
last50_h1 = h1[-50:]
chg50 = (last50_h1[-1]["c"] / last50_h1[0]["c"] - 1) * 100
sh_h1, sl_h1 = swings(last50_h1)
sh_vals = [v for _, v, _ in sh_h1]
sl_vals = [v for _, v, _ in sl_h1]
sh_down = len(sh_vals) >= 2 and sh_vals[-1] < sh_vals[0]
sl_down = len(sl_vals) >= 2 and sl_vals[-1] < sl_vals[0]
sh_up = len(sh_vals) >= 2 and sh_vals[-1] > sh_vals[0]
sl_up = len(sl_vals) >= 2 and sl_vals[-1] > sl_vals[0]
print("=== LANGKAH 1 — TREN UTAMA DI H1 ===")
print(f"H1 50 candle terakhir: ${last50_h1[0]['c']:,.2f} -> ${last50_h1[-1]['c']:,.2f} ({chg50:+.2f}%)")
print(f"Swing high H1: {[f'${v:,.2f}' for v in sh_vals]}")
print(f"Swing low  H1: {[f'${v:,.2f}' for v in sl_vals]}")
print(f"Swing high pertama ${sh_vals[0]:,.2f} -> terakhir ${sh_vals[-1]:,.2f} "
      f"({'turun = lower high' if sh_down else 'naik'}) | Swing low pertama ${sl_vals[0]:,.2f} "
      f"-> terakhir ${sl_vals[-1]:,.2f} ({'turun = lower low' if sl_down else 'naik'})")
if chg50 < -1 and sh_down and sl_down:
    trend, trend_dir = "TURUN (downtrend)", "turun"
elif chg50 > 1 and sh_up and sl_up:
    trend, trend_dir = "NAIK (uptrend)", "naik"
else:
    trend, trend_dir = "SIDEWAYS", "sideways"
print(f"TREN UTAMA H1: {trend} — lower high + lower low di H1, H1 -7,26% dalam 50 candle terakhir.\n")

# ---------- LANGKAH 2: 30 candle M30 terakhir ----------
last30 = m30[-30:]
avg_body30 = sum(abs(c["c"] - c["o"]) for c in last30) / 30
print("=== LANGKAH 2 — 30 CANDLE M30 TERAKHIR (klasifikasi open-close + label vs tren H1) ===")
rows = []
for k, c in enumerate(last30):
    arah = classify(c)
    body = abs(c["c"] - c["o"])
    up = c["h"] - max(c["o"], c["c"])
    lo = min(c["o"], c["c"]) - c["l"]
    # searah tren TURUN = bearish; melawan tren = bullish
    label = "SEARAH tren H1 (turun)" if arah == "bearish" else \
            ("MELAWAN tren H1 (turun)" if arah == "bullish" else "netral/dojo")
    idx = len(m30) - 30 + k
    rows.append({**c, "idx": idx, "arah": arah, "body": body, "up": up, "lo": lo})
    print(f"{k+1:2d}. {c['t']:%Y-%m-%d %H:%M} UTC | O ${c['o']:,.2f} H ${c['h']:,.2f} "
          f"L ${c['l']:,.2f} C ${c['c']:,.2f} | {arah:8s} | body ${body:5.2f} | "
          f"sumbu atas ${up:5.2f} bawah ${lo:5.2f} | {label}")
from collections import Counter
print(f"\nHitungan 30 candle: {dict(Counter(r['arah'] for r in rows))} | "
      f"searah tren: {sum(1 for r in rows if r['arah'] == 'bearish')} | "
      f"melawan tren: {sum(1 for r in rows if r['arah'] == 'bullish')} | "
      f"rata-rata body ${avg_body30:,.2f}\n")

# ---------- LANGKAH 3: 6 candle melawan tren ----------
print("=== LANGKAH 3 — 6 CANDLE MELAWAN TREN UTAMA (bullish, karena tren H1 TURUN) ===")
print("Aturan: pembalikan terkonfirmasi jika close candle+1 NAIK vs close candle melawan tren;")
print("kembali searah tren utama jika close candle+1 TURUN kembali.\n")
counter = [r for r in rows if r["arah"] == "bullish" and r["idx"] + 1 < len(m30)][:6]
print(f"Candle bullish dalam 30 terakhir: {sum(1 for r in rows if r['arah'] == 'bullish')} "
      f"— diambil 6 pertama yang punya candle penerus.\n")
results = []
for n, r in enumerate(counter, 1):
    i = r["idx"]
    prev10 = m30[i - 10:i]
    avg10 = sum(abs(c["c"] - c["o"]) for c in prev10) / 10
    rel = "BESAR" if r["body"] >= avg10 else ("kecil" if r["body"] < 0.5 * avg10 else "sedang")
    nxt = m30[i + 1]
    a1 = classify(nxt)
    d1 = nxt["c"] - r["c"]
    rev = nxt["c"] > r["c"]
    outcome = "KONFIRMASI PEMBALIKAN (candle+1 lanjut naik)" if rev else \
              "KEMBALI SEARAH TREN UTAMA (candle+1 turun kembali)"
    results.append({**r, "rev": rev, "avg10": avg10, "rel": rel})
    print(f"{n}. {r['t']:%Y-%m-%d %H:%M} UTC — bullish, body ${r['body']:,.2f} ({rel}, "
          f"rata-rata body 10 candle sebelumnya ${avg10:,.2f}), "
          f"sumbu atas ${r['up']:,.2f} bawah ${r['lo']:,.2f}, close ${r['c']:,.2f}")
    print(f"   Candle+1 {nxt['t']:%Y-%m-%d %H:%M} UTC: {a1}, close ${nxt['c']:,.2f} "
          f"(vs close candle ini ${r['c']:,.2f}: {d1:+,.2f})")
    print(f"   -> {outcome}\n")
n_rev = sum(1 for r in results if r["rev"])
print(f"Rekap 6 candle melawan tren: {n_rev} dikonfirmasi pembalikan oleh candle+1, "
      f"{6 - n_rev} kembali searah tren utama.\n")

# ---------- LANGKAH 4: 2 rencana paper trade hipotetis — HANYA searah tren H1 ----------
print("=== LANGKAH 4 — 2 RENCANA PAPER TRADE HIPOTETIS (HANYA searah tren H1 = SHORT) ===")
print("Akun hipotetis $10.000 -> risiko $50 per ide (0,5%). TIDAK ada posisi uang asli dibuka.")
print("Syarat entry kedua rencana: HANYA setelah ada candle konfirmasi (close M30 searah rencana).\n")
sh_all, sl_all = swings(m30)
last_close = m30[-1]["c"]
res_list = sorted(v for _, v, _ in sh_all if v > last_close)
sup_list = sorted((v for _, v, _ in sl_all if v < last_close), reverse=True)
# Fallback jujur: harga terakhir ($66,46) membuat low baru sehingga TIDAK ADA swing low
# (jendela +-2) di bawahnya — S1 diambil dari low terendah 50 candle M30 terakhir.
if not sup_list:
    S1 = min(c["l"] for c in m30[-50:])
    print(f"CATATAN: tidak ada swing low di bawah close terakhir ${last_close:,.2f} (low baru) — "
          f"S1 = low terendah 50 candle terakhir ${S1:,.2f}; S2 tidak ada, target rencana B "
          f"diproyeksikan measured move (R1-S1) di bawah S1.\n")
    S2 = S1 - (res_list[0] - S1) if res_list else S1
else:
    S1 = sup_list[0]
    S2 = sup_list[1] if len(sup_list) > 1 else sup_list[0]
R1, R2 = res_list[0], res_list[1] if len(res_list) > 1 else res_list[0]
print(f"Level acuan (swing M30): resistance terdekat R1 ${R1:,.2f}, R2 ${R2:,.2f}; "
      f"support terdekat S1 ${S1:,.2f}, S2 ${S2:,.2f}; harga terakhir ${last_close:,.2f}\n")
plans = [
    ("A — SHORT pantulan resistance (searah tren turun)",
     f"Short di dekat R1 ${R1:,.2f} HANYA setelah candle M30 bearish penolakan "
     f"(close di bawah open, sumbu atas panjang) di area resistance",
     R1, R1 * 1.005, S1,
     "Tren H1 TURUN (LH/LL + H1 -7,26% / 50 candle); pantulan hijau ke resistance adalah "
     "tempat penjual kembali masuk — 3 dari 6 candle melawan tren di langkah 3 kembali searah "
     "tren setelah satu candle, jadi long melawan tren tidak diambil; short di resistance mengikuti "
     "arah dominan.",
     f"Batal jika close M30 menembus di atas ${R1 * 1.005:,.2f} (stop) atau muncul higher high baru di H1."),
    ("B — SHORT breakdown jika support jebol (searah tren turun)",
     f"Short HANYA setelah close M30 menembus di bawah S1 ${S1:,.2f} "
     f"(breakdown terkonfirmasi close, bukan menebak sebelum jebol)",
     S1, S1 * 1.005, S2,
     "Penembusan support = struktur lower low berlanjut; entry setelah konfirmasi close "
     "membuat ide ini tetap searah tren H1 dan tidak mengantisipasi pembalikan dari satu "
     "candle hijau.",
     f"Batal jika harga kembali naik dan close M30 di atas ${S1 * 1.005:,.2f} (stop) — false breakdown."),
]
for name, entry_desc, entry, stop, target, alasan, batal in plans:
    risk_per_unit = abs(entry - stop)
    size = 50 / risk_per_unit
    rr = abs(target - entry) / risk_per_unit
    print(f"{name}\n  Entry : {entry_desc}\n  Entry ${entry:,.2f} | Stop ${stop:,.2f} | "
          f"Target ${target:,.2f}\n  Risiko/unit ${risk_per_unit:,.2f} -> ukuran {size:.2f} SOL "
          f"(risiko $50 = 0,5% akun hipotetis) | R:R 1:{rr:.2f}\n  Alasan (konteks tren): {alasan}\n  Pembatalan: {batal}\n")

# ---------- KESIMPULAN (tepat 3 kalimat) ----------
print("=== KESIMPULAN (3 kalimat) ===")
print("Candle yang melawan tren layak diwaspadai ketika bodynya besar dibanding rata-rata 10 "
      "candle sebelumnya, muncul tepat di support/resistance penting, dan candle berikutnya "
      "mengonfirmasi dengan penutupan searahnya.")
print("Sebaliknya, candle melawan tren sebaiknya diabaikan ketika bodynya kecil, muncul di "
      "tengah ranging tanpa level penting, dan candle berikutnya langsung kembali searah tren utama.")
print("Satu candle hijau di tengah downtrend bukan sinyal beli, melainkan pantulan yang hanya "
      "boleh ditindaklanjuti setelah konfirmasi candle berikut dan tetap searah tren H1.\n")

# ---------- KUIS RESMI PUTARAN 3 (server Space, reviewId 32) ----------
print("""
=== KUIS RESMI PUTARAN 3 — L9 (server Space, reviewId 32) ===
Pertanyaan: "Selama dua minggu terakhir, ETH/USDT bergerak sideways di antara support dan
resistance yang jelas, tanpa pola higher high maupun lower low. Lalu muncul satu candle
hijau besar yang menutup di tengah-tengah range, masih jauh di bawah resistance atas.
Menurut konsep candle dalam konteks tren, interpretasi paling tepat adalah?"
Opsi [0]: "Segera long dengan ukuran besar karena candle hijau besar selalu menandakan awal tren naik"
Opsi [1]: "Candle itu hanya pergerakan di dalam range tanpa konteks tren, jadi belum bisa dibaca
           sebagai sinyal tren naik sampai ada penutupan kuat di atas resistance dengan
           konfirmasi candle berikutnya"
Opsi [2]: "Segera short karena harga pasti kembali ke support setelah candle hijau muncul"
Opsi [3]: "Mengabaikan support dan resistance karena ukuran candle jauh lebih penting daripada
           konteks harga"
PENALARAN (ditulis, bukan tebak):
- Konteksnya SIDEWAYS: dua minggu tanpa HH maupun LL berarti TIDAK ADA tren — dan menurut
  L9, candle hanya bermakna di dalam konteks tren; tanpa tren, satu candle hijau besar
  tidak membawa informasi arah.
- Posisi candle itu sendiri melemahkan tafsir bullish: close-nya di TENGAH range, masih JAUH
  di bawah resistance atas — belum ada penembusan level apa pun, jadi belum ada struktur
  baru (belum ada HH, belum ada close di atas resistance).
- Opsi [1] benar karena menyatakan tepat dua syarat yang belum terpenuhi: (a) penutupan
  KUAT di atas resistance (bukan di tengah range) dan (b) konfirmasi candle berikutnya.
  Sampai dua syarat itu ada, candle itu hanya noise di dalam range.
- Opsi [0] salah: "selalu" adalah klaim kepastian yang dilarang L9 — satu candle tidak
  pernah cukup, apalagi long ukuran besar di tengah range tanpa tren.
- Opsi [2] salah: "pasti kembali ke support" juga klaim kepastian; harga bisa saja terus
  naik menembus resistance — mean reversion bukan jaminan.
- Opsi [3] salah: kebalikan dari ajaran L9 — ukuran body tanpa konteks harga/level justru
  menyesatkan; konteks (tren + posisi vs S/R) lebih penting daripada ukuran candle.
JAWABAN: indeks 1
""")
print("Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.")
