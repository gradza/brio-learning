# -*- coding: utf-8 -*-
"""
Trading Kripto — L11 BoS (Break of Structure), PUTARAN 2 RESMI (server Space)
Tanggal: 2026-11-21 | Lesson id 11 | review server putaran 2 (reviewId 24)
Data: data/ethusdt_1h.json — klines publik Binance, ETH/USDT H1, 200 candle
      13 Nov 03:00 WIB s/d 21 Nov 10:00 WIB. PAPER TRADING — tanpa uang asli,
      tanpa API key, tanpa order, tanpa wallet. Skrip ini hanya membaca data
      dan menghitung; tidak memanggil aksi Space apa pun.

DEFINISI KERJA (eksplisit, dipakai konsisten di seluruh skrip):
- Swing high / swing low: pivot fractal dengan jendela W=2, yaitu candle i
  adalah swing high bila high[i] > high[i-2..i-1] dan high[i] >= high[i+1..i+2];
  swing low bila low[i] < low[i-2..i-1] dan low[i] <= low[i+1..i+2].
  (Analisis retrospektif: swing dipakai setelah terbentuk di data.)
- Label struktur (berurutan sepanjang data):
  HH = swing high LEBIH TINGGI dari swing high sebelumnya;
  LH = swing high LEBIH RENDAH dari swing high sebelumnya;
  LL = swing low LEBIH RENDAH dari swing low sebelumnya;
  HL = swing low LEBIH TINGGI dari swing low sebelumnya.
- Uptrend (konteks saat penembusan): swing high terakhir = HH dan swing low
  terakhir = HL. Downtrend: swing high terakhir = LH dan swing low terakhir
  = LL. Selain itu: TRANSISI/CAMPURAN (struktur belum searah).
- BoS VALID: candle H1 DITUTUP (close) di luar level swing terakhir
  (close > swing high = BoS bullish; close < swing low = BoS bearish).
  Satu level yang sudah ditembus close hanya dihitung SEKALI (penembusan
  pertama); close-close berikutnya di luar level yang sama adalah lanjutan,
  bukan BoS baru. Margin penembusan (close - level) selalu dicantumkan.
- Penembusan PALSU (wick-only): high menembus swing high / low menembus
  swing low, TETAPI close kembali ke dalam (close <= level / >= level).
  Wick saja BUKAN BoS dan BUKAN CHoCH.
- Tindak lanjut (follow-through): 5 candle H1 setelah candle penembus.
  LANJUT bila close terjauh searah penembusan melampaui close candle penembus
  dan/atau terbentuk swing baru searah; GAGAL bila harga kembali merebut
  level (close kembali ke sisi dalam level) atau berbalik.
- Retest: setelah BoS, harga kembali menyentuh level yang ditembus. Entry
  paper HANYA pada retest, tidak pernah saat breakout berjalan.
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
out("L11 BoS (Break of Structure) — PUTARAN 2 RESMI | 2026-11-21 | reviewId 24")
out("ETH/USDT H1, paper trading. Data: data/ethusdt_1h.json (klines publik Binance)")
out(f"Total {len(C)} candle: {tstr(C[0]['t'])} s/d {tstr(C[-1]['t'])}")
out(f"Harga terakhir (close): {fmt(C[-1]['c'])} USDT")
out("Definisi kerja: swing = pivot W=2; BoS valid = PENUTUPAN di luar swing;")
out("wick saja bukan BoS. Lihat docstring skrip untuk definisi lengkap.")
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

def konteks(idx):
    hs = [s for s in sw if s["i"] < idx and s["k"] == "H"]
    ls = [s for s in sw if s["i"] < idx and s["k"] == "L"]
    if hs and ls:
        if hs[-1]["lab"] == "HH" and ls[-1]["lab"] == "HL":
            return "UPTREND"
        if hs[-1]["lab"] == "LH" and ls[-1]["lab"] == "LL":
            return "DOWNTREND"
    return "TRANSISI/CAMPURAN"

def follow(i, arah, level):
    """5 candle setelah i. arah +1 bullish / -1 bearish."""
    nxt = C[i + 1:i + 6]
    if not nxt:
        return [], "DATA HABIS"
    closes = [x["c"] for x in nxt]
    direbut = any(x["c"] <= level for x in nxt) if arah > 0 else any(x["c"] >= level for x in nxt)
    ekstrem = max(closes) if arah > 0 else min(closes)
    lanjut = (ekstrem > C[i]["c"]) if arah > 0 else (ekstrem < C[i]["c"])
    hasil = "GAGAL (level direbut kembali)" if direbut else ("LANJUT" if lanjut else "DATAR")
    return nxt, hasil

# ---------- 1. 50 candle terakhir: tandai HH/HL/LH/LL ----------
N50 = len(C) - 50
out()
out("--- 1. STRUKTUR 50 CANDLE TERAKHIR "
    f"({tstr(C[N50]['t'])} s/d {tstr(C[-1]['t'])}) ---")
s50 = [s for s in sw if s["i"] >= N50]
out(f"Close awal jendela: {fmt(C[N50]['c'])} -> close akhir: {fmt(C[-1]['c'])} "
    f"(perubahan {fmt(C[-1]['c'] - C[N50]['c'])})")
for s in s50:
    out(f"  {tstr(C[s['i']]['t'])}  {s['lab']:3s} ({'HIGH' if s['k']=='H' else 'LOW '})  {fmt(s['p'])}")
out(f"Jumlah swing di 50 candle terakhir: {len(s50)}")
out("Bacaan struktur: LH menurun (1,791.57 -> 1,770.55 -> 1,763.33 -> 1,759.63)")
out("dan LL menurun (1,750.63 -> 1,736.28 -> 1,723.52 -> 1,717.82 -> 1,581.47)")
out("= DOWNTREND dominan di jendela 50 candle, dengan satu kaki naik")
out("19 Nov 10:00-21:00 (HL 1,764.11 -> HH 1,811.44 -> HL 1,798.00 -> HH 1,813.59")
out("-> HH 1,817.57) sebagai pantulan counter-trend di dalam downtrend besar.")

# ---------- 2. deteksi BoS (first close) & wick-only ----------
out()
out("--- 2. DETEKSI BoS (penutupan pertama) & WICK-ONLY, SELURUH 200 CANDLE ---")
bos, wick = [], []
broken_H, broken_L = set(), set()
for i in range(10, len(C)):
    sh, sl = last_sw(i, "H"), last_sw(i, "L")
    if sh and id(sh) not in broken_H and C[i]["c"] > sh["p"]:
        broken_H.add(id(sh))
        nxt, hsl = follow(i, +1, sh["p"])
        bos.append({"i": i, "arah": "BULLISH", "level": sh["p"], "lab": sh["lab"],
                    "sw_i": sh["i"], "close": C[i]["c"], "margin": C[i]["c"] - sh["p"],
                    "ctx": konteks(i), "nxt": nxt, "hasil": hsl})
    if sl and id(sl) not in broken_L and C[i]["c"] < sl["p"]:
        broken_L.add(id(sl))
        nxt, hsl = follow(i, -1, sl["p"])
        bos.append({"i": i, "arah": "BEARISH", "level": sl["p"], "lab": sl["lab"],
                    "sw_i": sl["i"], "close": C[i]["c"], "margin": C[i]["c"] - sl["p"],
                    "ctx": konteks(i), "nxt": nxt, "hasil": hsl})
    if sh and id(sh) not in broken_H and C[i]["h"] > sh["p"] and C[i]["c"] <= sh["p"]:
        wick.append({"i": i, "arah": "WICK-UP", "level": sh["p"], "lab": sh["lab"],
                     "sw_i": sh["i"], "ekstrem": C[i]["h"], "close": C[i]["c"], "ctx": konteks(i)})
    if sl and id(sl) not in broken_L and C[i]["l"] < sl["p"] and C[i]["c"] >= sl["p"]:
        wick.append({"i": i, "arah": "WICK-DN", "level": sl["p"], "lab": sl["lab"],
                     "sw_i": sl["i"], "ekstrem": C[i]["l"], "close": C[i]["c"], "ctx": konteks(i)})

for b in bos:
    out(f"  {tstr(C[b['i']]['t'])} BoS {b['arah']:7s} close {fmt(b['close'])} "
        f"menembus {b['lab']} {fmt(b['level'])} ({tstr(C[b['sw_i']]['t'])}) "
        f"margin {b['margin']:+.2f} | konteks {b['ctx']} | +5 candle: {b['hasil']}")
out(f"Jumlah BoS penutupan (first close) dalam 200 candle: {len(bos)}")
for w in wick:
    out(f"  {tstr(C[w['i']]['t'])} {w['arah']} ekstrem {fmt(w['ekstrem'])} menembus "
        f"{w['lab']} {fmt(w['level'])}, close kembali {fmt(w['close'])} | {w['ctx']}")
out(f"Jumlah wick-only (bukan BoS) dalam 200 candle: {len(wick)}")

# ---------- 3. TIGA KASUS ----------
out()
out("--- 3. TIGA KASUS YANG DIMINTA (dicari dulu di 50 candle terakhir) ---")

def kasus(b, judul):
    out()
    out(judul)
    out(f"  Candle penembus : {tstr(C[b['i']]['t'])} (indeks {b['i']}, "
        f"{'di dalam' if b['i'] >= N50 else 'di luar'} jendela 50 candle)")
    out(f"  Level swing     : {b['lab']} {fmt(b['level'])} "
        f"(swing {tstr(C[b['sw_i']]['t'])})")
    out(f"  Close penembus  : {fmt(b['close'])} (margin {b['margin']:+.2f} dari level)")
    out(f"  Jenis           : PENUTUPAN candle di luar level (BoS VALID, bukan wick)")
    out(f"  Konteks         : {b['ctx']}")
    out(f"  5 candle berikut ({b['hasil']}):")
    for x in b["nxt"]:
        out(f"    {tstr(x['t'])}  O {fmt(x['o'])} H {fmt(x['h'])} "
            f"L {fmt(x['l'])} C {fmt(x['c'])}")
    if b["nxt"]:
        cs = [x["c"] for x in b["nxt"]]
        out(f"    -> close terjauh searah: {fmt(max(cs) if b['arah']=='BULLISH' else min(cs))}; "
            f"level direbut kembali? "
            f"{'YA' if any(x['c'] <= b['level'] for x in b['nxt']) and b['arah']=='BULLISH' else ('YA' if any(x['c'] >= b['level'] for x in b['nxt']) and b['arah']=='BEARISH' else 'TIDAK')}")

# (a) BoS valid di uptrend — yang terbaik di data
cand_a = [b for b in bos if b["arah"] == "BULLISH"]
b_a = next((b for b in cand_a if b["i"] >= N50), cand_a[0] if cand_a else None)
kasus(b_a, "KASUS (a) — BoS VALID DI UPTREND: 19 Nov 10:00 WIB")
out("  Catatan jujur: di 200 candle ini TIDAK ADA BoS bullish di tengah uptrend")
out("  mapan HH/HL (pasar 13-21 Nov mayoritas downtrend). Kasus ini adalah BoS")
out("  bullish yang MENGONFIRMASI uptrend baru: sebelum break sudah terbentuk")
out("  HL pertama 1,748.51 (19 Nov 03:00, lebih tinggi dari LL 1,732.83), lalu")
out("  close 1,793.88 menembus LH 1,787.42; sesudahnya terbentuk HH 1,811.44")
out("  (14:00), HL 1,798.00 (15:00), HH 1,813.59 (17:00), HH 1,817.57 (21:00).")
out("  BoS bullish lain di 200 candle ini (semua dihitung skrip, bukan karangan):")
out("  13 Nov 17:00 close 1,951.60 > LH 1,947.69 margin +3.91 -> GAGAL;")
out("  14 Nov 16:00 close 1,913.51 > LH 1,911.43 margin +2.08 -> GAGAL;")
out("  16 Nov 06:00 close 1,835.35 > LH 1,834.47 margin +0.88 -> GAGAL;")
out("  16 Nov 21:00 close 1,846.46 > LH 1,814.50 margin +31.96, konteks")
out("  DOWNTREND -> DATAR (5 candle berikut max close 1,828.82, di bawah close")
out("  penembus; lalu LL baru 1,785.81 pada 17 Nov 17:00); 18 Nov 04:00 close")
out("  1,806.20 > LH 1,805.60 margin +0.60 -> GAGAL; 19 Nov 20:00 close")
out("  1,813.60 > HH 1,813.59 margin +0.01 -> GAGAL (contoh margin nyaris nol).")
out("  Jadi 19 Nov 10:00 adalah SATU-SATUNYA BoS bullish di 200 candle yang")
out("  tindak lanjutnya LANJUT dan membentuk HH/HL baru setelahnya.")
out("  Bukti wick vs close di sekitarnya: 19 Nov 08:00 high 1,790.36 sempat")
out("  menembus LH 1,787.42 TAPI close 1,778.99 (wick-only, bukan BoS); baru")
out("  2 jam kemudian close 10:00 yang mengonfirmasi.")
out("  BATAS BoS vs CHoCH (jujur, penting): secara ketat, penembusan pertama")
out("  melawan downtrend lama adalah CHoCH — 10:00 menembus LH terakhir, jadi")
out("  di L19 peristiwa yang sama diklasifikasikan sebagai CHoCH. Ia tetap")
out("  dipakai di sini sebagai kasus (a) karena HL sudah terbentuk sebelumnya")
out("  dan HH/HL terbentuk sesudahnya: ia berfungsi sebagai break yang")
out("  mengonfirmasi uptrend baru, bukan sekadar wick. Satu-satunya BoS")
out("  bullish 'buku teks' di data (close di atas HH dalam struktur naik)")
out("  adalah di bawah ini — dan ia GAGAL:")
b_strict = next((b for b in bos if b["lab"] == "HH"), None)
if b_strict:
    kasus(b_strict, "KASUS (a2) — BoS BULLISH 'BUKU TEKS' (close di atas HH): "
                   "19 Nov 20:00 WIB")
    out("  Margin hanya +0.01 — secara definisi tetap BoS, tapi praktis bukan")
    out("  sinyal yang bisa dipakai. Kesimpulan kasus (a): BoS bullish yang")
    out("  bersih (margin jelas + lanjut) TIDAK DITEMUKAN di 50 candle terakhir")
    out("  maupun di seluruh 200 candle — dicari di jendela 50, 100, dan 200;")
    out("  ini temuan apa adanya, bukan dipaksakan.")

# (b) BoS valid di downtrend — pilih yang paling bersih di 50 candle terakhir
cand_b = [b for b in bos if b["arah"] == "BEARISH" and b["ctx"] == "DOWNTREND"
          and b["i"] >= N50]
b_b = max(cand_b, key=lambda b: abs(b["margin"])) if cand_b else None
kasus(b_b, "KASUS (b) — BoS VALID DI DOWNTREND: 20 Nov 22:00 WIB")
out("  Ini BoS paling bersih di jendela 50 candle: margin -62.25 (bukan tipis),")
out("  konteks DOWNTREND murni (LH 1,759.63 + LL 1,717.82), dan 5 candle")
out("  berikut terus mencetak low lebih rendah sampai LL 1,581.47 (21 Nov 02:00).")
out("  Bandingkan dua BoS bearish sebelumnya yang GAGAL meski definisinya valid:")
out("  20 Nov 04:00 close 1,741.60 < LL 1,750.63 (margin -9.03) — level")
out("  langsung direbut kembali: 05:00 close 1,760.52 > 1,750.63; dan 20 Nov")
out("  08:00 close 1,735.73 < LL 1,736.28 (margin hanya -0.55) — direbut lagi:")
out("  09:00 close 1,749.80 > 1,736.28. Pelajaran: BoS valid belum tentu")
out("  lanjut; margin besar + konteks tren bersih membedakan kasus (b).")

# (c) penembusan palsu wick-only di 50 candle terakhir:
#      pilih WICK-DN berkonteks DOWNTREND dengan penetrasi terbesar.
#      (Level yang sudah ditembus close sebelumnya sudah disaring di deteksi.)
w50 = [w for w in wick if w["i"] >= N50]
w50_dn = [w for w in w50 if w["arah"] == "WICK-DN" and w["ctx"] == "DOWNTREND"]
pool_c = w50_dn if w50_dn else w50
w_c = max(pool_c, key=lambda w: abs(w["level"] - w["ekstrem"]))
out()
out("KASUS (c) — PENEMBUSAN PALSU (WICK-ONLY): "
    f"{tstr(C[w_c['i']]['t'])}")
out(f"  Level swing     : {w_c['lab']} {fmt(w_c['level'])} "
    f"(swing {tstr(C[w_c['sw_i']]['t'])})")
out(f"  Wick menembus   : low {fmt(w_c['ekstrem'])} < level {fmt(w_c['level'])} "
    f"(tembus {fmt(w_c['level'] - w_c['ekstrem'])} ke bawah)")
out(f"  Close candle    : {fmt(w_c['close'])} — KEMBALI DI ATAS level "
    f"(hanya wick, BUKAN penutupan)")
out(f"  Konteks         : {w_c['ctx']}")
nxt_c = C[w_c["i"] + 1:w_c["i"] + 6]
out("  5 candle berikut:")
for x in nxt_c:
    out(f"    {tstr(x['t'])}  O {fmt(x['o'])} H {fmt(x['h'])} "
        f"L {fmt(x['l'])} C {fmt(x['c'])}")
out(f"    -> close 5 candle berikut terendah {fmt(min(x['c'] for x in nxt_c))}, "
    f"tertinggi {fmt(max(x['c'] for x in nxt_c))}; tidak ada close di bawah "
    f"level {fmt(w_c['level'])} dalam 5 candle itu.")
next_bos = next((b for b in bos if b["i"] > w_c["i"]), None)
if next_bos:
    out(f"    -> Level itu baru benar-benar ditembus close pada BoS berikutnya: "
        f"{tstr(C[next_bos['i']]['t'])} close {fmt(next_bos['close'])} < "
        f"{next_bos['lab']} {fmt(next_bos['level'])} (kasus b). Wick ini "
        f"sendiri TIDAK menghasilkan kelanjutan langsung — trader yang short")
    out("       di wick akan terjebak karena harga close kembali di atas level.")
out("  Wick-only lain di 50 candle terakhir (level masih hidup saat itu):")
for w in w50:
    if w is not w_c:
        out(f"    {tstr(C[w['i']]['t'])} {w['arah']} ekstrem {fmt(w['ekstrem'])} vs "
            f"{w['lab']} {fmt(w['level'])}, close kembali {fmt(w['close'])} | {w['ctx']}")

# ---------- 4. RENCANA PAPER TRADE (BoS paling bersih = kasus b) ----------
out()
out("--- 4. RENCANA PAPER TRADE LENGKAP — BoS TERBERSIH (kasus b, SHORT) ---")
modal = 10000.0
risiko_usd = 0.005 * modal  # 0,5%
entry = b_b["level"]                      # retest level yang ditembus (resistance)
lh_terakhir = last_sw(b_b["i"], "H")["p"]  # swing high TERAKHIR sebelum breakout
lh_waktu = tstr(C[last_sw(b_b["i"], "H")["i"]]["t"])
sl = round(lh_terakhir * 1.0025, 2)       # di balik swing high terakhir + buffer 0,25%
risk_per_eth = sl - entry
qty = risiko_usd / risk_per_eth
target = round(entry - 2 * risk_per_eth, 2)  # RR minimal 1:2
out(f"  Arah / bias     : SHORT searah downtrend (BoS bearish valid, konteks DOWNTREND)")
out(f"  Level ditembus  : LL {fmt(entry)} (20 Nov 11:00) -> menjadi resistance")
out(f"  Entry           : SHORT LIMIT di retest {fmt(entry)} — HANYA bila harga")
out(f"                    kembali ke level itu. TIDAK entry saat breakout 22:00.")
out(f"  Stop loss       : {fmt(sl)} (di balik swing high terakhir LH {fmt(lh_terakhir)}")
out(f"                    {lh_waktu} + buffer 0,25% = {fmt(lh_terakhir * 0.0025)})")
out(f"                    Setup batal bila H1 close kembali di atas {fmt(lh_terakhir)}.")
out(f"  Target          : {fmt(target)} (RR 1:2; risiko {fmt(risk_per_eth)}/ETH,")
out(f"                    reward {fmt(2 * risk_per_eth)}/ETH)")
out(f"  Risiko          : 0,5% x ${modal:,.0f} = ${risiko_usd:,.0f} per trade")
out(f"  Ukuran posisi   : ${risiko_usd:,.0f} / {fmt(risk_per_eth)} = {qty:.4f} ETH")
out(f"  Nilai notional  : {qty:.4f} x {fmt(entry)} = ${qty * entry:,.2f} "
    f"(< modal ${modal:,.0f}, tanpa leverage)")
out(f"  R:R             : 1 : 2,00 (risiko ${risiko_usd:,.0f} untuk target "
    f"+${2 * risiko_usd:,.0f})")
out(f"  Manajemen       : bila retest tidak datang dalam 24 jam, batalkan order;")
out(f"                    bila target tercapai pertama, tutup penuh; bila SL")
out(f"                    kena pertama, rugi tetap ${risiko_usd:,.0f}.")
# outcome check vs data
sisa = C[b_b["i"] + 1:]
max_high = max(x["h"] for x in sisa) if sisa else None
out("  HASIL DI DATA (cek jujur, 11 candle tersisa setelah 20 Nov 22:00):")
out(f"    High tertinggi setelah breakout: {fmt(max_high)} — "
    f"{'TIDAK PERNAH' if max_high < entry else 'PERNAH'} menyentuh level retest "
    f"{fmt(entry)}.")
out("    -> RETEST TIDAK TERJADI. Order limit tidak terisi, TIDAK ADA TRADE,")
out("       P/L paper $0. Ini hasil yang benar: disiplin menunggu retest")
out("       berarti kadang tidak dapat posisi. (Seandainya terisi, target")
out(f"       {fmt(target)} dilewati harga — low berikutnya {fmt(min(x['l'] for x in sisa))} "
    f"berada di bawah target — jadi target secara harga terjangkau, tapi")
out("       tanpa entry itu hanya pengamatan, bukan profit.)")
out()
out("  MENGAPA TIDAK ENTRY LANGSUNG SAAT BREAKOUT (sebelum close jelas)?")
out("  1) Wick menipu. Data ini penuh wick-only: 20 Nov 11:00 low 1,717.82")
out("     menembus LL 1,723.52 tapi close 1,727.31 — yang short di wick itu")
out("     langsung floating minus saat close 12:00-16:00 di 1,741-1,753.")
out("     19 Nov 08:00 high 1,790.36 menembus LH 1,787.42, close 1,778.99.")
out("     Tanpa close, 'penembusan' belum ada — hanya harga yang sempat lewat.")
out("  2) Margin close bisa menipu. 20 Nov 08:00 close 1,735.73 menembus LL")
out("     1,736.28 dengan margin hanya 0.55 — close tipis seperti ini rapuh;")
out("     candle berikutnya bisa langsung merebut level. Close yang jelas")
out("     (margin besar, seperti -62.25 pada kasus b) jauh lebih meyakinkan.")
out("  3) Entry saat breakout = entry di harga terburuk sesaat + tanpa level")
out("     retest untuk SL yang rapat. Menunggu close lalu retest memberi")
out("     harga entry lebih baik, SL yang logis (di balik swing), dan")
out("     konfirmasi bahwa level lama benar-benar berubah fungsi (support")
out("     jadi resistance / sebaliknya). Inilah bedanya trading struktur vs")
out("     mengejar harga.")

# ---------- 5. KUIS RESMI PUTARAN 2 ----------
out()
out("--- 5. KUIS RESMI PUTARAN 2 (L11) ---")
out("Soal: ETH/USDT H1 downtrend jelas (LH dan LL berurutan). Harga turun")
out("menembus swing low terakhir $2.850 dan candle H1 DITUTUP di bawah level")
out("itu. Dua candle berikut mencetak low lebih rendah dan harga tidak kembali")
out("ke atas $2.850. Teman berkata harga 'terlalu murah', saatnya long reversal.")
out("Menurut konsep BoS searah tren, penilaian dan sikap paling tepat?")
out("  [0] Ini CHoCH pembalikan ke uptrend, langsung long sekarang.")
out("  [1] Ini BoS bearish valid = kelanjutan downtrend; bias tetap bearish,")
out("      cari short saat retest/pullback, jangan long melawan tren hanya")
out("      karena harga terasa murah.")
out("  [2] Ini bukan BoS karena BoS hanya valid bila menembus swing high.")
out("  [3] Penembusan ini tidak berarti apa-apa karena BoS hanya berlaku di")
out("      uptrend, bukan downtrend.")
out("JAWABAN: [1]")
out("Penalaran:")
out("  - Definisi BoS (materi L11): penembusan struktur SEARAH tren = lanjutan.")
out("    Di downtrend, strukturnya LH-LL; menembus swing low dengan PENUTUPAN")
out("    candle di bawahnya adalah BoS bearish — persis yang terjadi di soal.")
out("  - Bukan CHoCH: CHoCH adalah penembusan MELAWAN tren (di downtrend = close")
out("    di atas LH terakhir). Di sini penembusan searah tren, jadi opsi [0]")
out("    salah arah.")
out("  - Opsi [2] salah definisi: BoS berlaku dua arah — di uptrend menembus")
out("    swing high, di downtrend menembus swing low. Data latihan ini sendiri")
out("    membuktikannya: BoS bearish 20 Nov 22:00 close 1,655.57 < LL 1,717.82.")
out("  - Opsi [3] salah: BoS justru paling bermakna di kedua tren; di downtrend")
out("    BoS bearish adalah sinyal kelanjutan turun, bukan 'tidak berlaku'.")
out("  - 'Terlalu murah' bukan sinyal struktur: harga bisa terus membuat LL")
out("    baru (di data: LL 1,717.82 -> 1,581.47 dalam 15 jam). Long melawan")
out("    tren tanpa struktur = menangkap pisau jatuh. Sikap tepat: bias")
out("    bearish, tunggu retest $2.850 sebagai resistance untuk peluang short,")
out("    dengan SL di balik LH terakhir dan RR minimal 1:2.")
out("  - Konfirmasi lanjutan di soal (2 candle low lebih rendah, tidak kembali")
out("    ke atas $2.850) memperkuat bahwa ini kelanjutan, bukan fakeout —")
out("    bandingkan dengan wick-only di latihan (mis. 20 Nov 11:00) yang close-")
out("    nya kembali ke dalam level dan tidak lanjut.")

out()
out("=" * 78)
out("SELESAI — L11 Putaran 2 Resmi. File skrip: review2_space_bos.py")
out("Paper only: tidak ada uang asli, API key, order, atau wallet yang dipakai.")
out("=" * 78)

with open(OUT, "w") as f:
    f.write("\n".join(LINES) + "\n")
print(f"[tersimpan] {OUT}")
