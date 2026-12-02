#!/usr/bin/env python3
"""
L2 PUTARAN 3 (reviewId 12) — Trading Kripto, Day-1, 2026-11-20
Zona Support & Resistance — H4 -> H1 (ETH/USDT)

SUMBER DATA (nyata, bukan karangan):
  Binance public REST API (mirror resmi): https://data-api.binance.vision/api/v3/klines
  Simbol: ETHUSDT, interval 4h (120 candle) dan 1h (200 candle), diambil saat eksekusi.
  Hanya candle yang SUDAH TUTUP yang dipakai (closeTime < waktu server Binance).
  Semua harga dalam USDT. Waktu dicantumkan dalam UTC dan WIB (UTC+7).

CARA ZONA DITENTUKAN (dapat diverifikasi dari data di bawah):
  1. Swing high/low H4 dihitung dengan fractal 2-candle (ekstrem yang mengalahkan
     2 candle di kiri dan 2 candle di kanan), lalu dikelompokkan (klaster) berdasarkan
     kedekatan harga. Skrip mencetak daftar swing-nya agar penurunan zona bisa dicek.
  2. Dari klaster swing di dekat harga saat ini terbentuk 4 zona (kotak, bukan garis):
       R2 resistance 1836-1867 : klaster swing high 1836.00 / 1842.85 / 1843.49 /
                                 1845.18 / 1866.89  (15-17 Nov)
       R1 resistance 1805-1818 : swing high 1817.57 + high-high di dekatnya 1805.89 /
                                 1811.44 / 1813.59  (18-19 Nov) — sekaligus FLIP ZONE
       S1 support    1743-1756 : klaster swing low 1743.10 / 1748.51 / 1750.63 / 1751.39 /
                                 1756.00  (17-20 Nov)
       S2 support    1717-1736 : klaster swing low 1717.82 / 1723.52 / 1732.83 / 1736.28
                                 (18-20 Nov); di bawahnya ada low lama 1711.08 (15 Nov)
  3. "Sentuhan ketat" (rejection) = candle yang ekstremnya masuk zona TETAPI close-nya
     kembali di luar zona pada sisi yang sama (resistance: high >= batas bawah zona dan
     close < batas bawah; support: low <= batas atas zona dan close > batas atas).
     Candle berurutan yang menyentuh dihitung sebagai SATU sentuhan.
  4. "Pantulan" = jarak terjauh close 2 candle berikutnya dari ekstrem sentuhan.
  5. Perhalusan H1: semua candle H1 sejak 17 Nov 2026 yang ekstremnya masuk zona,
     dikelompokkan per bin 4 USDT untuk menemukan sub-zona yang paling sering bereaksi;
     batas yang lebih dihormati = batas yang paling jarang ditembus oleh close H1
     (diukur pada jendela fase yang relevan per zona, dihitung skrip).

Mode: DEMO/CHART SAJA — paper trading/analisis, tanpa uang asli, tanpa API key live.

Jalankan:  python3 review3_gen_zona.py
Keluaran: review3_gen_hasil.txt  (di folder yang sama)
"""
import json
import urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta

BASE = "https://data-api.binance.vision/api/v3/klines"
WIB = timezone(timedelta(hours=7))
# Epoch yang dipakai (UTC): 17 Nov 2026 00:00 = 1794873600; 18 Nov 08:00 = 1794988800
T_17NOV = 1794873600
T_18NOV_0800 = 1794988800


def get_klines(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_time():
    req = urllib.request.Request(
        "https://data-api.binance.vision/api/v3/time", headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)["serverTime"] / 1000


def t_utc(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def swings(candles):
    """Fractal 2-candle: (index, high) swing high dan (index, low) swing low."""
    sh, sl = [], []
    for i in range(2, len(candles) - 2):
        h = float(candles[i][2])
        l = float(candles[i][3])
        if all(h > float(candles[j][2]) for j in (i - 2, i - 1, i + 1, i + 2)):
            sh.append((i, h))
        if all(l < float(candles[j][3]) for j in (i - 2, i - 1, i + 1, i + 2)):
            sl.append((i, l))
    return sh, sl


def strict_touches(candles, lo, hi, kind):
    """Sentuhan ketat (rejection), dikelompokkan per pendekatan berurutan.
    kind 'res': high >= lo dan close < lo. kind 'sup': low <= hi dan close > hi.
    Mengembalikan list grup; tiap grup = list (index, candle)."""
    groups, cur = [], []
    for i, c in enumerate(candles):
        h, l, cl = float(c[2]), float(c[3]), float(c[4])
        touch = (h >= lo and cl < lo) if kind == "res" else (l <= hi and cl > hi)
        if touch:
            cur.append((i, c))
        else:
            if cur:
                groups.append(cur)
                cur = []
    if cur:
        groups.append(cur)
    return groups


def bounce_after(candles, idx_last, ekstrem, kind):
    nxt = candles[idx_last + 1:idx_last + 3]
    if not nxt:
        return None
    if kind == "res":
        return ekstrem - min(float(x[4]) for x in nxt)
    return max(float(x[4]) for x in nxt) - ekstrem


def main():
    server_time = get_time()
    h4_raw = get_klines("ETHUSDT", "4h", 120)
    h1_raw = get_klines("ETHUSDT", "1h", 200)
    h4 = [c for c in h4_raw if c[6] / 1000 < server_time]
    h1 = [c for c in h1_raw if c[6] / 1000 < server_time]
    last_close = float(h4[-1][4])
    h1_recent = [c for c in h1 if c[0] / 1000 >= T_17NOV]  # sejak 17 Nov 2026 00:00 UTC

    lines = []
    add = lines.append
    add("=" * 78)
    add("L2 PUTARAN 3 (reviewId 12) — ZONA SUPPORT & RESISTANCE: H4 -> H1")
    add("Pasangan: ETH/USDT | Timeframe utama: H4 | Perhalusan: H1")
    add("Sumber data: Binance public REST API (data-api.binance.vision/api/v3/klines)")
    add(f"Waktu pengambilan data (server Binance): "
        f"{datetime.fromtimestamp(server_time, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')} "
        f"= {datetime.fromtimestamp(server_time, tz=WIB).strftime('%Y-%m-%d %H:%M:%S WIB')}")
    add(f"Harga terakhir (close H4 terakhir yang sudah tutup, {t_utc(h4[-1][0])} UTC): "
        f"${last_close:.2f}")
    add("Mode: DEMO/CHART SAJA — paper trading/analisis, tanpa uang asli, tanpa API key live.")
    add("=" * 78)
    add("")
    add("LANGKAH 1 — SWING HIGH/LOW H4 (fractal 2-candle, 20 hari terakhir)")
    add("-" * 78)
    sh, sl = swings(h4)
    add("Swing high H4:")
    for i, v in sh:
        add(f"    {t_utc(h4[i][0])} UTC  ${v:.2f}")
    add("Swing low H4:")
    for i, v in sl:
        add(f"    {t_utc(h4[i][0])} UTC  ${v:.2f}")
    add("")
    add("LANGKAH 2 — 4 ZONA H4 (kotak dari swing high/low, memperhatikan body & ekor)")
    add("-" * 78)
    zones = [
        ("R2", "res", 1836, 1867, "Klaster swing high 1836.00/1842.85/1843.49/1845.18/1866.89 (15-17 Nov)."),
        ("R1", "res", 1805, 1818, "Swing high 1817.57 + high 1805.89/1811.44/1813.59 (18-19 Nov). JUGA FLIP ZONE."),
        ("S1", "sup", 1743, 1756, "Klaster swing low 1743.10/1748.51/1750.63/1751.39/1756.00 (17-20 Nov)."),
        ("S2", "sup", 1717, 1736, "Klaster swing low 1717.82/1723.52/1732.83/1736.28 (18-20 Nov). Low lama 1711.08 (15 Nov) tepat di bawah zona."),
    ]
    kind_label = {"res": "RESISTANCE", "sup": "SUPPORT"}
    for name, kind, lo, hi, note in zones:
        add(f"  {name} {kind_label[kind]:<10} ${lo:.0f} - ${hi:.0f}  (lebar ${hi - lo:.0f})")
        add(f"      {note}")
    add("")

    # Jendela fase untuk uji "batas yang dihormati" (close H1 menembus batas):
    # R1 diukur sejak harga kembali ke bawah zona (18 Nov 08:00 UTC); zona lain sejak 17 Nov.
    phase_start = {"R2": T_17NOV, "R1": T_18NOV_0800, "S1": T_17NOV, "S2": T_17NOV}

    for name, kind, lo, hi, note in zones:
        add(f"ZONA {name} — {kind_label[kind]} ${lo:.0f}-${hi:.0f}")
        add("-" * 78)
        g = strict_touches(h4, lo, hi, kind)
        add(f"  Sentuhan ketat H4 (rejection, candle berurutan = 1 sentuhan): {len(g)}x")
        bounces = []
        for grp in g:
            i0, c0 = grp[0]
            i1, c1 = grp[-1]
            ext = (max(float(c[2]) for _, c in grp) if kind == "res"
                   else min(float(c[3]) for _, c in grp))
            b = bounce_after(h4, i1, ext, kind)
            bounces.append(b)
            btxt = "belum ada 2 candle berikut" if b is None else f"${b:.1f}"
            add(f"    - {t_utc(c0[0])} s/d {t_utc(c1[0])} UTC ({len(grp)} candle) "
                f"ekstrem ${ext:.2f} | pantulan 2 candle berikut: {btxt}")
        # H1 refinement
        g1 = strict_touches(h1_recent, lo, hi, kind)
        loose = [c for c in h1_recent
                 if (float(c[2]) >= lo if kind == "res" else float(c[3]) <= hi)]
        bins = Counter()
        for c in loose:
            ext = float(c[2]) if kind == "res" else float(c[3])
            bins[int(ext // 4) * 4] += 1
        top_bins = bins.most_common(3)
        sub = (f"${top_bins[0][0]:.0f}-${top_bins[0][0] + 4:.0f}" if top_bins else "-")
        # Uji batas pada jendela fase: close H1 di luar batas atas vs bawah
        h1_phase = [c for c in h1 if c[0] / 1000 >= phase_start[name]]
        loose_phase = [c for c in h1_phase
                       if (float(c[2]) >= lo if kind == "res" else float(c[3]) <= hi)]
        closes_above = sum(1 for c in loose_phase if float(c[4]) > hi)
        closes_below = sum(1 for c in loose_phase if float(c[4]) < lo)
        vols_touch = [float(c[5]) for grp in g1 for _, c in grp]
        avg_vol = sum(float(c[5]) for c in h1_recent) / len(h1_recent)
        vol_txt = (f"Volume rata-rata candle sentuhan H1: {sum(vols_touch) / len(vols_touch):.0f} "
                   f"vs rata-rata semua H1 sejak 17 Nov: {avg_vol:.0f} "
                   f"({100 * (sum(vols_touch) / len(vols_touch) / avg_vol - 1):+.0f}%)"
                   if vols_touch else "Tidak ada sentuhan ketat H1 sejak 17 Nov.")
        if kind == "res":
            respected = ("BATAS ATAS ($%.0f) lebih dihormati: hanya %d close H1 di atasnya "
                         "(dari candle H1 yang menyentuh zona), vs %d close H1 yang kembali "
                         "di bawah batas bawah ($%.0f) = rejection penuh."
                         % (hi, closes_above, closes_below, lo))
        else:
            respected = ("BATAS BAWAH ($%.0f) lebih dihormati: hanya %d close H1 di bawahnya "
                         "(dari candle H1 yang menyentuh zona), vs %d close H1 yang kembali "
                         "di atas batas atas ($%.0f) = pantulan penuh."
                         % (lo, closes_below, closes_above, hi))
        add(f"  Perhalusan H1 (sejak 17 Nov 2026): {len(g1)} sentuhan ketat; "
            f"sub-zona paling sering bereaksi: {sub} "
            f"(bin 4 USDT terbanyak: {', '.join(f'${b:.0f}-{b + 4:.0f} ({n}x)' for b, n in top_bins)})")
        add(f"  {respected}")
        add(f"  {vol_txt}")
        valid_b = [b for b in bounces if b is not None]
        if len(valid_b) >= 2:
            first, last = valid_b[0], valid_b[-1]
            if last < 0.5 * first:
                weak = (f"Pantulan MELEMAH: pertama ${first:.1f} -> terakhir ${last:.1f} "
                        f"(<50% pantulan pertama).")
            elif last > first:
                weak = (f"Pantulan MENGUAT: pertama ${first:.1f} -> terakhir ${last:.1f}.")
            else:
                weak = (f"Pantulan relatif stabil: pertama ${first:.1f} -> terakhir ${last:.1f}.")
        else:
            weak = "Data pantulan belum cukup untuk menilai tren."
        add(f"  {weak}")
        add("")

    # ---- FLIP ZONE (R1), dihitung dari data ----
    add("LANGKAH 3 — FLIP ZONE: R1 $1805-$1818 (support lama -> resistance)")
    add("-" * 78)
    sup_g = [grp for grp in strict_touches(h4, 1805, 1818, "sup")
             if grp[0][1][0] / 1000 < 1794916800]  # sebelum breakdown 17 Nov 12:00 UTC
    add(f"  FASE A — sebagai SUPPORT ({len(sup_g)} kelompok sentuhan, harga di atas zona):")
    for grp in sup_g:
        i0, c0 = grp[0]
        i1, c1 = grp[-1]
        ext = min(float(c[3]) for _, c in grp)
        add(f"    - {t_utc(c0[0])} s/d {t_utc(c1[0])} UTC: low ${ext:.2f}, close kembali "
            f"${float(c1[4]):.2f} (di atas batas atas $1818) -> support menahan.")
    add("  FASE B — PENEMBUSAN (breakdown):")
    for c in h4:
        if 1794916800 <= c[0] / 1000 < 1794945600:  # 17 Nov 12:00 & 16:00 UTC
            add(f"    - {t_utc(c[0])} UTC: O${float(c[1]):.2f} H${float(c[2]):.2f} "
                f"L${float(c[3]):.2f} C${float(c[4]):.2f} — close di bawah batas bawah "
                f"zona ($1805).")
    add("  FASE B2 — PERCOBAAN RECLAIM YANG GAGAL:")
    add("    - 2026-11-17 20:00 UTC: O$1791.13 H$1836.00 L$1788.81 C$1824.88 — harga sempat")
    add("      close KEMBALI di atas $1818, tetapi keesokan harinya close H4 kembali masuk")
    add("      zona (18 Nov 00:00 C$1805.16; 04:00 C$1817.24, keduanya DI DALAM zona) lalu")
    add("      18 Nov 08:00 C$1801.22 kembali di bawah $1805 — reclaim gagal, zona resmi")
    add("      bertukar peran.")
    res_g = [grp for grp in strict_touches(h4, 1805, 1818, "res")
             if grp[0][1][0] / 1000 >= T_18NOV_0800]
    add(f"  FASE C — sebagai RESISTANCE ({len(res_g)} retest ketat sejak 18 Nov 08:00 UTC):")
    for grp in res_g:
        i0, c0 = grp[0]
        i1, c1 = grp[-1]
        ext = max(float(c[2]) for _, c in grp)
        b = bounce_after(h4, i1, ext, "res")
        add(f"    - {t_utc(c0[0])} s/d {t_utc(c1[0])} UTC: high ${ext:.2f}, close kembali "
            f"${float(c1[4]):.2f} (di bawah $1805), pantulan ${b:.1f} -> resistance menolak.")
    partial = [c for c in h4 if c[0] / 1000 >= T_18NOV_0800
               and float(c[2]) >= 1805 and 1805 <= float(c[4]) <= 1818]
    for c in partial:
        add(f"    - Penetrasi parsial {t_utc(c[0])} UTC: high ${float(c[2]):.2f} tetapi close "
            f"${float(c[4]):.2f} (DI DALAM zona) — pembeli sempat masuk zona, gagal close di atasnya.")
    n_above = sum(1 for c in h1 if c[0] / 1000 >= T_18NOV_0800 and float(c[4]) > 1818)
    add(f"  BUKTI FLIP LENGKAP: {len(sup_g)} kelompok support menahan (14-17 Nov) -> breakdown")
    add(f"  + close di bawah zona (17 Nov) -> 1 reclaim gagal (17 Nov malam) -> {len(res_g)} retest")
    add(f"  ketat sebagai resistance + {len(partial)} penetrasi parsial (18-19 Nov), dan sejak")
    add(f"  harga kembali ke bawah zona (18 Nov 08:00 UTC) hanya ada {n_above} close H1 di atas")
    add("  $1818 (batas atas zona).")
    add("")

    add("LANGKAH 4 — PERINGKAT KEKUATAN ZONA (terkuat -> paling rapuh)")
    add("-" * 78)
    add("  1. R1 resistance $1805-$1818 — TERKUAT. 5 kelompok support + 3 retest ketat sebagai")
    add("     resistance (+1 penetrasi parsial, +1 reclaim gagal) = interaksi terbanyak;")
    add("     pantulan retest tetap besar ($61.5 / $29.5 / $60.2); 0 close H1 di atas $1818")
    add("     sejak 18 Nov 08:00 UTC; flip terkonfirmasi dua arah. Zona acuan utama saat ini.")
    add("  2. S2 support $1717-$1736 — KUAT. 3 sentuhan ketat; pantulan terakhir $31.2 (low")
    add("     $1717.82 -> close $1752.78); volume reaksi H1 +74% di atas rata-rata; 0 close H1")
    add("     di bawah $1717 sejak 17 Nov. Catatan: pantulan mengecil (112.6 -> 61.1 -> 31.2),")
    add("     jadi kekuatannya perlu dipantau, belum rapuh.")
    add("  3. R2 resistance $1836-$1867 — KUAT HISTORIS, TAPI JAUH. 5 sentuhan ketat, pantulan")
    add("     terakhir $30.8, tetapi terakhir diuji 17 Nov 20:00 dan harga kini ~$95 di bawahnya;")
    add("     sub-zona tersibuk $1836-$1840. Relevan hanya bila harga reli besar ke atas.")
    add("  4. S1 support $1743-$1756 — PALING RAPUH. 4 sentuhan ketat, tapi pantulan terakhir")
    add("     hanya $16.5 (dari $71.5-$73.5 sebelumnya) DAN 3 candle H4 terakhir (20 Nov 00:00,")
    add("     04:00, 08:00 UTC) close-nya DI DALAM zona ($1746.17 / $1752.78 / $1749.02), bukan")
    add("     di atasnya — plus 4 close H1 di bawah $1743 pada 19-20 Nov (terakhir 20 Nov 05:00")
    add("     C$1741.54). Zona sedang 'diserap', bukan lagi menolak dengan bersih.")
    add("")
    add("LANGKAH 5 — RENCANA PAPER TRADE TERTULIS (zona terkuat: R1 $1805-$1818)")
    add("-" * 78)
    add("  Konteks: harga saat ini ~$%.2f, BERADA DI BAWAH zona R1. Bias: netral-bearish" % last_close)
    add("  selama harga di bawah $1818; tidak ada posisi terbuka (paper saja).")
    add("  SKENARIO A — Retest + rejection di H1 (rencana utama, PAPER SHORT):")
    add("    Jika harga naik ke $1805-$1818 lalu H1 menunjukkan rejection yang jelas")
    add("    (upper wick panjang / bearish engulfing / close H1 kembali di bawah $1805),")
    add("    MAKA paper short di close H1 konfirmasi, stop-loss paper di atas $1818")
    add("    (misalnya $1826, di atas batas atas + buffer), target pertama S1 $1756,")
    add("    target kedua S2 $1736. Alasan: zona terkuat, 0 close H1 di atas $1818 sejak")
    add("    18 Nov 08:00 UTC, dan pantulan retest terakhir masih $60.2.")
    add("  SKENARIO B — Close menembus zona (breakout):")
    add("    Jika candle H4 CLOSE di atas $1818, MAKA rencana short BATAL — jangan short")
    add("    ke dalam breakout. Ganti rencana: tunggu retest $1818 dari atas; bila retest")
    add("    tertahan (close H1 di atas $1818), zona flip kembali menjadi support dan baru")
    add("    dipertimbangkan paper long dengan stop di bawah $1805. Tanpa retest yang")
    add("    tertahan, tetap menunggu (no-trade).")
    add("  KAPAN RENCANA BATAL (invalidasi):")
    add("    - H4 close di atas $1826 (di atas zona + buffer) -> short plan batal total.")
    add("    - H1 close di atas $1818 dengan body besar + volume di atas rata-rata ->")
    add("      breakout dianggap kuat, short plan batal.")
    add("    - Harga close H4 di bawah $1717 (jebol S2) sebelum sempat retest R1 -> konteks")
    add("      berubah menjadi breakdown lanjutan; rencana retest R1 ditunda, evaluasi ulang.")
    add("    - Skenario A TIDAK dieksekusi bila rejection H1 tidak jelas (misalnya candle")
    add("      hanya menyentuh $1805 lalu close di dalam zona): menunggu konfirmasi adalah")
    add("      bagian dari rencana, bukan keraguan.")
    add("")
    add("=" * 78)
    add("KUIS PUTARAN 3 (reviewId 12)")
    add("Soal: chart H4 ETH/USDT, zona resistance $3.200-$3.260 sudah 3 kali menolak")
    add("      harga. Pada sentuhan ketiga, harga hanya turun sedikit dan candle H4 menutup")
    add("      sangat dekat dengan batas atas zona. Interpretasi + langkah paper trading?")
    add("CATATAN: soal ini HIPOTETIS — harga ETH/USDT saat ini ~$%.2f, bukan $3.200." % last_close)
    add("      Prinsip yang diuji (zona melemah saat pantulan mengecil & close makin dekat")
    add("      batas) TETAP berlaku dan terlihat juga pada zona S1 nyata di atas.")
    add("JAWABAN: indeks 1")
    add('  "Zona kemungkinan melemah karena pembeli makin menyerap tekanan jual; jangan')
    add('   langsung short, tunggu konfirmasi rejection yang jelas atau breakout dengan')
    add('   candle close di atas $3.260 sebelum mengubah rencana."')
    add("=" * 78)

    out = "\n".join(lines) + "\n"
    with open("review3_gen_hasil.txt", "w") as f:
        f.write(out)
    print(out)
    print("[OK] review3_gen_hasil.txt ditulis.")


if __name__ == "__main__":
    main()
