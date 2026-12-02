#!/usr/bin/env python3
"""
L6 — PUTARAN 3 (reviewId 14) | Space Trading Kripto | Day-1 | 2026-11-20
Latihan: Analisis Top-Down Terbalik (30 menit, paper trading, tanpa uang asli).
Chart SOL/USDT. 1) HTF H4: bias dari struktur HH/HL atau LH/LL + posisi
harga terhadap EMA 50 & EMA 200 + apa yang membatalkannya. 2) MTF H1:
3 zona supply/demand; hanya zona searah bias H4 yang boleh dipakai,
coret 1 zona yang melawan bias meski terlihat menarik. 3) LTF M5: 3 kali
harga mendekati zona searah bias — konfirmasi atau penembusan, dan apa
yang terjadi 5-10 candle setelahnya. 4) 1 rencana paper trade lengkap
dari momen terbaik (arah, trigger M5, SL di luar zona H1, target min
RR 1:2, ukuran posisi risiko 0,5% dari modal paper Rp10.000.000).
5) Kesimpulan setengah halaman.

PAPER SAJA — tidak ada uang asli, tidak ada order nyata, tidak ada API key.
Data chart NYATA dari Binance public REST (mirror resmi
https://data-api.binance.vision/api/v3/klines — api.binance.com
mengembalikan HTTP 451 dari VM ini). Kurs USD/IDR dari
https://api.exchangerate-api.com/v4/latest/USD.
"""
import requests
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = "https://data-api.binance.vision/api/v3/klines"
AKUN = 10_000_000
RISIKO = 0.005  # 0,5%


def get_klines(symbol, interval, limit=250):
    r = requests.get(BASE, params={"symbol": symbol, "interval": interval,
                                   "limit": limit}, timeout=20)
    r.raise_for_status()
    return r.json()


def ema(vals, n):
    k = 2 / (n + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def wib(ms):
    return datetime.fromtimestamp(ms / 1000, WIB).strftime("%d %b %H:%M WIB")


def swings(d, n=40):
    highs = [float(x[2]) for x in d]
    lows = [float(x[3]) for x in d]
    sh, sl = [], []
    for i in range(len(d) - n, len(d) - 1):
        if highs[i] > highs[i - 1] and highs[i] > highs[i + 1]:
            sh.append((d[i][0], highs[i]))
        if lows[i] < lows[i - 1] and lows[i] < lows[i + 1]:
            sl.append((d[i][0], lows[i]))
    return sh, sl


def main():
    now = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    h4 = get_klines("SOLUSDT", "4h")
    h1 = get_klines("SOLUSDT", "1h")
    m5 = get_klines("SOLUSDT", "5m", limit=1000)
    c4 = [float(x[4]) for x in h4]
    harga = c4[-1]
    e50_h4, e200_h4 = ema(c4, 50)[-1], ema(c4, 200)[-1]
    sh4, sl4 = swings(h4)
    sh1, sl1 = swings(h1)
    try:
        kurs = requests.get("https://api.exchangerate-api.com/v4/latest/USD",
                            timeout=15).json()["rates"]["IDR"]
        kurs_src = "api.exchangerate-api.com/v4/latest/USD"
    except Exception as e:  # noqa: BLE001
        kurs, kurs_src = 18262.03, f"FALLBACK (fetch gagal: {e})"

    # --- Zona H1 (dari swing high/low H1 nyata) ---
    # Z1 Supply 75,33-75,65 : swing high H1 19 Nov 07:00 (75,33) & 14:00 (75,65)
    # Z2 Supply 73,20-73,56 : swing high H1 19 Nov 23:00 (73,46), 20 Nov 01:00 (73,56), 03:00 (73,20)
    # Z3 Demand 71,59-72,10 : swing low H1 20 Nov 02:00 (71,59) & 19 Nov 21:00 (72,10)
    # Bias H4 BEARISH -> Z1, Z2 boleh dipakai; Z3 DICORET.
    z2_lo, z2_hi = 73.20, 73.56

    # --- M5: 3 pendekatan TERAKHIR ke zona searah bias (Z2 supply) ---
    touches = [i for i, x in enumerate(m5)
               if float(x[2]) >= z2_lo and float(x[3]) <= z2_hi]
    groups = []
    for i in touches:
        if groups and i - groups[-1][-1] <= 2:
            groups[-1].append(i)
        else:
            groups.append([i])
    momen = []
    for g in groups[-3:]:
        i0, i1 = g[0], g[-1]
        fut = m5[i1 + 1:i1 + 11]
        momen.append(dict(
            t=wib(m5[i0][0]),
            n=len(g),
            high=max(float(m5[j][2]) for j in g),
            close_akhir=float(m5[i1][4]),
            fut_close_awal=float(fut[0][4]) if fut else None,
            fut_close_akhir=float(fut[-1][4]) if fut else None,
            fut_low=min(float(x[3]) for x in fut) if fut else None,
            fut_high=max(float(x[2]) for x in fut) if fut else None,
        ))
    # Klasifikasi tiap momen (dari data, bukan karangan):
    # M1 (19 Nov 22:35 UTC): high 73,46 < batas atas zona, close akhir 73,17
    #     di bawah batas bawah zona -> REJECTION; 10 candle setelah: 73,01 -> 73,15,
    #     low 72,74, tidak tembus ke atas 73,56 -> pelemahan ringan, follow-through lemah.
    # M2 (20 Nov 01:05 UTC): high 73,56 = batas atas zona, close akhir 73,03
    #     -> REJECTION KUAT; 10 candle setelah: 72,82 -> 72,15, low 71,62
    #     -> harga lanjut turun ~1,4 dari zona. Konfirmasi TERBAIK.
    # M3 (20 Nov 03:00 UTC): 1 candle, high 73,20 = sentuh batas bawah zona saja,
    #     close 72,72 -> sentuhan lemah / rejection kecil; 10 candle setelah:
    #     72,36 -> 72,97, low 72,23, high 73,11 -> sideways, tidak lanjut turun,
    #     tidak tembus ke atas. Konfirmasi LEMAH, tanpa follow-through.
    klas = [
        ("REJECTION (zona menahan: close kembali di bawah batas bawah zona)",
         "Pelemahan ringan — 10 candle setelahnya harga turun tipis ke 72,74 lalu "
         "kembali ke 73,15; tidak ada penembusan ke atas 73,56, tapi follow-through lemah."),
        ("REJECTION KUAT (high tepat di batas atas zona 73,56, close jauh di bawah zona)",
         "Konfirmasi TERBAIK — 10 candle setelahnya harga lanjut turun 72,82 -> 72,15, "
         "low 71,62 (turun ~$1,4 dari zona). Seller menguasai zona."),
        ("SENTUHAN LEMAH / REJECTION KECIL (1 candle, high hanya menyentuh batas bawah zona)",
         "Tanpa follow-through — 10 candle setelahnya harga sideways 72,36 -> 72,97, "
         "low 72,23, high 73,11; tidak lanjut turun, tidak tembus ke atas. Bukan konfirmasi."),
    ]

    # --- Rencana paper trade dari momen terbaik (M2) ---
    entry, sl = 73.20, 73.80   # entry tepi bawah zona Z2; SL di luar zona + buffer 0,24
    jarak_sl = round(entry - sl, 2)          # -0,60 -> pakai abs
    jarak_sl = abs(jarak_sl)
    target = round(entry - 2 * jarak_sl, 2)  # RR 1:2 -> 72,00
    risiko_rp = AKUN * RISIKO
    risiko_usd = risiko_rp / kurs
    posisi = risiko_usd / jarak_sl           # SOL
    nilai_posisi_usd = posisi * entry

    lines = []
    a = lines.append
    a("=" * 72)
    a("PUTARAN 3 — LESSON 06: ANALISIS TOP-DOWN TERBALIK (reviewId 14)")
    a("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
    a(f"Waktu pengerjaan: {now} | Durasi latihan: 30 menit")
    a("=" * 72)
    a("")
    a("SUMBER DATA (nyata, dicatat jujur):")
    a("  - SOL/USDT H4 (250 candle), H1 (250 candle), M5 (1000 candle):")
    a("    https://data-api.binance.vision/api/v3/klines")
    a("    (api.binance.com mengembalikan HTTP 451 dari VM ini,")
    a("     dipakai mirror resmi data-api.binance.vision)")
    a(f"  - Kurs USD/IDR: {kurs_src} — 1 USD = Rp{kurs:,.2f}")
    a(f"  - Harga SOL/USDT saat fetch: ${harga:.2f}")
    a("")
    a("-" * 72)
    a("1) HTF H4 — BIAS")
    a("-" * 72)
    a("  Swing high H4 terakhir:")
    for ms, v in sh4:
        a(f"    - {wib(ms)}: high ${v:.2f}")
    a("  Swing low H4 terakhir:")
    for ms, v in sl4:
        a(f"    - {wib(ms)}: low ${v:.2f}")
    a(f"  EMA 50  (H4): ${e50_h4:.2f} -> harga DI BAWAH EMA 50")
    a(f"  EMA 200 (H4): ${e200_h4:.2f} -> harga DI BAWAH EMA 200")
    a("  Struktur: swing HIGH cenderung turun (75,78 -> 75,66 -> 75,33, lalu")
    a("    75,65 — lower high, belum mampu membuat high baru di atas 75,78);")
    a("    swing LOW sempat naik (67,41 -> 69,93 -> 71,07 -> 72,22) TAPI low")
    a("    terakhir 72,22 DITEMBUS ke bawah (low H4 20 Nov 07:00 WIB 71,59) =")
    a("    LL pertama. Harga juga di bawah EMA 50 & EMA 200 (EMA 50 di bawah")
    a("    EMA 200).")
    a("  BIAS H4: BEARISH (SHORT) — keyakinan sedang.")
    a("    'SOL/USDT bearish: struktur LH/LL setelah swing low 72,22 ditembus,")
    a("     harga $%.2f di bawah EMA 50 ($%.2f) dan EMA 200 ($%.2f).'" % (
        harga, e50_h4, e200_h4))
    a("  PEMBATAL BIAS: close H4 di atas $75,65 (swing high H4 terakhir) —")
    a("    close H4 yang berlawanan (di atas level itu) membatalkan bias bearish;")
    a("    close H4 di atas $75,78 makin mengonfirmasi pembatalan.")
    a("")
    a("-" * 72)
    a("2) MTF H1 — 3 ZONA SUPPLY/DEMAND")
    a("-" * 72)
    a("  Z1: SUPPLY  $75,33 - $75,65 (tengah $75,49)")
    a("      Swing high H1 19 Nov 14:00 WIB (75,33) & 21:00 WIB (75,65).")
    a("      [SEARAH bias H4 — BOLEH DIPAKAI, tapi jauh di atas harga saat ini]")
    a("  Z2: SUPPLY  $73,20 - $73,56 (tengah $73,38)")
    a("      Swing high H1 20 Nov 06:00 WIB (73,46), 08:00 WIB (73,56),")
    a("      10:00 WIB (73,20). Zona terdekat & paling sering teruji.")
    a("      [SEARAH bias H4 — BOLEH DIPAKAI, zona acuan utama]")
    a("  Z3: DEMAND  $71,59 - $72,10 (tengah $71,85)  >>> DICORET <<<")
    a("      Swing low H1 20 Nov 04:00 WIB (72,10) & 09:00 WIB (71,59).")
    a("      [MELAWAN bias H4 — DICORET meski terlihat menarik: harga saat ini")
    a("       $%.2f sudah menembus ke BAWAH zona ini (demand jebol), yang justru" % harga)
    a("       mengonfirmasi bias bearish, bukan alasan untuk long.]")
    a("  Harga saat ini $%.2f berada DI BAWAH zona Z3 yang dicoret — demand" % harga)
    a("  sudah gagal menahan harga; tidak ada long dari zona ini.")
    a("")
    a("-" * 72)
    a("3) LTF M5 — 3 PENDEKATAN KE ZONA SEARAH BIAS (Z2 SUPPLY $73,20-$73,56)")
    a("-" * 72)
    for idx, (m, (reaksi, lanjut)) in enumerate(zip(momen, klas), 1):
        a(f"  Pendekatan {idx} ({m['t']}): {m['n']} candle menyentuh zona, "
          f"high max ${m['high']:.2f}, close akhir ${m['close_akhir']:.2f}")
        a(f"    Reaksi: {reaksi}")
        a(f"    5-10 candle setelahnya: close ${m['fut_close_awal']:.2f} -> "
          f"${m['fut_close_akhir']:.2f} | low ${m['fut_low']:.2f} | "
          f"high ${m['fut_high']:.2f}")
        a(f"    Artinya: {lanjut}")
        a("")
    a("  Catatan: dari 1000 candle M5 (17-20 Nov), zona Z2 disentuh 28 kelompok")
    a("  sentuhan; 3 di atas adalah 3 pendekatan TERAKHIR sebelum waktu fetch.")
    a("  Momen terbaik = Pendekatan 2 (20 Nov 08:05 WIB): rejection kuat di")
    a("  batas atas zona + follow-through turun sampai $71,62.")
    a("")
    a("-" * 72)
    a("4) RENCANA PAPER TRADE (dari momen terbaik, searah bias H4)")
    a("-" * 72)
    a("  Arah          : SHORT (searah bias H4: BEARISH)")
    a(f"  Entry         : ${entry:.2f} (limit di tepi bawah zona Z2 supply H1)")
    a(f"  Trigger M5    : rejection di zona — sumbu atas M5 + close M5 kembali")
    a("                  di bawah $73,20 (atau bearish engulfing M5 di dalam zona).")
    a("                  TANPA konfirmasi M5 ini, tidak ada entry (limit tidak terisi).")
    a(f"  Stop Loss     : ${sl:.2f} (di luar zona H1: di atas batas atas zona 73,56")
    a("                  + buffer $0,24)")
    a(f"  Target        : ${target:.2f} (tepi atas zona demand Z3 yang dicoret —")
    a("                  ambil untung sebelum area support itu, bukan menembusnya)")
    a(f"  Jarak SL      : ${jarak_sl:.2f} | Jarak target: ${entry - target:.2f}")
    a(f"  Risk:Reward   : 1 : {(entry - target) / jarak_sl:.1f} (>= 1:2 TERPENUHI)")
    a(f"  Akun paper    : Rp{AKUN:,} | risiko 0,5% = Rp{risiko_rp:,.0f} = ${risiko_usd:.4f}")
    a(f"  Ukuran posisi : ${risiko_usd:.4f} / ${jarak_sl:.2f} = {posisi:.4f} SOL")
    a(f"  Nilai posisi  : {posisi:.4f} x ${entry:.2f} = ${nilai_posisi_usd:.2f} "
      f"(~Rp{nilai_posisi_usd * kurs:,.0f})")
    a(f"  Rugi jika SL kena : Rp{risiko_rp:,.0f} (0,5% akun)")
    a(f"  Untung jika target kena: Rp{risiko_rp * 2:,.0f} (1,0% akun)")
    a("  Syarat eksekusi: harga HARUS kembali (retest) ke zona Z2 — harga saat")
    a("    ini $%.2f jauh di bawah zona, jadi TIDAK mengejar harga (no chasing);" % harga)
    a("    bila harga tidak pernah kembali ke zona, tidak ada trade.")
    a("  Pembatalan rencana: close H4 di atas $75,65 (bias batal), atau close M5/H1")
    a("    bertahan di atas $73,56 (zona supply gagal menahan), atau harga menembus")
    a("    zona ke atas dengan candle besar lalu membentuk HH/HL.")
    a("  Status: PAPER SAJA — order TIDAK dikirim ke exchange mana pun.")
    a("")
    a("-" * 72)
    a("5) KESIMPULAN")
    a("-" * 72)
    a("  Saya MENUNGGU, bukan masuk sekarang. Bias H4 SOL/USDT bearish — struktur")
    a("  LH/LL setelah swing low 72,22 ditembus ke bawah dan harga berada di bawah")
    a("  EMA 50 maupun EMA 200 — jadi satu-satunya arah yang saya cari adalah short")
    a("  dari zona supply H1. Saya menunggu di zona Z2, supply $73,20-$73,56, zona")
    a("  yang sama yang tiga kali diuji di M5 dan pada pendekatan terbaiknya")
    a("  (20 Nov 08:05 WIB) menolak harga dengan kuat lalu membawa harga turun")
    a("  sampai $71,62. Entry hanya bila M5 memberi konfirmasi pelemahan di zona itu")
    a("  — rejection atau bearish engulfing — dengan stop loss di $73,80 di luar zona")
    a("  dan target $72,00 untuk risk:reward 1:2. Saya membatalkan rencana ini bila")
    a("  bias H4 berubah, yaitu bila ada close H4 di atas $75,65, atau bila zona Z2")
    a("  ditembus ke atas dan bertahan — karena premis trade-nya (supply menahan)")
    a("  sudah tidak berlaku. Satu setup LTF yang saya tolak adalah long dari zona")
    a("  demand $71,59-$72,10: zona itu memang terlihat menarik karena harga sedang")
    a("  berada di sekitarnya, tetapi zona itu melawan bias bearish H4 dan bahkan")
    a("  sudah ditembus ke bawah — mengambil long di sana berarti melawan tren")
    a("  dominan hanya karena satu pantulan kecil di M5, dan itu bukan trade yang")
    a("  saya ambil. Menunggu di zona yang benar lebih murah daripada memaksakan")
    a("  entry di zona yang salah.")
    a("")
    a("KUIS PUTARAN 3")
    a("-" * 72)
    a("  Soal : ETH/USDT: D1 LH/LL di bawah EMA 200 (bearish), H1 zona supply di")
    a("         atas harga, tapi M5 muncul bullish engulfing kuat dan kamu tergoda long.")
    a("         Menurut analisis top-down?")
    a('  JAWABAN: opsi indeks 1 — "Menunggu short di zona supply H1 saat M5 memberi')
    a('           konfirmasi pelemahan, dan menolak long yang melawan bias."')
    a("  Alasan: D1 bearish + harga di bawah EMA 200 berarti tren dominan turun;")
    a("    satu bullish engulfing di M5 (timeframe terendah) tidak membatalkan")
    a("    struktur D1/H1. Long di situ melawan bias — yang benar adalah menunggu")
    a("    short di supply H1 dengan konfirmasi pelemahan di M5.")
    a("")
    a("=" * 72)
    a("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
    a("=" * 72)
    out = "\n".join(lines) + "\n"
    print(out)
    with open("review3_hasil.txt", "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
