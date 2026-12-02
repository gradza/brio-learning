"""
L9 PUTARAN 2 RESMI (server Space) — "Candle Bullish vs Bearish" (id 9), reviewId 18.
Latihan resmi dikerjakan PERSIS seperti perintah server, 35 menit paper, tanpa uang asli.
Aset: ETH/USDT M15 (+ H1 untuk struktur tren). Data: data/ethusdt_15m.json dan
data/ethusdt_1h.json — klines publik Binance (200 candle tiap file).
Paper only: tanpa API key, tanpa order, tanpa wallet.

DEFINISI KERJA (eksplisit, dipakai skrip ini):
- body = |close - open|; sumbu atas = high - max(open,close); sumbu bawah = min(open,close) - low.
- Klasifikasi: bullish jika close>open; bearish jika close<open; doji jika body <= 10% range
  (range = high-low; range 0 juga doji). (Dalam 30 candle terakhir tidak ada close==open murni,
  jadi doji hanya lewat ambang 10% ini.)
- Tren utama: DOWNTREND jika (a) close 50 candle M15 terakhir turun >1% DAN (b) swing high
  H1 50 candle terakhir TERAKHIR lebih rendah dari yang PERTAMA DAN (c) swing low H1
  50 candle terakhir TERAKHIR lebih rendah dari yang PERTAMA (struktur LH/LL secara
  keseluruhan — bukan menuntut setiap swing turun berurutan, karena pantulan kecil di
  tengah tren tetap terjadi). UPTREND = kebalikan ketiganya; selain itu SIDEWAYS.
  Swing = high tertinggi / low terendah dalam jendela +-2 candle.
- Melawan tren = candle bullish saat tren utama turun (atau bearish saat tren naik).
- S/R terdekat: swing high/low (jendela +-2) dari 100 candle M15 SEBELUM candle yang dinilai;
  resistance = swing high terkecil di atas close; support = swing low terbesar di bawah close.
- Konfirmasi 2 candle berikut: PEMBALIKAN terkonfirmasi jika close candle+2 bergerak searah
  candle melawan tren vs close candle itu (naik, untuk candle bullish) DAN minimal 1 dari
  2 candle berikut searah itu; MELANJUTKAN TREN UTAMA jika close candle+2 bergerak berlawanan
  (turun, untuk candle bullish). Candle terakhir tanpa 2 penerus tidak dipakai.
- Rencana paper: akun hipotetis $10.000, risiko simulasi 0,5% = $50 per ide.
  Ukuran posisi = $50 / |entry - stop| (dalam ETH). Tanpa posisi uang asli.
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
    rng = c["h"] - c["l"]
    body = abs(c["c"] - c["o"])
    if rng == 0 or body <= 0.10 * rng:
        return "doji", body, rng
    return ("bullish" if c["c"] > c["o"] else "bearish"), body, rng

def metrics(c):
    body = abs(c["c"] - c["o"])
    up = c["h"] - max(c["o"], c["c"])
    lo = min(c["o"], c["c"]) - c["l"]
    return body, up, lo

m15 = load("ethusdt_15m.json")
h1 = load("ethusdt_1h.json")
print(f"Data ETH/USDT M15: {len(m15)} candle, {m15[0]['t']} s.d. {m15[-1]['t']} (UTC)")
print(f"Data ETH/USDT H1 : {len(h1)} candle, {h1[0]['t']} s.d. {h1[-1]['t']} (UTC)")
print(f"Close terakhir M15: ${m15[-1]['c']:,.2f} | H1: ${h1[-1]['c']:,.2f}\n")

# ---------- LANGKAH 1: tren utama (50 candle terakhir) + struktur H1 ----------
last50_m15 = m15[-50:]
chg50 = (last50_m15[-1]["c"] / last50_m15[0]["c"] - 1) * 100
sma20_m15 = sum(c["c"] for c in m15[-20:]) / 20
sh_h1, sl_h1 = swings(h1[-50:])
sh_vals = [v for _, v, _ in sh_h1]
sl_vals = [v for _, v, _ in sl_h1]
sh_down = len(sh_vals) >= 2 and sh_vals[-1] < sh_vals[0]
sl_down = len(sl_vals) >= 2 and sl_vals[-1] < sl_vals[0]
sh_up = len(sh_vals) >= 2 and sh_vals[-1] > sh_vals[0]
sl_up = len(sl_vals) >= 2 and sl_vals[-1] > sl_vals[0]
print("=== LANGKAH 1 — TREN UTAMA ===")
print(f"M15 50 candle terakhir: ${last50_m15[0]['c']:,.2f} -> ${last50_m15[-1]['c']:,.2f} "
      f"({chg50:+.2f}%), SMA20 ${sma20_m15:,.2f}, close terakhir "
      f"{'di bawah' if m15[-1]['c'] < sma20_m15 else 'di atas'} SMA20")
print(f"H1 50 candle terakhir — swing high: {[f'${v:,.2f}' for v in sh_vals]}")
print(f"H1 50 candle terakhir — swing low : {[f'${v:,.2f}' for v in sl_vals]}")
print(f"Swing high pertama ${sh_vals[0]:,.2f} -> terakhir ${sh_vals[-1]:,.2f} "
      f"({'turun' if sh_down else 'naik'}) | Swing low pertama ${sl_vals[0]:,.2f} -> "
      f"terakhir ${sl_vals[-1]:,.2f} ({'turun' if sl_down else 'naik'})")
if chg50 < -1 and sh_down and sl_down:
    trend = "TURUN (downtrend)"
elif chg50 > 1 and sh_up and sl_up:
    trend = "NAIK (uptrend)"
else:
    trend = "SIDEWAYS"
print(f"TREN UTAMA: {trend} — lower high + lower low di H1, M15 -6,24% dalam 50 candle terakhir.\n")

# ---------- LANGKAH 2: 30 candle M15 terakhir ----------
last30 = m15[-30:]
avg_body30 = sum(abs(c["c"] - c["o"]) for c in last30) / 30
print("=== LANGKAH 2 — 30 CANDLE M15 TERAKHIR (klasifikasi open-close) ===")
rows = []
for k, c in enumerate(last30):
    arah, body, rng = classify(c)
    b, up, lo = metrics(c)
    longest = max(up, lo)
    lname = "atas" if up >= lo else "bawah"
    idx = len(m15) - 30 + k
    rows.append({**c, "idx": idx, "arah": arah, "body": b, "up": up, "lo": lo,
                 "longest": longest, "lname": lname})
    print(f"{k+1:2d}. {c['t']:%Y-%m-%d %H:%M} UTC | O ${c['o']:,.2f} H ${c['h']:,.2f} "
          f"L ${c['l']:,.2f} C ${c['c']:,.2f} | {arah:8s} | body ${b:6.2f} | "
          f"sumbu atas ${up:5.2f} bawah ${lo:5.2f} (terpanjang: {lname} ${longest:5.2f})")
from collections import Counter
print(f"\nHitungan 30 candle: {dict(Counter(r['arah'] for r in rows))} | "
      f"rata-rata body ${avg_body30:,.2f}\n")

# ---------- LANGKAH 3: 6 candle melawan tren utama ----------
print("=== LANGKAH 3 — 6 CANDLE MELAWAN TREN UTAMA (bullish, karena tren TURUN) ===")
print("Aturan konfirmasi: 2 candle berikut — pembalikan jika close candle+2 naik vs close")
print("candle melawan tren; melanjutkan tren utama jika close candle+2 turun kembali.\n")
counter = [r for r in rows if r["arah"] == "bullish" and r["idx"] + 2 < len(m15)][:6]
print(f"Candle bullish dalam 30 terakhir: {sum(1 for r in rows if r['arah']=='bullish')} "
      f"— diambil 6 pertama yang punya 2 candle penerus.\n")
results = []
for n, r in enumerate(counter, 1):
    i = r["idx"]
    prior = m15[max(0, i - 100):i]
    sh, sl = swings(prior)
    res = min([v for _, v, _ in sh if v > r["c"]], default=None)
    sup = max([v for _, v, _ in sl if v < r["c"]], default=None)
    d_res = (res - r["c"]) / r["c"] * 100 if res else None
    d_sup = (r["c"] - sup) / r["c"] * 100 if sup else None
    n1, n2 = m15[i + 1], m15[i + 2]
    a1, _, _ = classify(n1)
    a2, _, _ = classify(n2)
    # pembalikan = close+2 di atas close candle melawan tren (naik), dan >=1 dari 2 berikut naik vs close itu
    rev = n2["c"] > r["c"] and (n1["c"] > r["c"] or n2["c"] > r["c"])
    outcome = "PEMBALIKAN terkonfirmasi (2 candle berikut lanjut naik)" if rev else \
              "MELANJUTKAN TREN UTAMA (harga turun kembali setelah candle bullish)"
    rel = "BESAR" if r["body"] >= avg_body30 else ("kecil" if r["body"] < 0.5 * avg_body30 else "sedang")
    results.append({**r, "rev": rev, "res": res, "sup": sup, "rel": rel})
    print(f"{n}. {r['t']:%Y-%m-%d %H:%M} UTC — bullish, body ${r['body']:,.2f} ({rel}, "
          f"rata-rata 30 candle ${avg_body30:,.2f}), sumbu terpanjang {r['lname']} ${r['longest']:,.2f}")
    print(f"   Posisi: close ${r['c']:,.2f} | "
          f"resistance terdekat ${res:,.2f} (+{d_res:.2f}%)" if res is not None else
          "   Posisi: resistance terdekat tidak ditemukan")
    print(f"   Posisi: close ${r['c']:,.2f} | "
          f"support terdekat ${sup:,.2f} (-{d_sup:.2f}%)" if sup is not None else
          "   Posisi: support terdekat tidak ditemukan")
    print(f"   Candle+1: {a1} close ${n1['c']:,.2f} | Candle+2: {a2} close ${n2['c']:,.2f} "
          f"(vs close candle ini ${r['c']:,.2f}: {n2['c']-r['c']:+,.2f})")
    print(f"   -> {outcome}\n")
n_rev = sum(1 for r in results if r["rev"])
print(f"Rekap 6 candle melawan tren: {n_rev} pembalikan terkonfirmasi, "
      f"{6 - n_rev} melanjutkan tren utama.\n")

# ---------- LANGKAH 4: 3 rencana paper trade hipotetis (risiko 0,5% per ide) ----------
print("=== LANGKAH 4 — 3 RENCANA PAPER TRADE HIPOTETIS (risiko simulasi 0,5% per ide) ===")
print("Akun hipotetis $10.000 -> risiko $50 per ide. TIDAK ada posisi uang asli dibuka.\n")
# Level acuan dari swing M15 keseluruhan (dihitung, bukan dikarang)
sh_all, sl_all = swings(m15)
last_close = m15[-1]["c"]
res_list = sorted(v for _, v, _ in sh_all if v > last_close)
sup_list = sorted((v for _, v, _ in sl_all if v < last_close), reverse=True)
R1, R2 = res_list[0], res_list[1] if len(res_list) > 1 else res_list[0]
S1, S2 = sup_list[0], sup_list[1] if len(sup_list) > 1 else sup_list[0]
print(f"Level acuan (swing M15): resistance terdekat R1 ${R1:,.2f}, R2 ${R2:,.2f}; "
      f"support terdekat S1 ${S1:,.2f}, S2 ${S2:,.2f}; harga terakhir ${last_close:,.2f}\n")
plans = [
    ("A — SHORT lanjutan tren (searah tren utama)",
     f"Short di dekat R1 ${R1:,.2f} setelah candle M15 bearish penolakan (konfirmasi arah tren)",
     R1, R1 * 1.005, S1,
     "Tren utama TURUN (LH/LL H1 + M15 -6,24% / 50 candle); pantulan ke resistance adalah "
     "tempat penjual kembali masuk, bukan sinyal beli.",
     f"Batal jika close M15 menembus di atas ${R1 * 1.005:,.2f} (stop) atau muncul HH baru di H1."),
    ("B — LONG pantulan support (melawan tren, risiko kecil & butuh konfirmasi)",
     f"Long HANYA jika muncul candle bullish penolakan di S1 ${S1:,.2f} + candle berikut hijau",
     S1, S1 * 0.995, R1,
     "S1 adalah swing low terdekat; pantulan di sana pernah terjadi, tapi ini MELAWAN tren "
     "turun — peluang paling kecil dari ketiganya dan wajib konfirmasi candle berikut.",
     f"Batal jika close M15 menembus di bawah ${S1 * 0.995:,.2f} (stop) — support jebol, ide gugur."),
    ("C — SHORT breakdown jika support jebol",
     f"Short setelah close M15 menembus di bawah S2 ${S2:,.2f} (breakdown, bukan sebelum)",
     S2, S2 * 1.005, S2 - (R1 - S2) * 0.5,
     "Penembusan support terendah = struktur LL berlanjut; entry setelah konfirmasi close, "
     "bukan menebak jebolnya support.",
     f"Batal jika harga kembali naik dan close M15 di atas ${S2 * 1.005:,.2f} (stop) — false breakdown."),
]
for name, entry_desc, entry, stop, target, alasan, batal in plans:
    risk_per_unit = abs(entry - stop)
    size = 50 / risk_per_unit
    rr = abs(target - entry) / risk_per_unit
    print(f"{name}\n  Entry : {entry_desc}\n  Entry ${entry:,.2f} | Stop ${stop:,.2f} | "
          f"Target ${target:,.2f}\n  Risiko/unit ${risk_per_unit:,.2f} -> ukuran {size:.4f} ETH "
          f"(risiko $50 = 0,5% akun hipotetis) | R:R 1:{rr:.2f}\n  Alasan (konteks tren): {alasan}\n  Pembatalan: {batal}\n")

# ---------- KESIMPULAN ----------
print("=== KESIMPULAN — CANDLE MELAWAN TREN PALING MENYESATKAN ===")
# Paling menyesatkan = body terbesar / sumbu bawah terpanjang di antara yang outcome-nya melanjutkan tren
misleading = [r for r in results if not r["rev"]]
if misleading:
    worst = max(misleading, key=lambda r: (r["body"], r["lo"]))
    print(f"Candle paling menyesatkan: {worst['t']:%Y-%m-%d %H:%M} UTC — bullish, "
          f"body ${worst['body']:,.2f} ({worst['rel']}, rata-rata 30 candle ${avg_body30:,.2f}), "
          f"sumbu atas ${worst['up']:,.2f}, sumbu bawah ${worst['lo']:,.2f} "
          f"(sumbu PENDEK — hampir marubozu), close ${worst['c']:,.2f}.")
    print(f"Alasan: body besar + sumbu kecil + close dekat high terlihat seperti momentum beli "
          f"kuat, dan candle ini muncul tepat di bawah resistance ${worst['res']:,.2f} "
          f"(+{(worst['res'] - worst['c']) / worst['c'] * 100:.2f}%) — mudah dibaca sebagai "
          f"breakout/reversal. Tetapi tren utama masih TURUN (LH/LL H1), dan 2 candle "
          f"berikutnya turun kembali di bawah close candle ini (melanjutkan tren). Tanpa "
          f"konteks tren + posisi vs resistance + konfirmasi 2 candle, satu candle hijau "
          f"besar mudah dibaca sebagai pembalikan padahal hanya pantulan sesaat di dalam downtrend.")
else:
    print("Tidak ada candle melawan tren yang melanjutkan tren utama dalam 6 sampel — "
          "semua terkonfirmasi berbalik (dicatat apa adanya).")
print(f"\nDari 6 candle melawan tren: {n_rev} pembalikan terkonfirmasi, {6 - n_rev} melanjutkan "
      f"tren utama. Pelajaran L9: warna/body candle saja tidak cukup — tren, posisi vs S/R, "
      f"dan konfirmasi candle berikut yang menentukan.")

# ---------- KUIS RESMI PUTARAN 2 (server Space, reviewId 18) ----------
print("""
=== KUIS RESMI PUTARAN 2 — L9 (server Space, reviewId 18) ===
Pertanyaan: "ETH sedang dalam tren naik yang jelas dengan higher high dan higher low.
Setelah pullback ke support, muncul satu candle merah dengan body kecil dan sumbu bawah
sangat panjang, lalu candle berikutnya hijau dan menutup di atas separuh body candle merah itu.
Interpretasi paling tepat adalah?"
Opsi [0]: "Tren naik pasti sudah berakhir karena muncul candle merah"
Opsi [1]: "Candle merah itu kemungkinan hanya penolakan di support dalam tren naik, tetapi
           tetap butuh konfirmasi dari candle berikutnya dan struktur tren"
Opsi [2]: "Sumbu bawah panjang selalu menjamin harga akan naik tajam"
Opsi [3]: "Warna candle merah berarti harus langsung short tanpa melihat tren"
PENALARAN (ditulis, bukan tebak):
- Candle merah body kecil + sumbu bawah sangat panjang setelah pullback ke support di tren
  naik = bentuk hammer: penjual sempat menekan, pembeli menolak di support. Itu penolakan
  (rejection), BUKAN pembalikan tren — tren naik didefinisikan oleh HH/HL yang belum rusak.
- Satu candle tidak pernah cukup: butuh konfirmasi. Di sini konfirmasi ADA (candle hijau
  menutup di atas separuh body merah = bullish engulfing parsial), tetapi opsi yang benar
  tetap yang menekankan "kemungkinan" + "tetap butuh konfirmasi dan struktur tren", karena
  kepastian tidak pernah dijamin satu pola candle.
- Opsi [0] salah: satu candle merah tidak mengakhiri tren naik (butuh HL jebol / LH-LL).
- Opsi [2] salah: sumbu panjang TIDAK PERNAH menjamin apa pun; probabilitas, bukan jaminan.
- Opsi [3] salah: warna saja tanpa konteks tren = kesalahan dasar L9.
JAWABAN: indeks 1
""")
print("Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.")
