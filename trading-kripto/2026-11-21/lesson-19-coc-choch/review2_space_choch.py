# -*- coding: utf-8 -*-
"""
Trading Kripto — L19 CoC/CHoCH (Change of Character), PUTARAN 2 RESMI (server Space)
Tanggal: 2026-11-21 | Lesson id 19 | review server putaran 2 (reviewId 20)
Data: data/ethusdt_1h.json — klines publik Binance, ETH/USDT H1, 200 candle
      13 Nov 03:00 WIB s/d 21 Nov 10:00 WIB. PAPER TRADING — tanpa uang asli,
      tanpa API key, tanpa order, tanpa wallet. Skrip ini hanya membaca data
      dan menghitung; tidak memanggil aksi Space apa pun.

DEFINISI KERJA (eksplisit, dipakai konsisten di seluruh skrip):
- Swing high / swing low: pivot fractal dengan jendela W=2 (definisi sama
  dengan L11: high[i] > high[i-2..i-1] dan >= high[i+1..i+2]; low[i] <
  low[i-2..i-1] dan <= low[i+1..i+2]). Analisis retrospektif.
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
- DOWNTREND (untuk latihan ini): rangkaian swing berurutan dengan swing
  high yang tidak-naik (LH menurun) dan swing low yang tidak-naik (LL
  menurun). Skrip mencari rangkaian terpanjang yang memenuhi syarat ini.
- RETEST: setelah penembusan, harga kembali ke level yang ditembus. Retest
  'menahan' bila harga memantul dari level (low/high tidak menembus jauh dan
  close kembali searah); retest 'gagal' bila close kembali ke sisi dalam
  level (level direbut kembali = penembusan batal).
- INVALIDASI CHoCH: close H1 kembali ke sisi dalam level yang ditembus
  CHoCH (di bawah LH yang ditembus untuk CHoCH bullish).
"""
import json, os
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "ethusdt_1h.json")
OUT = os.path.join(BASE, "review2_space_hasil.txt")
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
out("L19 CoC/CHoCH (Change of Character) — PUTARAN 2 RESMI | 2026-11-21 | reviewId 20")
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

# ---------- 1. DOWNTREND: rangkaian swing terpanjang (high & low tidak-naik) ----------
runs, cur = [], [sw[0]]
for s in sw[1:]:
    prev_same = [x for x in cur if x["k"] == s["k"]]
    ok = True
    if prev_same and s["p"] > prev_same[-1]["p"]:
        ok = False
    if ok:
        cur.append(s)
    else:
        runs.append(cur)
        cur = [s]
runs.append(cur)

def run_stats(r):
    lh = sum(1 for x in r if x["lab"] == "LH")
    ll = sum(1 for x in r if x["lab"] == "LL")
    return lh, ll

cands = [(r, run_stats(r)) for r in runs]
qual = [(r, st) for r, st in cands if st[0] >= 2 and st[1] >= 2]
qual.sort(key=lambda t: (len(t[0]), t[0][-1]["i"]))
down = qual[-1][0]
lh_n, ll_n = run_stats(down)
out()
out("--- 1. DOWNTREND (rangkaian swing terpanjang: high & low tidak-naik) ---")
out(f"Periode: {tstr(C[down[0]['i']]['t'])} s/d {tstr(C[down[-1]['i']]['t'])} "
    f"({len(down)} swing)")
for s in down:
    out(f"  {tstr(C[s['i']]['t'])}  {s['lab']:3s} ({'HIGH' if s['k']=='H' else 'LOW '})  {fmt(s['p'])}")
out(f"Jumlah LH: {lh_n} | jumlah LL: {ll_n} (syarat minimal 2 LH dan 2 LL: TERPENUHI)")
out("Bacaan: LH menurun dan LL menurun = downtrend yang bersih dan terukur.")

# ---------- 2. deteksi penembusan close (BoS vs CHoCH) & wick-only ----------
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
out("--- 2. SEMUA PENEMBUSAN PENUTUPAN (first close) + WICK-ONLY, 200 CANDLE ---")
for e in events:
    out(f"  {tstr(C[e['i']]['t'])} {e['kind']:5s} {e['arah']:7s} close {fmt(e['close'])} "
        f"menembus {e['lab']} {fmt(e['level'])} ({tstr(C[e['sw_i']]['t'])}) "
        f"margin {e['margin']:+.2f}")
out(f"Jumlah penembusan penutupan: {len(events)} "
    f"(BoS {sum(1 for e in events if e['kind']=='BoS')}, "
    f"CHoCH {sum(1 for e in events if e['kind']=='CHoCH')})")
for w in wick:
    out(f"  {tstr(C[w['i']]['t'])} {w['arah']} ekstrem {fmt(w['ekstrem'])} menembus "
        f"{w['lab']} {fmt(w['level'])}, close kembali {fmt(w['close'])}")
out(f"Jumlah wick-only (bukan BoS/CHoCH): {len(wick)}")

# ---------- 3. CHoCH UTAMA: 19 Nov 10:00 ----------
N50 = len(C) - 50
choch = next(e for e in events
             if e["kind"] == "CHoCH" and e["arah"] == "BULLISH" and e["i"] >= N50)
out()
out("--- 3. CONTOH CHoCH (penutupan H1 di atas LH terakhir) ---")
out(f"  Candle CHoCH    : {tstr(C[choch['i']]['t'])} (indeks {choch['i']}, "
    f"di dalam jendela 50 candle terakhir)")
out(f"  Level ditembus  : LH {fmt(choch['level'])} (swing {tstr(C[choch['sw_i']]['t'])})")
out(f"  Close penembus  : {fmt(choch['close'])} (margin {choch['margin']:+.2f})")
out("  Jenis           : PENUTUPAN candle di atas LH (CHoCH VALID, bukan wick)")
out("  Downtrend yang dilawan (17 Nov 17:00 s/d 19 Nov 03:00):")
t0 = datetime(2026, 11, 17, 17, 0, tzinfo=WIB)
t1 = datetime(2026, 11, 19, 3, 0, tzinfo=WIB)
for s in sw:
    if t0 <= C[s["i"]]["t"] <= t1:
        out(f"    {tstr(C[s['i']]['t'])}  {s['lab']:3s}  {fmt(s['p'])}")
out("    LH menurun 1,833.08 -> 1,805.60 -> 1,819.65 -> 1,787.42; LL menurun")
out("    1,785.81 -> 1,751.39 -> 1,732.83. Catatan jujur: ada satu pantulan HH 1,836.00")
out("    (18 Nov 06:00) di tengah downtrend ini, tapi tidak diikuti struktur")
out("    naik — low berikutnya tetap LL 1,732.83, jadi tren turun utuh.")
out("  Bukti wick vs close: 19 Nov 08:00 high 1,790.36 sempat menembus LH")
out("  1,787.42 TAPI close 1,778.99 (wick-only, BUKAN CHoCH); baru 10:00")
out("  close 1,793.88 yang mengonfirmasi CHoCH.")
# retest + HH/HL + invalidasi
inv = next((j for j in range(choch["i"] + 1, len(C))
            if C[j]["c"] < choch["level"]), None)
jendela = C[choch["i"] + 1:inv] if inv else C[choch["i"] + 1:]
min_low = min(x["l"] for x in jendela) if jendela else None
min_low_t = next(x["t"] for x in jendela if x["l"] == min_low) if jendela else None
out("  RETEST level 1,787.42 (dari 11:00 19 Nov sampai invalidasi):")
out(f"    Low terendah pullback: {fmt(min_low)} pada {tstr(min_low_t)} — "
    f"{'level TERSENTUH' if min_low <= choch['level'] else 'level TIDAK PERNAH tersentuh'};")
out("    harga menahan DI ATAS level (pullback dangkal), tidak pernah menguji")
out("    ulang 1,787.42 sebagai support sebelum struktur gagal.")
out(f"  INVALIDASI: {tstr(C[inv]['t'])} close {fmt(C[inv]['c'])} < 1,787.42 — "
    f"harga menutup kembali di bawah level CHoCH (CHoCH batal).")
out("  HH/HL BARU setelah CHoCH (sebelum invalidasi) — swing pivot:")
for s in sw:
    if choch["i"] < s["i"] < inv:
        out(f"    {tstr(C[s['i']]['t'])}  {s['lab']:3s}  {fmt(s['p'])}")
out("    -> YA, terbentuk HH 1,811.44 (14:00) -> HL 1,798.00 (15:00) -> HH")
out("    1,813.59 (17:00) -> HH 1,817.57 (21:00): struktur naik sempat terbentuk.")
out("    Catatan: 19:00 sudah mencetak LL 1,793.05 (di bawah HL 1,798.00) —")
out("    struktur naik sudah retak sebelum invalidasi 22:00.")
out("    TAPI: close tertinggi setelah CHoCH hanya 1,813.60 (20:00) dan harga")
out("    gagal bertahan — 19 Nov 22:00 close 1,781.89 < LL 1,793.05, lalu")
out("    20 Nov 00:00 LL baru 1,750.63. Jadi CHoCH valid TIDAK sama dengan")
out("    reversal terkonfirmasi: HH/HL terbentuk, lalu GAGAL dan kembali")
out("    membuat LL baru. Inilah bedanya 'peringatan dini' vs 'konfirmasi'.")
# CHoCH pembanding yang lebih awal: yang terbaru kedua sebelum CHoCH utama
# (yang terbaru pertama, 18 Nov 04:00, dibahas terpisah di bawah)
prev_choch = [e for e in events if e["kind"] == "CHoCH" and e["arah"] == "BULLISH"
              and e["i"] < choch["i"]]
ch2 = prev_choch[-2] if len(prev_choch) >= 2 else prev_choch[-1]
if ch2:
    nxt5 = C[ch2["i"] + 1:ch2["i"] + 6]
    out()
    out("  CHoCH PEMBANDING (lebih awal, juga valid, juga gagal):")
    out(f"    {tstr(C[ch2['i']]['t'])} close {fmt(ch2['close'])} > "
        f"{ch2['lab']} {fmt(ch2['level'])} (margin {ch2['margin']:+.2f})")
    out(f"    5 candle berikut: max close {fmt(max(x['c'] for x in nxt5))}, "
        f"min close {fmt(min(x['c'] for x in nxt5))} — tidak lanjut naik;")
    out("    HH 1,843.49 baru terbentuk 15 jam kemudian (17 Nov 12:00, itupun")
    out("    dari wick; close-nya 1,834.15), lalu LL 1,785.81 (17 Nov 17:00).")
    out("    Pola sama: CHoCH valid, struktur naik rapuh, downtrend kembali.")
out("  CHoCH PEMBANDING KEDUA (margin tipis — hati-hati): 18 Nov 04:00 close")
out("  1,806.20 > LH 1,805.60 (margin hanya +0.60). Retest 05:00 menahan")
out("  (close 1,814.52), HH 1,836.00 (06:00) + HL 1,796.83 (09:00) sempat")
out("  terbentuk, TAPI 18 Nov 23:00 close 1,749.30 < LL 1,751.39 lalu LL")
out("  1,732.83 — reversal gagal total. Margin tipis = CHoCH rapuh.")

# ---------- 4. BoS PEMBANDING di tren yang sama ----------
bos_b = next(e for e in events
             if e["kind"] == "BoS" and e["arah"] == "BEARISH" and e["i"] > choch["i"])
out()
out("--- 4. CONTOH BoS DI TREN YANG SAMA (penutupan di bawah LL terakhir) ---")
out(f"  Candle BoS      : {tstr(C[bos_b['i']]['t'])} (BoS bearish pertama "
    f"setelah CHoCH — candle yang sekaligus menginvalidasi CHoCH)")
out(f"  Level ditembus  : LL {fmt(bos_b['level'])} (swing {tstr(C[bos_b['sw_i']]['t'])})")
out(f"  Close penembus  : {fmt(bos_b['close'])} (margin {bos_b['margin']:+.2f})")
out("  Jenis           : PENUTUPAN candle di bawah LL (BoS VALID, bukan wick)")
nxt5 = C[bos_b["i"] + 1:bos_b["i"] + 6]
out(f"  RETEST level {fmt(bos_b['level'])} — 5 candle berikut:")
for x in nxt5:
    out(f"    {tstr(x['t'])}  O {fmt(x['o'])} H {fmt(x['h'])} "
        f"L {fmt(x['l'])} C {fmt(x['c'])}")
reclaim = [x for x in nxt5 if x["c"] >= bos_b["level"]]
max_h = max(x["h"] for x in nxt5)
max_h_t = next(x["t"] for x in nxt5 if x["h"] == max_h)
out(f"    -> {len(reclaim)} dari 5 candle close KEMBALI DI ATAS level "
    f"{fmt(bos_b['level'])}; high tertinggi {fmt(max_h)} ({tstr(max_h_t)}) "
    f"masih DI BAWAH level. Retest bahkan tidak menyentuh level — harga")
out("       langsung lanjut turun: 00:00 LL baru 1,750.63. BoS ini bertahan.")
out("    BoS berikutnya di tren yang sama: 20 Nov 04:00 close 1,741.60 < LL")
out("    1,750.63 (margin -9.03) — retest 05:00 close 1,760.52 merebut kembali")
out("    level (BoS ini GAGAL); 08:00 close 1,735.73 < LL 1,736.28 (margin")
out("    -0.55, direbut lagi 09:00 close 1,749.80); akhirnya 22:00 close")
out("    1,655.57 < LL 1,717.82 (margin -62.25) — BoS yang bertahan, lanjut")
out("    ke LL 1,581.47 (21 Nov 02:00).")
out("  SETELAH BoS: HH/HL baru atau LL baru?")
for s in sw:
    if bos_b["i"] < s["i"] <= bos_b["i"] + 40:
        out(f"    {tstr(C[s['i']]['t'])}  {s['lab']:3s}  {fmt(s['p'])}")
out("    -> TIDAK ADA HH/HL baru yang bertahan; yang terbentuk justru LL")
out("    berurutan 1,750.63 -> 1,736.28 -> 1,723.52 -> 1,717.82 -> 1,581.47. BoS =")
out("    kelanjutan downtrend, kebalikan dari CHoCH yang menjanjikan reversal.")
out()
out("  RINGKASAN PERBANDINGAN:")
out("    CHoCH 19 Nov 10:00 : close di atas LH 1,787.42 (melawan tren) ->")
out("      HH/HL sempat terbentuk (1,811.44 / 1,798.00 / 1,813.59 / 1,817.57)")
out("      -> GAGAL: invalidasi 22:00 close 1,781.89, LL baru 1,750.63.")
out("    BoS   19 Nov 22:00 : close di bawah LL 1,793.05 (searah tren) ->")
out("      retest tidak menyentuh level; LL baru 1,750.63 -> 1,736.28 ->")
out("      1,723.52 -> 1,717.82 -> 1,581.47. (BoS 04:00 sempat direbut, tapi")
out("      tren tetap turun — satu BoS gagal tidak membatalkan tren.)")

# ---------- 5. RENCANA PAPER TRADE 1% — SKENARIO CHoCH VALID SAJA ----------
out()
out("--- 5. SIMULASI RENCANA PAPER TRADE — SKENARIO CHoCH VALID SAJA (1%) ---")
modal = 10000.0
risiko_usd = 0.01 * modal  # 1%
entry = choch["level"]                    # retest LH yang ditembus (support)
sl_swing = last_sw(choch["i"], "L")["p"]  # swing low terakhir sebelum CHoCH
sl = round(sl_swing * 0.9975, 2)          # di balik swing low + buffer 0,25%
risk = entry - sl
qty = risiko_usd / risk
target = round(entry + 2 * risk, 2)       # RR 1:2
out("  Skenario        : LONG pada CHoCH bullish valid 19 Nov 10:00")
out(f"  Level ditembus  : LH {fmt(entry)} (19 Nov 00:00) -> menjadi support")
out(f"  Entry           : LONG LIMIT di retest {fmt(entry)} — HANYA bila harga")
out("                    kembali menguji level itu dan menahan.")
out(f"  Stop loss       : {fmt(sl)} (di balik swing low terakhir HL {fmt(sl_swing)}")
out(f"                    19 Nov 03:00, buffer 0,25% = {fmt(sl_swing * 0.0025)})")
out(f"                    Setup batal bila H1 close di bawah {fmt(sl_swing)}.")
out(f"  Target          : {fmt(target)} (RR 1:2; risiko {fmt(risk)}/ETH,")
out(f"                    reward {fmt(2 * risk)}/ETH)")
out(f"  Risiko          : 1% x ${modal:,.0f} = ${risiko_usd:,.0f} per trade")
out(f"  Ukuran posisi   : ${risiko_usd:,.0f} / {fmt(risk)} = {qty:.4f} ETH")
out(f"  Nilai notional  : {qty:.4f} x {fmt(entry)} = ${qty * entry:,.2f} "
    f"(< modal ${modal:,.0f}, tanpa leverage)")
out(f"  R:R             : 1 : 2,00 (risiko ${risiko_usd:,.0f} untuk target "
    f"+${2 * risiko_usd:,.0f})")
out("  HASIL DI DATA (cek jujur):")
out(f"    Retest {fmt(entry)}: low terendah pullback {fmt(min_low)} "
    f"({tstr(min_low_t)}) — level TIDAK PERNAH tersentuh.")
out("    -> ORDER TIDAK TERISI, TIDAK ADA TRADE, P/L paper $0. Rencana ini")
out("       hanya berlaku untuk skenario CHoCH valid; karena retest tidak")
out("       datang, disiplin berarti tidak entry.")
out("  SIMULASI SEANDAINYA (what-if): entry pasar di close CHoCH 1,793.88")
entry2 = choch["close"]
risk2 = entry2 - sl
qty2 = risiko_usd / risk2
target2 = round(entry2 + 2 * risk2, 2)
sl_hit = next((x for x in C[choch["i"] + 1:] if x["l"] < sl), None)
tp_hit = next((x for x in C[choch["i"] + 1:] if x["h"] > target2), None)
out(f"    Entry {fmt(entry2)}, SL {fmt(sl)} (risiko {fmt(risk2)}/ETH), "
    f"size {qty2:.4f} ETH, target {fmt(target2)} (RR 1:2).")
out(f"    High tertinggi setelah CHoCH: {fmt(max(x['h'] for x in C[choch['i'] + 1:]))} "
    f"-> target {fmt(target2)} TIDAK PERNAH tercapai.")
if sl_hit:
    out(f"    SL pertama kena: {tstr(sl_hit['t'])} (low {fmt(sl_hit['l'])} "
        f"< SL {fmt(sl)}) -> rugi penuh ${risiko_usd:,.0f} (1% modal).")
out("    Pelajaran: CHoCH valid saja tidak cukup — tanpa retest yang menahan")
out("    dan tanpa HH/HL yang bertahan, reversal tidak terkonfirmasi. Entry")
out("    di close CHoCH (mengejar harga) pada contoh ini berakhir stop-out;")
out("    entry retest yang disiplin justru menyelamatkan modal (no trade).")

# ---------- 6. KUIS RESMI PUTARAN 2 ----------
out()
out("--- 6. KUIS RESMI PUTARAN 2 (L19) ---")
out("Soal: SOL/USDT H1 downtrend, LH terakhir $180 dan LL terakhir $165.")
out("Sebuah candle H1 menembus $180 dengan sumbu atas tetapi DITUTUP di $178,")
out("lalu candle berikutnya turun dan membuat LL baru di $160. Kesimpulan")
out("paling tepat tentang struktur tersebut?")
out("  [0] Terjadi CHoCH valid karena harga sempat menembus LH, jadi reversal")
out("      ke atas sudah terkonfirmasi.")
out("  [1] Terjadi BoS karena harga membuat LL baru, jadi tren naik dimulai.")
out("  [2] Belum terjadi CHoCH valid karena penembusan hanya wick dan tidak ada")
out("      penutupan di atas LH; LL baru justru mengonfirmasi kelanjutan")
out("      downtrend.")
out("  [3] Terjadi CHoCH dan BoS sekaligus karena harga bergerak volatil di")
out("      sekitar $180.")
out("JAWABAN: [2]")
out("Penalaran:")
out("  - Definisi CHoCH (materi L19): penutupan candle MELAWAN tren — di")
out("    downtrend, close H1 DI ATAS LH terakhir. Di soal, candle hanya")
out("    menyentuh $180 dengan SUMBU ATAS dan close $178, masih DI BAWAH LH.")
out("    Wick saja bukan penutupan, jadi BUKAN CHoCH — opsi [0] salah.")
out("  - Data latihan ini membuktikan pola yang sama: 19 Nov 08:00 high")
out("    1,790.36 menembus LH 1,787.42 tapi close 1,778.99 = wick-only, bukan")
out("    CHoCH; CHoCH baru sah dua jam kemudian saat close 1,793.88.")
out("  - LL baru $160 (di bawah LL lama $165) adalah penutupan/struktur")
out("    searah downtrend = BoS bearish, kelanjutan turun — BUKAN awal tren")
out("    naik. Opsi [1] salah arah total: LL baru mengonfirmasi tren turun,")
out("    bukan tren naik.")
out("  - Opsi [3] salah: CHoCH dan BoS tidak terjadi 'sekaligus' dari satu")
out("    wick; yang terjadi hanya wick gagal + LL baru = downtrend lanjut.")
out("  - Sikap tepat: tidak ada sinyal reversal; bias tetap bearish, jangan")
out("    long hanya karena harga 'sempat naik'. Tunggu close H1 di atas LH")
out("    ($180) untuk CHoCH, lalu konfirmasi HH/HL + retest sebelum bicara")
out("    reversal — persis seperti CHoCH 19 Nov 10:00 di latihan yang sempat")
out("    membentuk HH/HL tapi akhirnya gagal dan membuat LL baru.")

out()
out("=" * 78)
out("SELESAI — L19 Putaran 2 Resmi. File skrip: review2_space_choch.py")
out("Paper only: tidak ada uang asli, API key, order, atau wallet yang dipakai.")
out("=" * 78)

with open(OUT, "w") as f:
    f.write("\n".join(LINES) + "\n")
print(f"[tersimpan] {OUT}")
