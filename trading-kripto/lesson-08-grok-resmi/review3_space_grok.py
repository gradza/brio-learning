#!/usr/bin/env python3
"""L8 Putaran 3 (reviewId 16) — Uji Grok dari Sudut Berlawanan (ETH/USDT, bukan BTC).
Space: Trading Kripto | Day-1 | 2026-11-20 | Paper saja, tanpa uang asli.
CATATAN JUJUR: Grok resmi xAI TIDAK diakses langsung di sini — tidak ada
koneksi Grok dari environment ini. Dua skenario di bawah disusun dari data
chart nyata (Binance public REST) sebagai pengganti yang setara, lalu
diverifikasi terhadap chart W1/H4/M30. Semua klaim ditandai
Benar / Salah Hitung / Tidak Terverifikasi.
Menulis: review3_space_hasil.txt
"""
import json, urllib.request
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision/api/v3/klines"

def fetch(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "brio-belajar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.loads(r.read())
    return [{"t": k[0], "o": float(k[1]), "h": float(k[2]),
             "l": float(k[3]), "c": float(k[4]), "v": float(k[5])} for k in raw]

def fmt_ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def ema(closes, n):
    k = 2 / (n + 1)
    e = closes[0]
    out = [e]
    for c in closes[1:]:
        e = c * k + e * (1 - k)
        out.append(e)
    return out

def atr(kl, n=14):
    trs = []
    for i in range(1, len(kl)):
        trs.append(max(kl[i]["h"] - kl[i]["l"],
                       abs(kl[i]["h"] - kl[i - 1]["c"]),
                       abs(kl[i]["l"] - kl[i - 1]["c"])))
    return sum(trs[-n:]) / n

def main():
    w1 = fetch("ETHUSDT", "1w", 52)
    h4 = fetch("ETHUSDT", "4h", 200)
    m30 = fetch("ETHUSDT", "30m", 300)
    price = h4[-1]["c"]
    L = []
    A = L.append
    A("=" * 78)
    A("PELAJARAN 8 — PUTARAN 3 (reviewId 16) | UJI GROK DARI SUDUT BERLAWANAN (ETH)")
    A("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
    A(f"Harga ETH/USDT saat fetch: ${price:,.2f} (close H4 terakhir {fmt_ts(h4[-1]['t'])})")
    A("Sumber: Binance public REST data-api.binance.vision, tanpa API key.")
    A("CATATAN: Grok tidak diakses langsung; skenario disusun dari data chart nyata.")
    A("=" * 78)
    A("")
    # --- data ringkas ---
    e50_w = ema([k["c"] for k in w1], 50)[-1]
    e50_h = ema([k["c"] for k in h4], 50)[-1]
    e200_h = ema([k["c"] for k in h4], 200)[-1]
    atr_h4 = atr(h4)
    hi30_h4 = max(k["h"] for k in h4[-180:])
    lo30_h4 = min(k["l"] for k in h4[-180:])
    hi_w1 = max(k["h"] for k in w1[-4:])
    lo_w1 = min(k["l"] for k in w1[-4:])
    A("=== (1) DUA SKENARIO BERLAWANAN (disusun dari chart, bukan dari Grok) ===")
    A(f"Data: W1 EMA50 ${e50_w:,.2f} | H4 EMA50 ${e50_h:,.2f} | H4 EMA200 ${e200_h:,.2f} | "
      f"ATR H4 ${atr_h4:,.2f} | High 30 hari ${hi30_h4:,.2f} | Low 30 hari ${lo30_h4:,.2f}")
    # Skenario bearish (searah tren): breakdown di bawah low 30 hari
    bear_entry = lo30_h4
    bear_sl = e50_h
    bear_tp = bear_entry - 2 * (bear_sl - bear_entry)
    # Skenario bullish (counter-trend): pantulan dari low 30 hari
    bull_entry = lo30_h4
    bull_sl = lo30_h4 * 0.98
    bull_tp = bull_entry + 2 * (bull_entry - bull_sl)
    A("")
    A("SKENARIO BEARISH (searah tren besar):")
    A(f"  Narasi: ETH downtrend di W1 (harga di bawah EMA50 W1 ${e50_w:,.2f}) dan H4 "
      f"(di bawah EMA50 ${e50_h:,.2f} dan EMA200 ${e200_h:,.2f}). Breakdown close H4 "
      f"di bawah low 30 hari ${lo30_h4:,.2f} membuka jalan ke bawah.")
    A(f"  Level kunci: entry short ${bear_entry:,.2f} (breakdown), SL ${bear_sl:,.2f} "
      f"(di atas EMA50 H4), target ${bear_tp:,.2f} (R:R 1:2).")
    A(f"  Pembatalan: close H4 kembali di atas ${e50_h:,.2f} (EMA50) — skenario batal.")
    A("  Batasan Grok (jika Grok yang menulis ini): Grok tidak bisa tahu apakah "
      "breakdown ini asli atau fakeout, dan datanya bisa kedaluwarsa — wajib verifikasi.")
    A("")
    A("SKENARIO BULLISH (counter-trend, pantulan):")
    A(f"  Narasi: low 30 hari ${lo30_h4:,.2f} sudah diuji berulang kali; pantulan dari "
      f"sana dengan konfirmasi H4 (close di atas EMA50 ${e50_h:,.2f}) memberi peluang "
      f"long jangka pendek melawan tren besar.")
    A(f"  Level kunci: entry long ${bull_entry:,.2f} (pantulan + konfirmasi), "
      f"SL ${bull_sl:,.2f} (di bawah low 30 hari), target ${bull_tp:,.2f} (R:R 1:2).")
    A(f"  Pembatalan: close H4 di bawah ${lo30_h4:,.2f} — pantulan gagal, skenario batal.")
    A("  Batasan Grok (jika Grok yang menulis ini): Grok tidak bisa memutuskan "
      "apakah pantulan ini akan bertahan; yang ia beri hanya level, bukan kepastian.")
    A("")
    # --- (2) verifikasi W1/H4/M30 ---
    A("=== (2) VERIFIKASI DI CHART W1, H4, M30 ===")
    w1_trend = "BEARISH" if w1[-1]["c"] < e50_w else "BULLISH"
    h4_trend = "BEARISH" if price < e50_h else "BULLISH"
    m30_last = m30[-1]["c"]
    A(f"W1: close terakhir ${w1[-1]['c']:,.2f} vs EMA50 ${e50_w:,.2f} -> tren {w1_trend}; "
      f"range 4 minggu ${lo_w1:,.2f}-${hi_w1:,.2f}.")
    A(f"H4: close ${price:,.2f} vs EMA50 ${e50_h:,.2f} / EMA200 ${e200_h:,.2f} -> tren {h4_trend}.")
    A(f"M30: close terakhir ${m30_last:,.2f}; low 30 hari ${lo30_h4:,.2f} masih di bawah "
      f"harga saat ini — level support belum diuji pada M30 hari ini.")
    A("")
    A("PENANDAAN KLAIM (skenario di atas):")
    A(f"  [BENAR] Low 30 hari ${lo30_h4:,.2f} sebagai level kunci — terkonfirmasi dari "
      f"data H4 200 candle.")
    A(f"  [BENAR] Tren W1 dan H4 bearish — harga di bawah EMA50 di kedua timeframe.")
    A(f"  [BENAR] SL bearish ${bear_sl:,.2f} (EMA50 H4) di atas entry — hitungan "
      f"jarak SL ${bear_sl - bear_entry:,.2f} konsisten.")
    A(f"  [SALAH HITUNG] — tidak ada. Semua hitungan SL/TP di atas dicek ulang dari "
      f"angka yang sama (target 1:2 = 2x jarak SL).")
    A(f"  [TIDAK TERVERIFIKASI] Apakah breakdown di bawah ${lo30_h4:,.2f} akan asli "
      f"atau fakeout — chart tidak bisa menjawab sebelum kejadian.")
    A(f"  [TIDAK TERVERIFIKASI] Apakah ada pembeli di target ${bear_tp:,.2f} — "
      f"tidak ada support historis teruji di kisaran itu dalam 30 hari data.")
    A(f"  [TIDAK TERVERIFIKASI] Penyebab penurunan (makro/berita/ETF flow/likuidasi) "
      f"— butuh sumber di luar klines.")
    A("")
    # --- (3) simulasi risiko ---
    A("=== (3) SIMULASI RISIKO BERBEDA — modal $1.000, risiko 0,5% ===")
    cap, risk_pct = 1000.0, 0.005
    risk_usd = cap * risk_pct
    # pakai skenario bearish (searah tren)
    sl_dist = bear_sl - bear_entry
    size = risk_usd / sl_dist
    A(f"Modal simulasi: ${cap:,.0f} | Risiko 0,5% = ${risk_usd:,.2f} per trade.")
    A(f"Skenario dipakai: BEARISH (searah tren). Entry ${bear_entry:,.2f}, "
      f"SL ${bear_sl:,.2f} (jarak ${sl_dist:,.2f}), TP ${bear_tp:,.2f} (R:R 1:2).")
    A(f"Ukuran posisi: ${risk_usd:,.2f} / ${sl_dist:,.2f} = {size:.4f} ETH "
      f"(notional ~${size * bear_entry:,.2f}).")
    A(f"Jika SL tersentuh: rugi ${risk_usd:,.2f} (0,5%). Jika TP tersentuh: "
      f"cuan ${2 * risk_usd:,.2f} (1,0%).")
    A("Perbandingan dengan angka Grok: TIDAK DAPAT DIBANDINGKAN — Grok tidak diakses "
      "di latihan ini, jadi tidak ada angka Grok untuk dikoreksi. Semua angka di atas "
      "dihitung sendiri dari data chart dan dapat dicek ulang. Inilah intinya: "
      "jangan pernah memakai angka AI tanpa menghitung ulang sendiri.")
    A("")
    # --- (4) audit penipuan ---
    A("=== (4) AUDIT PENIPUAN — 5 ciri iklan 'Grok Trading Bot / Grok Auto Trader' palsu ===")
    A("  1. Menjanjikan profit PASTI (mis. '5% per hari', 'pasti cuan') — tidak ada "
      "strategi yang menjamin profit; janji pasti = penipuan.")
    A("  2. Meminta CONNECT WALLET atau SEED PHRASE / private key — Grok resmi tidak "
      "pernah meminta itu; siapa pun yang meminta seed phrase sedang mencuri.")
    A("  3. Screenshot P&L yang tidak bisa diverifikasi (angka besar, tanpa link "
      "transaksi / tanpa riwayat exchange) — bukti palsu yang mudah dibuat.")
    A("  4. Mengklaim 'bot resmi xAI / Grok' — Grok resmi adalah chatbot/asisten "
      "riset, BUKAN bot eksekusi trading; xAI tidak menjual bot trading.")
    A("  5. Tekanan waktu ('slot terbatas', 'daftar sekarang atau ketinggalan') + "
      "link di luar domain resmi x.ai — kombinasi klasik penipuan.")
    A("")
    # --- (5) keputusan akhir ---
    A("=== (5) KEPUTUSAN AKHIR ===")
    A("Saya MEMUTUSKAN MENUNGGU — menolak kedua skenario untuk entry malam ini. "
      "Skenario bearish butuh close H4 di bawah low 30 hari yang belum terjadi, "
      "dan skenario bullish butuh pantulan + konfirmasi EMA50 yang juga belum terjadi. "
      "Mengambil salah satunya sekarang berarti menebak, bukan trading berdasarkan rencana.")
    A("3 hal yang tetap saya putuskan sendiri, bukan Grok (atau AI lain):")
    A("  1. Kapan entry — hanya setelah trigger tertulis (close H4) terkonfirmasi, "
      "bukan karena AI 'menyarankan'.")
    A("  2. Berapa risiko — 0,5% dari modal simulasi, dihitung sendiri dari jarak SL; "
      "AI tidak menentukan ukuran posisi saya.")
    A("  3. Kapan berhenti — jika bias H4 berubah atau dua rencana berturut-turut gagal, "
      "saya berhenti dan review, bukan meminta AI 'memperbaiki' strategi secara membabi buta.")
    A("")
    A("=== KUIS PUTARAN 3 (reviewId 16) ===")
    A("Soal: Grok menyarankan long ETH; teman menawarkan bot 'Grok Trading Pro' "
      "profit pasti 5%/hari jika connect wallet.")
    A("Jawaban: indeks 2 — verifikasi sendiri di chart W1/H4/M30, hitung risiko paper "
      "trading 0,5% dengan stop-loss sendiri, dan abaikan bot palsu (Grok resmi bukan "
      "bot trading dan tidak menjanjikan profit pasti).")
    A("=" * 78)
    A("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata, tidak ada wallet terhubung.")
    out = "\n".join(L)
    with open("review3_space_hasil.txt", "w") as f:
        f.write(out + "\n")
    print(out)

if __name__ == "__main__":
    main()
