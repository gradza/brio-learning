# -*- coding: utf-8 -*-
"""
Trading Kripto — L11 BoS (Break of Structure), PUTARAN 3 RESMI (server Space)
Tanggal: 2026-11-21 | Lesson id 11 | review server putaran 3 (reviewId 42)
Data: data/ethusdt_1h.json — klines publik Binance, ETH/USDT H1, 200 candle
      13 Nov 03:00 WIB s/d 21 Nov 10:00 WIB. PAPER TRADING — tanpa uang asli,
      tanpa API key, tanpa order, tanpa wallet. Skrip ini hanya membaca data
      dan menghitung; tidak memanggil aksi Space apa pun (koordinator yang
      menandai Space).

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
- Arah tren (konteks saat penembusan): UPTREND bila swing high terakhir = HH
  DAN swing low terakhir = HL; DOWNTREND bila swing high terakhir = LH DAN
  swing low terakhir = LL; selain itu TRANSISI/CAMPURAN.
- BoS VALID: candle H1 DITUTUP (close) di luar level swing terakhir yang
  relevan (close > swing high terakhir = BoS bullish; close < swing low
  terakhir = BoS bearish). Satu level yang sudah ditembus close hanya
  dihitung SEKALI (penembusan pertama); close-close berikutnya di luar level
  yang sama adalah lanjutan, bukan BoS baru. Margin penembusan
  (close - level) selalu dicantumkan.
- BoS "searah tren": BoS bullish saat konteks UPTREND, atau BoS bearish saat
  konteks DOWNTREND. BoS berlawanan arah tren = CHoCH (perubahan karakter),
  bukan sinyal kelanjutan tren.
- Penembusan PALSU (wick-only): high menembus swing high / low menembus
  swing low, TETAPI close kembali ke dalam (close <= level / >= level).
  Wick saja BUKAN BoS dan BUKAN CHoCH.
- Tindak lanjut (follow-through): 5 candle H1 setelah candle penembus.
  LANJUT bila close terjauh searah penembusan melampaui close candle
  penembus secara bermakna DAN tidak ada close yang kembali merebut level;
  SIDEWAYS bila harga bergerak datar di sekitar level tanpa kelanjutan jelas;
  GAGAL bila ada close yang kembali ke sisi dalam level yang ditembus.
- Retest: setelah BoS, harga kembali menyentuh level yang ditembus. Entry
  paper HANYA pada retest, tidak pernah saat breakout berjalan.
"""
import json, os
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "ethusdt_1h.json")
OUT = os.path.join(BASE, "review3_space_hasil.txt")
W = 2            # jendela pivot swing
WIN = 40         # jendela analisis utama (candle terakhir)
PAPER_CAPITAL = 10_000.0   # USDT, modal paper trading simulasi
RISK_PCT = 0.005           # risiko simulasi 0,5% per trade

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
      "h": float(c[2]), "l": float(c[3]), "c": float(c[4])} for c in raw]
N = len(C)
out("=" * 78)
out("L11 BoS — PUTARAN 3 RESMI (reviewId 42) | ETH/USDT H1 | 2026-11-21")
out(f"Data: ethusdt_1h.json (klines publik Binance), {N} candle, "
    f"{tstr(C[0]['t'])} s/d {tstr(C[-1]['t'])}")
out(f"Harga terakhir: {fmt(C[-1]['c'])} USDT | PAPER ONLY — tanpa uang asli")
out(f"Jendela utama: {WIN} candle terakhir "
    f"({tstr(C[N - WIN]['t'])} s/d {tstr(C[-1]['t'])})")
out("=" * 78)

# ---------- swing pivot W=2, label berurutan ----------
swings = []  # dict: idx, kind 'H'/'L', price, label
last_h = last_l = None
for i in range(W, N - W):
    if C[i]["h"] > max(C[j]["h"] for j in range(i - W, i)) and \
       C[i]["h"] >= max(C[j]["h"] for j in range(i + 1, i + W + 1)):
        label = "HH" if (last_h is None or C[i]["h"] > last_h) else "LH"
        swings.append({"i": i, "kind": "H", "p": C[i]["h"], "label": label})
        last_h = C[i]["h"]
    if C[i]["l"] < min(C[j]["l"] for j in range(i - W, i)) and \
       C[i]["l"] <= min(C[j]["l"] for j in range(i + 1, i + W + 1)):
        label = "LL" if (last_l is None or C[i]["l"] < last_l) else "HL"
        swings.append({"i": i, "kind": "L", "p": C[i]["l"], "label": label})
        last_l = C[i]["l"]
swings.sort(key=lambda s: s["i"])

def context_at(idx):
    """Konteks tren tepat sebelum candle idx: label swing high/low terakhir."""
    ph = pl = None
    for s in swings:
        if s["i"] >= idx:
            break
        if s["kind"] == "H":
            ph = s
        else:
            pl = s
    if ph and pl:
        if ph["label"] == "HH" and pl["label"] == "HL":
            return "UPTREND", ph, pl
        if ph["label"] == "LH" and pl["label"] == "LL":
            return "DOWNTREND", ph, pl
    return "TRANSISI/CAMPURAN", ph, pl

# ---------- 1) Swing + arah tren dalam 40 candle terakhir ----------
out("")
out("1) SWING (HH/HL/LH/LL) DALAM 40 CANDLE TERAKHIR")
win_swings = [s for s in swings if s["i"] >= N - WIN]
for s in win_swings:
    out(f"  {tstr(C[s['i']]['t'])}  {s['label']} "
        f"({'HIGH' if s['kind'] == 'H' else 'LOW'})  {fmt(s['p'])}")
ctx, ph, pl = context_at(N)
out(f"Arah tren di akhir jendela: {ctx} "
    f"(swing high terakhir {ph['label']} {fmt(ph['p'])} @ {tstr(C[ph['i']]['t'])}; "
    f"swing low terakhir {pl['label']} {fmt(pl['p'])} @ {tstr(C[pl['i']]['t'])})")
out(f"Harga: {fmt(C[N - WIN]['c'])} -> {fmt(C[-1]['c'])} "
    f"({(C[-1]['c'] / C[N - WIN]['c'] - 1) * 100:+.2f}% dalam 40 candle)")

# ---------- deteksi BoS (close) & wick-only ----------
def detect(start_idx):
    """Kembalikan (bos_list, wick_list) untuk candle mulai start_idx.
    BoS dihitung dari swing terakhir SEBELUM candle penembus; satu level
    hanya dihitung sekali (penembusan pertama)."""
    bos, wicks = [], []
    broken_h, broken_l = set(), set()
    for i in range(start_idx, N):
        # swing terakhir sebelum candle i
        sh = sl = None
        for s in swings:
            if s["i"] >= i:
                break
            if s["kind"] == "H":
                sh = s
            else:
                sl = s
        if sh is None or sl is None:
            continue
        ctx_i, _, _ = context_at(i)
        c, h, l = C[i]["c"], C[i]["h"], C[i]["l"]
        if c > sh["p"] and sh["i"] not in broken_h:
            broken_h.add(sh["i"])
            bos.append({"i": i, "dir": "BULLISH", "level": sh["p"],
                        "swing": sh, "ctx": ctx_i, "close": c,
                        "margin": c - sh["p"]})
        elif c < sl["p"] and sl["i"] not in broken_l:
            broken_l.add(sl["i"])
            bos.append({"i": i, "dir": "BEARISH", "level": sl["p"],
                        "swing": sl, "ctx": ctx_i, "close": c,
                        "margin": sl["p"] - c})
        # wick-only: wick menembus, close kembali ke dalam
        if h > sh["p"] and c <= sh["p"]:
            wicks.append({"i": i, "dir": "BULLISH-wick", "level": sh["p"],
                          "swing": sh, "wick": h, "close": c})
        if l < sl["p"] and c >= sl["p"]:
            wicks.append({"i": i, "dir": "BEARISH-wick", "level": sl["p"],
                          "swing": sl, "wick": l, "close": c})
    return bos, wicks

def follow_up(b):
    """5 candle setelah candle penembus: LANJUT / SIDEWAYS / GAGAL."""
    i = b["i"]
    nxt = C[i + 1:i + 6]
    if len(nxt) < 5:
        return "DATA KURANG (<5 candle setelah penembusan)", nxt, None
    lvl, brk_close = b["level"], b["close"]
    if b["dir"] == "BULLISH":
        reclaimed = any(x["c"] <= lvl for x in nxt)
        furthest = max(x["c"] for x in nxt)
        verdict = "GAGAL" if reclaimed else \
            ("LANJUT" if furthest > brk_close else "SIDEWAYS")
    else:
        reclaimed = any(x["c"] >= lvl for x in nxt)
        furthest = min(x["c"] for x in nxt)
        verdict = "GAGAL" if reclaimed else \
            ("LANJUT" if furthest < brk_close else "SIDEWAYS")
    return verdict, nxt, furthest

def show_bos(b, tag=""):
    v, nxt, fur = follow_up(b)
    out(f"  {tstr(C[b['i']]['t'])}  BoS {b['dir']} menembus "
        f"{b['swing']['label']} {fmt(b['level'])} "
        f"({tstr(C[b['swing']['i']]['t'])}) | close penembus {fmt(b['close'])} "
        f"(margin {fmt(b['margin'])} = {b['margin'] / b['level'] * 100:.2f}%) "
        f"| konteks: {b['ctx']}{tag}")
    for k, x in enumerate(nxt, 1):
        out(f"      +{k} {tstr(x['t'])}: close {fmt(x['c'])}")
    if fur is not None:
        out(f"      Tindak lanjut 5 candle: {v} "
            f"(close terjauh searah: {fmt(fur)})")
    else:
        out(f"      Tindak lanjut 5 candle: {v}")
    return v

bos40, wick40 = detect(N - WIN)
out("")
out("2) BoS VALID DALAM 40 CANDLE TERAKHIR (penutupan, bukan wick)")
bull_up = [b for b in bos40 if b["dir"] == "BULLISH" and b["ctx"] == "UPTREND"]
bear_down = [b for b in bos40 if b["dir"] == "BEARISH" and b["ctx"] == "DOWNTREND"]
for b in bos40:
    searah = (b["dir"] == "BULLISH" and b["ctx"] == "UPTREND") or \
             (b["dir"] == "BEARISH" and b["ctx"] == "DOWNTREND")
    show_bos(b, tag="  <-- SEARAH TREN" if searah else "  <-- CHoCH (lawan tren)")
out(f"Jumlah BoS dalam 40 candle: {len(bos40)} "
    f"(bullish searah uptrend: {len(bull_up)}, bearish searah downtrend: {len(bear_down)})")

# ---------- perlebar jendela bila kasus tidak ditemukan ----------
extra = {}
if not bull_up or not bear_down:
    out("")
    out("CATATAN: tidak semua kasus ada dalam 40 candle — jendela diperlebar "
        "ke seluruh 200 candle (data yang sama, apa adanya, tidak dipaksakan).")
    bos_all, _ = detect(W + 2)
    if not bull_up:
        extra["bull_up"] = [b for b in bos_all
                            if b["dir"] == "BULLISH" and b["ctx"] == "UPTREND"]
        out("  BoS bullish searah UPTREND (seluruh data):")
        if extra["bull_up"]:
            for b in extra["bull_up"][-3:]:
                show_bos(b)
        else:
            out("  TIDAK DITEMUKAN — dalam seluruh 200 candle tidak ada satu pun")
            out("  close H1 yang menembus swing high saat konteks UPTREND (HH/HL).")
            out("  ETH minggu ini dominan turun (2.016,63 -> 1.609,23); reli-reli")
            out("  di dalam data hanya wick atau gagal menutup di atas swing high.")
            out("  Kasus 'BoS bullish searah uptrend' TIDAK BISA dipenuhi dari data")
            out("  ini — dilaporkan apa adanya, tidak dipaksakan.")
    if not bear_down:
        extra["bear_down"] = [b for b in bos_all
                              if b["dir"] == "BEARISH" and b["ctx"] == "DOWNTREND"]
        out("  BoS bearish searah DOWNTREND (seluruh data):")
        if extra["bear_down"]:
            for b in extra["bear_down"][-3:]:
                show_bos(b)
        else:
            out("  TIDAK DITEMUKAN dalam seluruh 200 candle.")

out("")
out("3) PENEMBUSAN WICK SAJA — BUKAN BoS (40 candle terakhir)")
for w in wick40:
    out(f"  {tstr(C[w['i']]['t'])}  wick "
        f"{'high ' + fmt(w['wick']) if w['dir'].startswith('BULLISH') else 'low ' + fmt(w['wick'])} "
        f"menembus {w['swing']['label']} {fmt(w['level'])}, "
        f"close kembali {fmt(w['close'])} (di dalam level)")
out(f"Jumlah wick-only dalam 40 candle: {len(wick40)}")

# ---------- 4) Rencana paper trade: BoS terbaik ----------
out("")
out("4) RENCANA PAPER TRADE — SATU BoS TERBAIK (lanjutan saja, retest)")
# Pilih: BoS searah tren dengan tindak lanjut LANJUT dan margin terbesar
# relatif; utamakan yang ada di 40 candle terakhir.
cands = bear_down + bull_up
best = None
if cands:
    scored = []
    for b in cands:
        v, _, _ = follow_up(b)
        score = (1 if v == "LANJUT" else 0, b["margin"] / b["level"])
        scored.append((score, b, v))
    scored.sort(key=lambda x: x[0], reverse=True)
    best = scored[0][1]
    best_verdict = scored[0][2]
    out(f"BoS terpilih: {best['dir']} @ {tstr(C[best['i']]['t'])}, "
        f"level {fmt(best['level'])}, close penembus {fmt(best['close'])}, "
        f"tindak lanjut: {best_verdict}")
    # HL/LH terdekat sebagai acuan stop-loss
    near = [s for s in swings if s["i"] < best["i"]]
    if best["dir"] == "BEARISH":
        # short lanjutan: entry retest level (kini resistance), SL di atas LH terdekat
        lh = [s for s in near if s["kind"] == "H"][-1]
        entry, sl = best["level"], lh["p"]
        risk = sl - entry
        target = entry - 2 * risk
        side = "SHORT (lanjutan downtrend)"
        sl_note = f"LH terdekat {lh['label']} {fmt(lh['p'])} @ {tstr(C[lh['i']]['t'])}"
    else:
        hl = [s for s in near if s["kind"] == "L"][-1]
        entry, sl = best["level"], hl["p"]
        risk = entry - sl
        target = entry + 2 * risk
        side = "LONG (lanjutan uptrend)"
        sl_note = f"HL terdekat {hl['label']} {fmt(hl['p'])} @ {tstr(C[hl['i']]['t'])}"
    risk_usd = PAPER_CAPITAL * RISK_PCT
    size_eth = risk_usd / risk if risk > 0 else 0
    out(f"  Arah: {side}")
    out(f"  Entry: retest level BoS {fmt(entry)} (BUKAN saat breakout berjalan; "
        f"entry hanya bila harga kembali menyentuh level dan menolaknya)")
    out(f"  Stop-loss: {fmt(sl)} — {sl_note}")
    out(f"  Target: {fmt(target)} (rasio risk:reward 1:2; "
        f"risiko {fmt(risk)} / reward {fmt(abs(target - entry))} per ETH)")
    out(f"  Modal paper: {fmt(PAPER_CAPITAL)} USDT | risiko simulasi "
        f"{RISK_PCT * 100:.1f}% = {fmt(risk_usd)} USDT")
    out(f"  Ukuran posisi simulasi: {size_eth:.4f} ETH "
        f"(= {fmt(risk_usd)} / {fmt(risk)}); nilai notional ~{fmt(size_eth * entry)} USDT")
    out(f"  Batal (invalidate): close H1 kembali ke sisi dalam level BoS "
        f"sebelum retest, atau retest tidak terjadi — TIDAK ADA trade, "
        f"tidak ada chase.")
    # Apakah retest benar-benar terjadi setelah BoS?
    retest = [x for x in C[best["i"] + 1:] if
              (x["l"] <= entry <= x["h"])]
    if retest:
        out(f"  Fakta data: retest level {fmt(entry)} TERJADI pada "
            f"{tstr(retest[0]['t'])} (low {fmt(retest[0]['l'])}, "
            f"high {fmt(retest[0]['h'])}, close {fmt(retest[0]['c'])}) — "
            f"rencana ini bisa dieksekusi di paper; hasil retest dicatat apa adanya.")
    else:
        out(f"  Fakta data: retest level {fmt(entry)} BELUM terjadi sampai "
            f"candle terakhir ({tstr(C[-1]['t'])}) — rencana MENUNGGU, bukan trade aktif.")
else:
    out("  TIDAK ADA BoS searah tren dalam jendela — tidak ada rencana trade. "
        "Menunggu struktur baru adalah keputusan yang benar.")

# ---------- 5) Kesimpulan ----------
out("")
out("5) KESIMPULAN")
out("  - BoS layak diikuti bila: (a) penutupan candle MENEMBUS level swing, "
    "bukan hanya wick; (b) searah tren yang sedang berjalan (bullish di "
    "uptrend HH/HL, bearish di downtrend LH/LL); (c) ada tindak lanjut — "
    "5 candle berikutnya melanjutkan, bukan merebut kembali level; "
    "(d) entry di retest level, dengan SL di balik HL/LH terdekat dan "
    "target RR minimal 1:2.")
out("  - Penembusan wick saja HARUS diabaikan: wick yang menembus lalu close "
    "kembali ke dalam level membuktikan penjual/pembeli di level itu masih "
    "kuat; itu bukan BoS, bukan CHoCH, dan bukan sinyal entry — hanya "
    "likuiditas yang diambil. Membuka posisi dari wick = mengejar harga "
    "yang sudah ditolak.")
out("  - Penembusan BERLAWANAN arah tren bukan BoS kelanjutan, melainkan "
    "CHoCH: tanda potensi pembalikan. Jangan short/long searah tren lama "
    "di situ; tunggu struktur baru (BoS searah arah baru) atau konfirmasi.")
out("")
out("=" * 78)
out("KUIS RESMI PUTARAN 3 (reviewId 42)")
out("Soal: Downtrend LH/LL. Satu candle naik menembus swing high terakhir dan")
out("DITUTUP di atasnya, lalu candle berikutnya membuat higher high. Trader")
out("menganggap itu BoS searah tren dan langsung membuka short.")
out("JAWABAN: opsi [1]")
out("Penalaran: (1) Yang ditembus adalah swing high terakhir DALAM downtrend —")
out("penembusan ke ATAS melawan arah tren yang sedang berjalan, jadi secara")
out("definisi ini BUKAN BoS searah tren turun. (2) BoS searah tren turun")
out("hanya terjadi bila harga menembus swing LOW (LL) ke bawah. Menembus")
out("swing high ke atas dalam downtrend adalah CHoCH — perubahan karakter")
out("struktur yang menandakan potensi pembalikan, bukan kelanjutan turun.")
out("(3) Candle berikutnya membuat higher high memperkuat bahwa struktur")
out("naik sedang terbentuk, sehingga short di situ melawan struktur baru;")
out("langkah tepat: JANGAN short, tunggu BoS searah naik (penembusan HH")
out("berikutnya) atau konfirmasi struktur baru sebelum mempertimbangkan long.")
out("(4) Opsi [0] salah arah: itu bukan BoS searah tren. Opsi [2] salah")
out("definisi: BoS mensyaratkan PENUTUPAN menembus, bukan wick — dan di sini")
out("pun yang ditembus close adalah swing high, tetap CHoCH, bukan sinyal")
out("short. Opsi [3] salah karena 'pasti berbalik' dan 'langsung long tanpa")
out("konfirmasi' melanggar kaidah: satu CHoCH belum membuktikan pembalikan;")
out("butuh BoS searah naik sebagai konfirmasi sebelum long.")
out("=" * 78)

with open(OUT, "w") as f:
    f.write("\n".join(LINES) + "\n")
out(f"\nHasil disimpan: {OUT}")
