# -*- coding: utf-8 -*-
"""
Trading Kripto — L19 CoC/CHoCH (Change of Character), PUTARAN 3 RESMI (server Space)
Tanggal: 2026-11-21 | Lesson id 19 | review server putaran 3 (reviewId 46)
Latihan resmi: kebalikan dari latihan sebelumnya — cari satu downtrend yang
jelas dengan LH dan LL, lalu satu contoh CHoCH berupa penutupan candle di atas
LH terakhir (bukan sekadar wick). Bandingkan dengan satu contoh BoS di chart
yang sama. Amati retest CHoCH: LH yang ditembus jadi support + HH baru, atau
gagal dan kembali membuat LL? Susun rencana paper trade lengkap (entry hanya
setelah retest terkonfirmasi, SL di bawah level CHoCH, target R:R minimal 1:2,
risiko paper 1% per ide). Kesimpulan: sinyal reversal awal yang valid atau
false break.
Data: data/ethusdt_1h.json — klines publik Binance, ETH/USDT H1, 200 candle.
PAPER TRADING — tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.
Skrip ini hanya membaca data dan menghitung; tidak memanggil aksi Space apa pun.

DEFINISI KERJA (eksplisit, dipakai konsisten di seluruh skrip):
- Swing high / swing low: pivot fractal dengan jendela W=2 (definisi sama
  dengan L11 dan putaran 2: high[i] > high[i-2..i-1] dan >= high[i+1..i+2];
  low[i] < low[i-2..i-1] dan <= low[i+1..i+2]). Analisis retrospektif.
- Label struktur: HH = swing high lebih tinggi dari swing high sebelumnya;
  LH = swing high lebih rendah; LL = swing low lebih rendah; HL = swing
  low lebih tinggi.
- KLASIFIKASI PENEMBUSAN (berdasarkan LEVEL yang ditembus, bukan tebakan):
  * BoS (Break of Structure, SEARAH tren = lanjutan): close di luar HH
    (uptrend) atau di luar LL (downtrend).
  * CHoCH (Change of Character, MELAWAN tren = peringatan reversal): close
    di luar LH (dalam downtrend, close di atas LH terakhir) atau di luar HL
    (dalam uptrend, close di bawah HL terakhir).
  * Satu level yang sudah ditembus close hanya dihitung SEKALI (penembusan
    pertama); close berikutnya di luar level yang sama adalah lanjutan.
- WICK-ONLY (bukan BoS, bukan CHoCH): high/low menembus level tetapi close
  kembali ke dalam. Level yang sudah ditembus close sebelumnya tidak
  dihitung lagi sebagai percobaan wick.
- DOWNTREND (untuk latihan ini): jendela 24 jam sebelum candle CHoCH utama
  harus memuat minimal 2 LH dan 2 LL, dengan rangkaian LH menurun dan LL
  menurun sebagai ciri dominan. Satu-dua pantulan lawan (HH/HL) di dalam
  jendela dicatat apa adanya dan tidak disembunyikan.
- RETEST: setelah penembusan, harga kembali ke level yang ditembus. Retest
  'menahan' bila semua close H1 setelah penembusan tetap di sisi luar level
  (di atas LH yang ditembus untuk CHoCH bullish) sampai terbentuk HH baru
  atau sampai invalidasi; wick yang menembus level tidak membatalkan selama
  close tetap di luar. Retest 'gagal' bila ada close kembali ke sisi dalam
  level (level direbut kembali = penembusan batal).
- INVALIDASI CHoCH: close H1 pertama yang kembali ke sisi dalam level yang
  ditembus CHoCH (di bawah LH yang ditembus untuk CHoCH bullish).
- RETEST TERKONFIRMASI (syarat entry paper trade): harga menyentuh level
  yang ditembus LALU candle H1 yang menyentuh itu menutup kembali di sisi
  luar level. Tanpa konfirmasi ini, tidak ada entry.
"""
import json, os
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "ethusdt_1h.json")
OUT = os.path.join(BASE, "review3_space_hasil.txt")
W = 2  # jendela pivot swing

LINES = []
def out(s=""):
    LINES.append(s)
    print(s)

def fmt(x):
    return f"{x:,.2f}"

def tstr(dt):
    return dt.strftime("%d %b %H:%M WIB")

# ---------- muat data ----------
raw = json.load(open(DATA))
C = [{"t": datetime.fromtimestamp(c[0] / 1000, WIB), "o": float(c[1]),
      "h": float(c[2]), "l": float(c[3]), "c": float(c[4]),
      "v": float(c[5])} for c in raw]
out("=" * 78)
out("L19 CoC/CHoCH (Change of Character) — PUTARAN 3 RESMI | 2026-11-21 | reviewId 46")
out("ETH/USDT H1, paper trading. Data: data/ethusdt_1h.json (klines publik Binance)")
out(f"Total {len(C)} candle: {tstr(C[0]['t'])} s/d {tstr(C[-1]['t'])}")
out(f"Harga terakhir (close): {fmt(C[-1]['c'])} USDT")
out("Definisi kerja: swing = pivot W=2; BoS = close di luar HH/LL (searah tren);")
out("CHoCH = close di luar LH/HL (melawan tren); wick saja bukan keduanya.")
out("=" * 78)

# ---------- swing + label ----------
sw = []
for i in range(W, len(C) - W):
    if C[i]["h"] > max(C[j]["h"] for j in range(i - W, i)) and \
       C[i]["h"] >= max(C[j]["h"] for j in range(i + 1, i + W + 1)):
        sw.append({"i": i, "k": "H", "p": C[i]["h"]})
    if C[i]["l"] < min(C[j]["l"] for j in range(i - W, i)) and \
       C[i]["l"] <= min(C[j]["l"] for j in range(i + 1, i + W + 1)):
        sw.append({"i": i, "k": "L", "p": C[i]["l"]})
sw.sort(key=lambda s: s["i"])
pH = pL = None
for s in sw:
    if s["k"] == "H":
        s["lab"] = "HH" if pH is not None and s["p"] > pH else ("LH" if pH is not None else "H?")
        pH = s["p"]
    else:
        s["lab"] = "LL" if pL is not None and s["p"] < pL else ("HL" if pL is not None else "L?")
        pL = s["p"]

def last_sw(idx, kind):
    cand = [s for s in sw if s["i"] < idx and s["k"] == kind]
    return cand[-1] if cand else None

# ---------- deteksi penembusan close (BoS vs CHoCH) & wick-only ----------
events, wick = [], []
broken = set()
for i in range(10, len(C)):
    sh, sl = last_sw(i, "H"), last_sw(i, "L")
    if sh and id(sh) not in broken and C[i]["c"] > sh["p"]:
        broken.add(id(sh))
        kind = "BoS" if sh["lab"] in ("HH", "H?") else "CHoCH"
        events.append({"i": i, "arah": "BULLISH", "kind": kind, "level": sh["p"],
                       "lab": sh["lab"], "sw_i": sh["i"], "close": C[i]["c"],
                       "margin": C[i]["c"] - sh["p"]})
    if sl and id(sl) not in broken and C[i]["c"] < sl["p"]:
        broken.add(id(sl))
        kind = "BoS" if sl["lab"] in ("LL", "L?") else "CHoCH"
        events.append({"i": i, "arah": "BEARISH", "kind": kind, "level": sl["p"],
                       "lab": sl["lab"], "sw_i": sl["i"], "close": C[i]["c"],
                       "margin": C[i]["c"] - sl["p"]})
    if sh and id(sh) not in broken and C[i]["h"] > sh["p"] and C[i]["c"] <= sh["p"]:
        wick.append({"i": i, "arah": "WICK-UP", "level": sh["p"], "lab": sh["lab"],
                     "sw_i": sh["i"], "ekstrem": C[i]["h"], "close": C[i]["c"]})
    if sl and id(sl) not in broken and C[i]["l"] < sl["p"] and C[i]["c"] >= sl["p"]:
        wick.append({"i": i, "arah": "WICK-DN", "level": sl["p"], "lab": sl["lab"],
                     "sw_i": sl["i"], "ekstrem": C[i]["l"], "close": C[i]["c"]})

out()
out("--- SEMUA PENEMBUSAN PENUTUPAN (first close) + WICK-ONLY, 200 CANDLE ---")
for e in events:
    out(f"  {tstr(C[e['i']]['t'])} {e['kind']:5s} {e['arah']:7s} close {fmt(e['close'])} "
        f"menembus {e['lab']} {fmt(e['level'])} ({tstr(C[e['sw_i']]['t'])}) "
        f"margin {e['margin']:+.2f}")
out(f"Jumlah penembusan penutupan: {len(events)} "
    f"(BoS {sum(1 for e in events if e['kind']=='BoS')}, "
    f"CHoCH {sum(1 for e in events if e['kind']=='CHoCH')})")
for w_ in wick:
    out(f"  {tstr(C[w_['i']]['t'])} {w_['arah']} ekstrem {fmt(w_['ekstrem'])} menembus "
        f"{w_['lab']} {fmt(w_['level'])}, close kembali {fmt(w_['close'])}")
out(f"Jumlah wick-only (bukan BoS/CHoCH): {len(wick)}")

# ---------- CHoCH UTAMA: aturan pilih deterministik ----------
# CHoCH bullish dengan margin penutupan TERBESAR di atas LH terakhir, dengan
# minimal 24 candle data lanjutan (supaya retest & hasilnya bisa diamati).
kandidat = [e for e in events if e["kind"] == "CHoCH" and e["arah"] == "BULLISH"
            and len(C) - e["i"] >= 24]
choch = max(kandidat, key=lambda e: e["margin"])
level = choch["level"]
ci = choch["i"]
out()
out("--- 1. CONTOH CHoCH UTAMA (aturan pilih: CHoCH bullish margin penutupan ---")
out("    terbesar, min. 24 candle lanjutan agar retest bisa diamati) ---")
out(f"  Candle CHoCH    : {tstr(C[ci]['t'])} (indeks {ci})")
out(f"  Level ditembus  : LH {fmt(level)} (swing {tstr(C[choch['sw_i']]['t'])})")
out(f"  Close penembus  : {fmt(choch['close'])} (margin {choch['margin']:+.2f} "
    f"= {choch['margin']/level*100:+.2f}%)")
out(f"  Candle          : O {fmt(C[ci]['o'])} H {fmt(C[ci]['h'])} "
    f"L {fmt(C[ci]['l'])} C {fmt(C[ci]['c'])}")
out("  Jenis           : PENUTUPAN candle di atas LH (CHoCH VALID, bukan wick).")
out("  Catatan: ini BUKAN contoh putaran 2 (19 Nov 10:00, LH 1,787.42, margin")
out("  +6.46). Putaran 3 memakai contoh berbeda dengan margin terbesar di data.")

# ---------- 2. DOWNTREND yang dilawan ----------
t_awal = C[ci]["t"] - timedelta(hours=24)
jendela_dt = [s for s in sw if t_awal <= C[s["i"]]["t"] < C[ci]["t"]]
lh_n = sum(1 for s in jendela_dt if s["lab"] == "LH")
ll_n = sum(1 for s in jendela_dt if s["lab"] == "LL")
out()
out("--- 2. DOWNTREND YANG DILAWAN (swing 24 jam sebelum CHoCH) ---")
for s in jendela_dt:
    out(f"  {tstr(C[s['i']]['t'])}  {s['lab']:3s} ({'HIGH' if s['k']=='H' else 'LOW '})  {fmt(s['p'])}")
out(f"Jumlah LH: {lh_n} | jumlah LL: {ll_n} "
    f"(syarat minimal 2 LH dan 2 LL: {'TERPENUHI' if lh_n >= 2 and ll_n >= 2 else 'TIDAK TERPENUHI'})")
out("Bacaan jujur: LH menurun 1,834.47 -> 1,814.50 dan LL menurun")
out("1,803.63 -> 1,791.41 -> 1,787.11 = downtrend yang jelas. Ada dua pantulan")
out("lawan di dalam jendela (HL 1,814.00 pada 04:00 dan HH 1,842.85 pada 06:00),")
out("tapi keduanya tidak mengubah arah: low berikutnya tetap LL baru dan high")
out("berikutnya tetap LH yang lebih rendah. Downtrend utuh saat CHoCH terjadi.")
ll_pra = last_sw(ci, "L")  # swing low terakhir sebelum CHoCH
out(f"Swing low terakhir sebelum CHoCH: {ll_pra['lab']} {fmt(ll_pra['p'])} "
    f"({tstr(C[ll_pra['i']]['t'])})")

# ---------- 3. RETEST + HH/HL + INVALIDASI + LL BARU ----------
inv = next((j for j in range(ci + 1, len(C)) if C[j]["c"] < level), None)
sesudah = C[ci + 1:inv] if inv else C[ci + 1:]
min_low = min(x["l"] for x in sesudah) if sesudah else None
min_low_t = next(x["t"] for x in sesudah if x["l"] == min_low) if sesudah else None
min_close = min(x["c"] for x in sesudah) if sesudah else None
min_close_t = next(x["t"] for x in sesudah if x["c"] == min_close) if sesudah else None
touches = [x for x in sesudah if x["l"] <= level]
out()
out("--- 3. RETEST LEVEL CHoCH (LH yang ditembus jadi support?) ---")
out(f"  Jendela retest   : {tstr(C[ci + 1]['t'])} s/d "
    f"{tstr(C[inv]['t']) if inv else tstr(C[-1]['t'])} "
    f"({len(sesudah)} candle, sampai invalidasi pertama)")
out(f"  Sentuhan level   : {len(touches)} candle menyentuh/menembus {fmt(level)} "
    f"dari bawah (low <= level)")
for x in touches:
    out(f"    {tstr(x['t'])}  L {fmt(x['l'])}  C {fmt(x['c'])}  "
        f"({'close DI ATAS level' if x['c'] > level else 'close di bawah level'})")
out(f"  Low terendah     : {fmt(min_low)} pada {tstr(min_low_t)} "
    f"(di bawah level {fmt(level - min_low)})")
out(f"  Close terendah   : {fmt(min_close)} pada {tstr(min_close_t)} "
    f"(MASIH DI ATAS level, margin {fmt(min_close - level)})")
out("  -> RETEST MENAHAN PADA PENUTUPAN: setiap candle yang menyentuh level")
out("     menutup kembali DI ATAS level. LH 1,814.50 berubah menjadi support")
out("     (pada basis close; wick sempat menembus sampai 1,802.26).")
out("  HH/HL BARU setelah CHoCH (sebelum invalidasi) — swing pivot:")
for s in sw:
    if ci < s["i"] < inv:
        out(f"    {tstr(C[s['i']]['t'])}  {s['lab']:3s}  {fmt(s['p'])}")
out("    -> YA, terbentuk HH 1,843.49 (17 Nov 12:00) di atas LH 1,838.59,")
out("       didahului HL 1,810.73 (09:00) dan diikuti HL 1,816.06 (13:00).")
out("       Struktur naik (HH + HL) sempat terbentuk setelah CHoCH.")
out("       CATATAN JUJUR: HH 1,843.49 TIDAK melampaui high candle CHoCH")
out("       sendiri (1,866.89) — momentum naiknya rapuh sejak awal.")
if inv:
    out(f"  INVALIDASI: {tstr(C[inv]['t'])} close {fmt(C[inv]['c'])} < {fmt(level)} "
        f"— harga menutup kembali di bawah level CHoCH, {inv - ci} jam setelah CHoCH.")
ll_baru = [s for s in sw if s["i"] > ci and s["k"] == "L" and s["p"] < ll_pra["p"]]
if ll_baru:
    s0 = ll_baru[0]
    out(f"  LL BARU: {tstr(C[s0['i']]['t'])} {s0['lab']} {fmt(s0['p'])} "
        f"< LL pra-CHoCH {fmt(ll_pra['p'])} — harga kembali membuat LL baru.")
    out("  -> KESIMPULAN RETEST: LH yang ditembus sempat jadi support dan HH baru")
    out("     sempat terbentuk, TAPI struktur naik gagal bertahan: invalidasi")
    out("     17 Nov 16:00 lalu LL baru 1,785.81. Reversal TIDAK terkonfirmasi.")

# ---------- 4. WICK-ONLY terdekat sebelum CHoCH utama ----------
wick_sebelum = [w_ for w_ in wick if w_["i"] < ci]
w_terdekat = max(wick_sebelum, key=lambda w_: w_["i"]) if wick_sebelum else None
out()
out("--- 4. BUKTI WICK vs CLOSE (wick-only terdekat sebelum CHoCH utama) ---")
if w_terdekat:
    out(f"  {tstr(C[w_terdekat['i']]['t'])} {w_terdekat['arah']} ekstrem "
        f"{fmt(w_terdekat['ekstrem'])} menembus {w_terdekat['lab']} "
        f"{fmt(w_terdekat['level'])} (swing {tstr(C[w_terdekat['sw_i']]['t'])}),")
    out(f"  TAPI close {fmt(w_terdekat['close'])} kembali ke sisi dalam level.")
    out("  -> BUKAN CHoCH dan BUKAN BoS: hanya wick. Bandingkan dengan CHoCH")
    out(f"     utama yang close-nya {fmt(choch['close'])} BENAR-BENAR di atas LH.")
else:
    out("  Tidak ada wick-only sebelum CHoCH utama dalam data ini.")

# ---------- 5. BoS PEMBANDING di chart yang sama ----------
bos_b = next((e for e in events if e["kind"] == "BoS" and e["arah"] == "BEARISH"
              and e["i"] > ci), None)
out()
out("--- 5. CONTOH BoS DI CHART YANG SAMA (penutupan di bawah LL terakhir) ---")
out(f"  Candle BoS      : {tstr(C[bos_b['i']]['t'])} (BoS bearish PERTAMA setelah")
out("                    CHoCH utama gagal)")
out(f"  Level ditembus  : LL {fmt(bos_b['level'])} (swing {tstr(C[bos_b['sw_i']]['t'])})")
out(f"  Close penembus  : {fmt(bos_b['close'])} (margin {bos_b['margin']:+.2f})")
out(f"  Candle          : O {fmt(C[bos_b['i']]['o'])} H {fmt(C[bos_b['i']]['h'])} "
    f"L {fmt(C[bos_b['i']]['l'])} C {fmt(C[bos_b['i']]['c'])}")
out("  Jenis           : PENUTUPAN candle di bawah LL (BoS VALID, bukan wick)")
out("  CATATAN JUJUR: margin BoS ini sangat tipis (-0.36). Yang membuatnya")
out("  bermakna adalah follow-through pada candle yang sama: low 1,751.39")
out("  (jauh di bawah LL), lalu swing berikutnya LL 1,732.83 (18 Nov 23:00).")
out("  SETELAH BoS — swing 24 candle berikutnya:")
for s in sw:
    if bos_b["i"] < s["i"] <= bos_b["i"] + 24:
        out(f"    {tstr(C[s['i']]['t'])}  {s['lab']:3s}  {fmt(s['p'])}")
out("    -> Setelah BoS sempat ada pantulan (HH 1,836.00 + HL 1,796.83,")
out("    itulah CHoCH 18 Nov 04:00), TAPI pantulan itu juga gagal: LL")
out("    1,732.83 (18 Nov 23:00) lalu LL berurutan 1,723.52 -> 1,717.82 ->")
out("    1,581.47 (21 Nov 02:00). BoS = kelanjutan downtrend, kebalikan dari")
out("    CHoCH yang menjanjikan reversal. Harga terakhir data 1,609.23,")
out("    jauh di bawah level CHoCH 1,814.50.")
out()
out("  RINGKASAN PERBANDINGAN:")
out(f"    CHoCH {tstr(C[ci]['t'])} : close di ATAS LH {fmt(level)} (MELAWAN tren)")
out("      -> retest menahan pada close + HH 1,843.49 sempat terbentuk")
out("      -> GAGAL: invalidasi 17 Nov 16:00, LL baru 1,785.81.")
out(f"    BoS   {tstr(C[bos_b['i']]['t'])} : close di BAWAH LL {fmt(bos_b['level'])} (SEARAH tren)")
out("      -> LL baru berurutan, downtrend berlanjut sampai 1,581.47.")
out("    Mengapa yang satu CHoCH dan yang satu BoS: level yang ditembus")
out("    berbeda ARAHNYA terhadap tren. CHoCH menembus LH (rintangan di")
out("    atas, melawan downtrend) = peringatan reversal. BoS menembus LL")
out("    (lantai di bawah, searah downtrend) = konfirmasi kelanjutan.")

# ---------- 6. RENCANA PAPER TRADE 1% — SKENARIO CHoCH UTAMA ----------
out()
out("--- 6. RENCANA PAPER TRADE LENGKAP (1% risiko, tanpa eksekusi uang asli) ---")
modal = 10000.0
risiko_usd = 0.01 * modal  # 1%
entry = level  # retest LH yang ditembus (support), HANYA setelah terkonfirmasi
sl = round(ll_pra["p"] * 0.9975, 2)  # di balik LL terakhir pra-CHoCH + buffer 0,25%
risk = entry - sl
qty = risiko_usd / risk
target = round(entry + 2 * risk, 2)  # RR 1:2
# fill + konfirmasi retest: candle pertama setelah CHoCH yang low-nya <= entry
fill = next((x for x in C[ci + 1:] if x["l"] <= entry), None)
fill_i = C.index(fill)
konfirmasi = fill["c"] > entry
out("  Skenario        : LONG pada CHoCH bullish valid 16 Nov 21:00")
out(f"  Level ditembus  : LH {fmt(entry)} (16 Nov 18:00) -> menjadi support")
out(f"  Entry           : LONG LIMIT di retest {fmt(entry)} — HANYA bila candle")
out("                    retest menutup kembali DI ATAS level (retest terkonfirmasi).")
out(f"  Stop loss       : {fmt(sl)} (di balik LL terakhir pra-CHoCH "
    f"{fmt(ll_pra['p'])}, buffer 0,25% = {fmt(ll_pra['p'] * 0.0025)})")
out("                    Setup batal bila H1 close di bawah level CHoCH "
    f"{fmt(entry)} (invalidasi).")
out(f"  Target          : {fmt(target)} (RR 1:2; risiko {fmt(risk)}/ETH,")
out(f"                    reward {fmt(2 * risk)}/ETH)")
out(f"  Risiko          : 1% x ${modal:,.0f} = ${risiko_usd:,.0f} per ide")
out(f"  Ukuran posisi   : ${risiko_usd:,.0f} / {fmt(risk)} = {qty:.4f} ETH")
out(f"  Nilai notional  : {qty:.4f} x {fmt(entry)} = ${qty * entry:,.2f} "
    f"(< modal ${modal:,.0f}, tanpa leverage)")
out(f"  R:R             : 1 : 2,00 (risiko ${risiko_usd:,.0f} untuk target "
    f"+${2 * risiko_usd:,.0f})")
out("  HASIL DI DATA (cek jujur, candle per candle setelah CHoCH):")
out(f"    Fill retest   : {tstr(fill['t'])} low {fmt(fill['l'])} menyentuh "
    f"{fmt(entry)}; close {fmt(fill['c'])} "
    f"({'DI ATAS level -> retest TERKONFIRMASI, entry VALID' if konfirmasi else 'di bawah level -> entry BATAL'})")
max_h_after = max(x["h"] for x in C[fill_i + 1:])
max_h_t = next(x["t"] for x in C[fill_i + 1:] if x["h"] == max_h_after)
tp_hit = next((x for x in C[fill_i + 1:] if x["h"] >= target), None)
sl_hit = next((x for x in C[fill_i + 1:] if x["l"] < sl), None)
out(f"    High tertinggi setelah entry: {fmt(max_h_after)} pada {tstr(max_h_t)} "
    f"-> target {fmt(target)} {'TERCAPAI' if tp_hit else 'TIDAK PERNAH tercapai'}.")
if sl_hit:
    out(f"    SL pertama kena: {tstr(sl_hit['t'])} (low {fmt(sl_hit['l'])} < SL "
        f"{fmt(sl)}) -> rugi penuh ${risiko_usd:,.0f} (1% modal).")
    out("    -> HASIL PAPER TRADE: LOSS -1,00% (-$100,00). CHoCH valid + retest")
    out("       menahan + HH baru TERNYATA TIDAK CUKUP: reversal gagal,")
    out("       downtrend kembali dan SL kena pada candle BoS 17 Nov 22:00.")
inv_exit = C[inv]["c"] if inv else None
if inv_exit:
    rugi_inv = (entry - inv_exit) * qty
    out(f"    ALTERNATIF DISIPLIN: keluar saat invalidasi {tstr(C[inv]['t'])} "
        f"close {fmt(inv_exit)} -> rugi hanya ${rugi_inv:,.2f} "
        f"({rugi_inv / modal * 100:.2f}% modal), bukan ${risiko_usd:,.0f}.")
    out("    Pelajaran: invalidasi CHoCH (close kembali di bawah level) adalah")
    out("    sinyal keluar yang murah — menunggu SL penuh membuang 1% untuk")
    out("    tesis yang sudah batal 6 jam sebelumnya.")
out("  ATURAN YANG DILANGGAR BILA ENTRY LANGSUNG: entry di close CHoCH")
out(f"  ({fmt(choch['close'])}) tanpa menunggu retest = mengejar harga; rencana")
out("  ini menolak itu — entry HANYA di retest terkonfirmasi.")

# ---------- 7. KUIS RESMI PUTARAN 3 ----------
out()
out("--- 7. KUIS RESMI PUTARAN 3 (L19, server Space) ---")
out("Soal: ETH/USDT sedang downtrend dengan Lower High (LH) dan Lower Low (LL).")
out("Harga kemudian menembus dan menutup candle H1 di atas LH terakhir di")
out("$2.480, lalu saat retest level itu berubah menjadi support dan harga")
out("membuat Higher High baru. Apa kesimpulan paling tepat dari rangkaian ini?")
out("  [0] \"Itu adalah BoS, jadi tren turun dipastikan berlanjut karena")
out("      kenaikan hanya sementara.\"")
out("  [1] \"Itu adalah CHoCH yang terkonfirmasi sebagai peringatan awal potensi")
out("      reversal ke atas, karena penembusan melawan tren diikuti retest")
out("      menjadi support dan struktur Higher High baru.\"")
out("  [2] \"Itu bukan sinyal apa pun, karena CHoCH hanya bisa terjadi di")
out("      uptrend dan tidak berlaku di downtrend.\"")
out("  [3] \"Itu adalah kepastian reversal penuh, jadi sebaiknya langsung entry")
out("      all-in tanpa menunggu konfirmasi apa pun.\"")
out("JAWABAN: [1]")
out("Penalaran:")
out("  - Penutupan H1 DI ATAS LH terakhir, MELAWAN downtrend, adalah definisi")
out("    CHoCH bullish (materi L19): CHoCH = penembusan struktur melawan tren.")
out("    BoS sebaliknya SEARAH tren — di downtrend, BoS adalah close di bawah")
out("    LL, bukan di atas LH. Jadi opsi [0] salah klasifikasi: yang ditembus")
out("    adalah LH (melawan tren), bukan LL (searah tren).")
out("  - Opsi [2] salah arah definisi: CHoCH ada di dua arah. Di uptrend,")
out("    CHoCH bearish = close di bawah HL terakhir; di downtrend, CHoCH")
out("    bullish = close di atas LH terakhir. Materi L19 memberi contoh")
out("    uptrend, tapi definisinya simetris — latihan putaran 3 ini sendiri")
out("    membuktikannya di data nyata: 16 Nov 21:00 close 1,846.46 menembus")
out("    LH 1,814.50 dalam downtrend = CHoCH bullish yang valid.")
out("  - Opsi [3] salah karena materi L19 tegas: CHoCH BUKAN berarti tren")
out("    langsung berbalik total dan BUKAN kepastian reversal. Ia hanya")
out("    peringatan dini. All-in tanpa konfirmasi melanggar manajemen risiko")
out("    (rencana paper trade latihan ini membatasi risiko 1% per ide).")
out("  - Mengapa [1] paling tepat: tiga lapis konfirmasi berurutan — (a) close")
out("    di atas LH = CHoCH valid (bukan wick), (b) retest level berubah")
out("    menjadi support = pembeli mempertahankan level yang direbut, (c) HH")
out("    baru = struktur naik mulai terbentuk. Itu persis definisi 'CHoCH")
out("    yang terkonfirmasi sebagai peringatan awal potensi reversal'.")
out("  - Batas jujur (dari latihan data nyata): 'terkonfirmasi' di sini TIDAK")
out("    sama dengan 'reversal pasti terjadi'. Contoh putaran 3 ini sendiri")
out("    menunjukkan CHoCH yang memenuhi (a)+(b)+(c) — retest menahan, HH")
out("    1,843.49 terbentuk — lalu GAGAL: invalidasi 17 Nov 16:00, LL baru")
out("    1,785.81, BoS 22:00, dan paper trade -1%. Jadi [1] benar sebagai")
out("    'peringatan awal potensi reversal', bukan sebagai jaminan reversal.")
out("  - Catatan: level $2.480 pada soal adalah skenario hipotetis dari server")
out("    (ETH pada data 13-21 Nov 2026 bergerak $1.581-$2.023); jawaban")
out("    diambil dari nalar materi, bukan dari level data.")

out()
out("=" * 78)
out("KESIMPULAN PUTARAN 3")
out("CHoCH 16 Nov 21:00 (close 1,846.46 > LH 1,814.50, margin +31.96) adalah")
out("sinyal reversal awal yang VALID secara definisi — penutupan melawan tren,")
out("retest menahan pada close, HH 1,843.49 terbentuk — TAPI pada skala H1 ini")
out("ia berakhir sebagai FALSE BREAK / reversal gagal: invalidasi 17 Nov 16:00,")
out("LL baru 1,785.81, BoS 17 Nov 22:00, downtrend berlanjut ke 1,581.47.")
out("Paper trade disiplin (entry retest 1,814.50, SL 1,782.64, target 1,878.22,")
out("RR 1:2, risiko 1%) berakhir LOSS -1,00%; keluar saat invalidasi hanya")
out("merugi ~0,07%. CHoCH = peringatan dini, bukan perintah entry dan bukan")
out("jaminan reversal — persis seperti yang diajarkan materi L19.")
out("=" * 78)
out("SELESAI — L19 Putaran 3 Resmi (reviewId 46). File skrip: review3_space_choch.py")
out("Paper only: tidak ada uang asli, API key, order, atau wallet yang dipakai.")
out("=" * 78)

with open(OUT, "w") as f:
    f.write("\n".join(LINES) + "\n")
print(f"[tersimpan] {OUT}")
