# STUDY — CRT (Candle Range Theory)

**Tanggal studi:** 29 Nov 2026
**Diminta oleh:** Melatix, chat Trading Kripto, 29 Nov 2026 ~14:19 WIB
**Status:** studi selesai; BELUM di-backtest, BELUM forward test.

## 1. Sumber — post X yang diminta

- Post: https://x.com/foodloss_otoko/status/2126390091677577480
- Akun: @foodloss_otoko (べーた), Jepang.
- **X langsung TIDAK bisa dibaca** (x.com 403 bot wall, sama seperti post Atif & HuffKi).
  Dibaca lewat TwStalker: https://twstalker.com/foodloss_otoko/status/2126390091677577480
- **Teks post (asli, Jepang):**
  > 最近、海外で話題になってるCRT（ローソク足の値幅を利用したトレード手法）
  > 勝率99％らしいｗｗ
  > ひとまず保存はしといたほうがいいね。
- **Terjemahan:** "Akhir-akhir ini CRT (metode trading yang memanfaatkan range candlestick)
  sedang ramai dibicarakan di luar negeri. Katanya win rate 99% lol.
  Sebaiknya disimpan dulu."
- Post ini **TIDAK berisi aturan metode sama sekali** — hanya hype + satu video
  (tautan t.co/zCMocvuzYc). Isi video TIDAK bisa ditranskrip dari TwStalker
  (hanya teks + gambar profil yang terbaca).
- **Balasan di post itu sendiri sudah skeptis:**
  - "yes, you can trade on it... Well, the fact that 99% is certainly not true"
  - "勝率99%は作れます。利確を浅く、損切りを置かなければ。問題は残りの1%で、
    うちのEAはゴールドで一晩に口座の29%を失いました。勝率より
    「1回の負けが何回分の勝ちを消すか」を見たいです。"
    ("Win rate 99% bisa dibuat — TP dangkal, tanpa SL. Masalahnya 1% sisanya;
    EA kami kehilangan 29% akun di gold dalam semalam. Yang perlu dilihat
    bukan win rate, tapi satu kekalahan menghapus berapa kemenangan.")
- **Kesimpulan soal klaim 99%:** hype, TIDAK terverifikasi, dan dibantah oleh
  balasan di post itu sendiri. Jangan pernah dipakai sebagai klaim.

## 2. Metode — dipelajari dari sumber kanonik + YouTube

Karena video post X tidak bisa ditranskrip, metode dipelajari dari sumber
CRT yang sama yang dirujuk video-video itu (semua sepakat soal inti model):

- GrandAlgo — "CRT Trading Strategy: Candle Range Theory Explained"
  https://grandalgo.com/blog/crt-trading-strategy-candle-range-theory
- Quantum Algo — "Candle Range Theory (CRT): Setup, Rules & Examples"
  https://www.quantum-algo.com/blog/guides/candle-range-theory-crt/
- The Inner Circle Traders — "ICT CRT Candle: What It Is and How to Use It"
  https://www.theinnercircletraders.com/ict-crt-candle/
- ProEA — "CRT Trading: Candle Range Theory in Three Candles, Animated"
  https://proea.app/en/blog/candle-range-theory
- YouTube — Trader Tips, "Best CRT Trading Strategy | Candle Range Theory Explained"
  (transkrip: https://youtubetotranscript.com/transcript?v=64tEe0HuciA)
- YouTube — The Candle Soup, "Candle Range Theory Explained and Simplified"
  (transkrip: https://youtubetotranscript.com/transcript?v=fTxgHgvvPCY)
- YouTube — "CRT Candle Range Theory Explained (Not an ICT Concept)"
  https://www.youtube.com/watch?v=fjs9b4ocwGk

### 2.1 Definisi

**CRT = Candle Range Theory.** Model 3 candle pada satu timeframe (HTF):

- **C1 — Range (akumulasi).** Satu candle yang sudah close; high & low-nya
  menjadi range. High = Candle Range High (CRH, buy-side liquidity),
  low = Candle Range Low (CRL, sell-side liquidity). Midpoint = Equilibrium (EQ, 50%).
- **C2 — Manipulation (sweep / turtle soup).** Candle berikutnya menembus
  SATU sisi range C1 (wick melewati high atau low), lalu **close kembali
  DI DALAM range C1**. Sweep = jebakan likuiditas (stop loss yang duduk
  di luar range ter-trigger, jadi bahan bakar institusi).
- **C3 — Distribution.** Candle berikutnya bergerak ke sisi BERLAWANAN
  dari sweep — menuju ujung range C1 yang lain, kadang menembusnya.

Ini adalah **ICT Power of Three (AMD: Accumulation–Manipulation–Distribution)**
dengan satuan candle, bukan sesi. Dipopulerkan di X oleh trader **Romeo
(RomeoTPT)**. Peringatan dari salah satu video YouTube: **CRT BUKAN konsep
resmi ICT/SMC** — ide turunan/independen; jangan dikacaukan dengan FVG,
Order Block, Liquidity, PO3/AMD milik ICT.

### 2.2 Aturan baku (yang disepakati semua sumber)

1. C2 HARUS menembus satu sisi DAN close kembali di dalam range C1.
   - C2 close DI LUAR range = breakout, BUKAN CRT — setup batal.
   - C2 tidak pernah keluar range = inside bar, BUKAN CRT.
   - C2 menembus KEDUA sisi = tidak ada arah (proea: bukan CRT).
   - Yang memutuskan hanya **close C2 pada timeframe-nya sendiri** —
     close-close 15M di dalam C2 4H yang masih terbuka tidak memutuskan apa-apa.
2. Arah: C2 sweep low C1 → bullish, target high C1. C2 sweep high C1 →
   bearish, target low C1.
3. **Jangan entry saat sweep berlangsung.** Sweep bukan entry; reversal-nya
   yang ditrade. Masuk saat sweep sudah gagal (close kembali di dalam).
4. **SL di luar wick sweep C2** (+ buffer kecil). Bila harga menembus lagi
   wick itu, model salah.
5. **TP: midpoint (EQ 50%) untuk partial, ujung berlawanan C1 untuk penuh.**
   Bila C3 close menembus ujung C1 dengan displacement, sisanya bisa di-trail;
   bila mentok di ujung, ambil.
6. **Filter premium/discount:** bearish CRT hanya valid bila close C2 di
   zona premium (di atas EQ 50%); bullish CRT hanya bila close C2 di zona
   discount (di bawah EQ 50%). Tujuannya R:R — short dari harga mahal,
   long dari harga murah.
7. **Kedalaman sweep:** bila wick menembus > ~40% dari range C1, SL jadi jauh
   dan midpoint jadi dekat — R:R rusak, skip. Sweep dalam juga sering berarti
   C1 bukan reference yang benar (pool stop yang sesungguhnya ada lebih jauh).
8. **Bias HTF di atasnya:** CRT tidak memberi arah sendiri. Sweep low 4H di
   dalam downtrend daily = countertrend — paling banter scalp sampai midpoint.
   Ambil CRT searah bias daily/weekly, atau terima hanya partial di EQ.

### 2.3 Pasangan timeframe (HTF baca pola, LTF entry)

Rasio kira-kira 16:1 — satu candle HTF berisi ~16 candle LTF.

| Baca pola di | Entry di | Hold tipikal |
|---|---|---|
| 4H | 15M | 4–12 jam |
| 1H | 5M | 1–4 jam |
| Daily | 1H | 1–3 hari |
| Weekly | 4H | 1–2 minggu |

Pasangan standar: **4H/15M**. Candle 4H yang penting adalah yang buka pada
jam kunci New York: **01:00, 05:00, 09:00, 13:00** (London open, overlap
London–New York, New York open). Untuk crypto, candle daily 00:00 UTC
adalah reference C1 yang bersih (reset funding/OI/hari bursa).
**Caveat jam (penting untuk crypto):** candle 4H Binance/Bybit buka
00:00/04:00/08:00 UTC = 20:00/00:00/04:00 New York — TIDAK sama dengan
batas candle 4H ICT. Sebelum backtest, putuskan jam mana yang dipakai;
jangan campur.

Pemetaan The Candle Soup (fraktal, untuk cari entry makin presisi):
monthly→daily, weekly→1H, daily→15M, 4H→5M, 1H→1M, 15M→15 detik
(15 detik TIDAK disarankan untuk entry).

### 2.4 Cara entry (3 model, dari yang paling advanced ke pemula)

1. **Turtle soup di C2 (advanced):** entry saat sweep C2 sedang terjadi /
   baru terbentuk — paling awal, paling berisiko.
2. **Order Block / CISD:** setelah C2 close di dalam range, tunggu
   displacement di LTF → CHoCH (Change of Character) / CISD (Change in
   State of Delivery) → retracement ke FVG atau Order Block yang terbentuk
   dari displacement itu → entry di FVG/OB, SL di luar ekstrem sweep.
   Ini entry standar versi ICT (theinnercircletraders).
3. **Market Structure Shift + breaker / OTE:** sama seperti (2), dengan
   breaker block atau Optimal Trade Entry sebagai zona entry.

Trader Tips menekankan: entry via FVG memberi harga lebih baik daripada
entry di break low/high C2 (breakout trading lebih berisiko).

### 2.5 Varian

- **CRT 3-candle standar** (di atas).
- **CRT + inside bar** (The Candle Soup): butuh >3 candle untuk bergerak
  dari satu ujung range ke ujung lain; beberapa candle terbentuk di dalam
  range C1 sebelum turtle soup. Diklaim probabilitas lebih tinggi, formasi
  lebih lama. Cocok untuk yang menunggu konfirmasi / pemula.
- **AMD multi-candle (bukan hitungan candle kaku):** yang penting struktur
  AMD-nya jelas — akumulasi (beberapa candle datar), manipulasi (sweep +
  close kembali di dalam), distribusi (candle-candle ke arah berlawanan).
  Jumlah candle tidak ditetapkan; "time is relative". Bisa juga hanya
  2 candle bila dilihat di LTF (AMD di dalam satu candle).

### 2.6 Kapan CRT gagal / kesalahan umum

- Melawan trend HTF (lihat §2.2 poin 8).
- C2 close di luar range (breakout) — bawa bias CRT melewati close itu.
- Sweep terlalu dalam (>40% range).
- Tidak ada shift struktur LTF — harga menusuk level lalu melayang kembali
  tanpa displacement / tanpa 15M close menembus lower high. Itu range,
  bukan manipulasi.
- Candle berita (CPI/FOMC): wick dibuat headline, bukan stop-run; C3
  tidak "berutang" apa-apa.
- CRT telanjang di tengah range, tanpa level institusional (PDH/PDL,
  session high/low, FVG, OB) = low-probability.
- Entry saat sweep berlangsung (belum gagal).
- Menargetkan wick C2 sebagai re-entry — wick itu sudah terpakai.
- Menahan target jauh di setiap trade — ujung C1 adalah "draw", kadang
  C3 hanya doji; ambil partial di midpoint.
- Menghitung sinyal yang sama 3x dengan nama berbeda (SFP 15M di dalam
  sweep 4H di dalam judas swing London = SATU event).

### 2.7 Hubungan dengan model lain (jangan double-count)

| Model | Hubungan dengan CRT |
|---|---|
| Power of Three / AMD | Sama bentuknya, satuan berbeda: sesi vs candle. CRT = PO3 per candle. |
| Turtle Soup (Raschke & Connors) | False breakout high/low lookback (20 hari), di-fade. C2 CRT = turtle soup pada range 1 candle. |
| Swing Failure Pattern (SFP) | Event C2 saja (wick keluar + close kembali). Setiap CRT mengandung SFP; tidak setiap SFP adalah CRT. |
| Judas swing | C2 pada level sesi (range Asia di-sweep 00:00–05:00 NY). |
| Liquidity sweep (umum) | Konsep yang sama, aplikasi lebih luas; CRT membingkainya per candle. |
| FVG / Order Block | BUKAN pesaing — CRT memberi urutan makro (arah + kapan sweep selesai), FVG/OB memberi zona entry mikro di fase Delivery. |
| MMXM | Mirip (seek-and-deliver), tapi MMXM = siklus market-maker luas; CRT terikat pada range satu candle HTF. |

### 2.8 Hubungan dengan metode yang sudah diuji Brio

- **T2-5 broad arm (B-5d dkk.) sudah satu keluarga dengan CRT:** sweep di
  level kunci → pola entry (FVG/OB/OTE) → SL di luar level yang di-sweep.
  Bedanya: reference T2-5 = 4H FVG / liquidity pool (swing fractal),
  reference CRT = high/low SATU candle HTF. Entry T2-5 (FVG/OB/OTE setelah
  sweep) = entry Delivery CRT (§2.4 poin 2–3).
- **T2-5 narrow arm (N-5b):** return ke 4H FVG lalu 15M FVG baru — juga
  sekerabat (FVG sebagai reference, bukan range candle).
- **MK (Test #2):** trend continuation via EMA21 — BUKAN reversal; CRT
  adalah kebalikannya secara filosofi (fade sweep, bukan ikut breakout).
- **Atif (PDF):** FVG 4H → return → FVG 15M baru — entry-nya mirip Delivery
  CRT, tapi tanpa syarat sweep.
- Implikasi: CRT BUKAN ide yang sepenuhnya baru bagi kita — ini varian
  reference-nya saja yang berbeda (1 candle vs FVG/pool). Bila T2-5
  forward test gagal, CRT kemungkinan besar menghadapi masalah yang sama
  (sweep di crypto 24/7 jauh lebih berisik daripada sesi forex).

## 3. Bukti yang ada — dan yang TIDAK ada

- **Tidak ada backtest kanonik CRT yang ditemukan** di sumber-sumber di atas.
  Semua sumber menjelaskan model + contoh cherry-picked (satu contoh BTC
  menang 3,5R di quantum-algo; satu contoh 5,28R di Candle Soup).
- **Satu-satunya klaim pengujian kuantitatif yang ditemukan — dan hasilnya
  NEGATIF:** ProEA menguji varian terdekat ("Fractal Model", versi textbook
  yang lebih ketat: + syarat CISD di LTF, deadline sampai C4): **"108
  versions, seven markets, no validated edge after costs."**
  ("108 versi, tujuh market, tidak ada edge tervalidasi setelah biaya.")
  Catatan jujur mereka: tes itu BUKAN aturan CRT halaman mereka persis
  (deadline C4 bukan C3, terima sweep dua sisi, dll.) — tapi ini tes
  terdekat yang ada, dan hasilnya nol setelah biaya.
- **Tidak ada peer-reviewed test** untuk varian CRT apa pun.
- Klaim "win rate 99%" dari post X = hype tanpa data; dibantah di balasan
  post itu sendiri (lihat §1).

## 4. Yang belum jelas / perlu diputuskan sebelum backtest

1. **C1 mana yang jadi reference?** "Candle apa saja bisa" (Trader Tips)
   vs "hanya candle di jam kunci" (quantum-algo) — ini titik diskresi
   terbesar. Backtest harus pre-register: semua candle 4H, atau hanya
   candle buka 01:00/05:00/09:00/13:00 NY (atau padanan UTC-nya di Binance).
2. **Sweep minimum:** seberapa jauh wick harus melewati range? (proea
   memakai ≥0,5 candle 15M rata-rata; quantum-algo tidak menetapkan angka.)
3. **Entry:** tunggu close C2 4H (formal, tapi makan sebagian besar move)
   atau entry di LTF shift saat C2 masih berjalan (praktis, tapi berisiko
   C2 akhirnya close di luar = breakout)?
4. **TP:** midpoint saja, ujung C1 saja, atau split (partial EQ + sisa di
   ujung)? Pilihan ini mengubah avg R secara material.
5. **Jam candle 4H crypto:** batas Binance (00/04/08 UTC) vs batas ICT
   (01/05/09 NY) — lihat §2.3.
6. **Timeout:** berapa lama C3 diberi waktu mencapai target? ProEA memakai
   deadline close C3 (1 candle); varian Fractal Model memakai C4.
   Tanpa deadline, "target akhirnya tercapai" menjadi klaim yang tidak
   bisa difalsifikasi.

## 5. Rencana backtest (usul, BELUM disetujui)

Bila Melatix menyetujui, pakai kerangka yang sama seperti T2-5 (supaya
hasilnya bisa dibandingkan):

- Universe: 15 simbol Binance yang sama (BTC, ETH, SOL, XRP, DOGE, ADA,
  LINK, AVAX, LTC, DOT, NEAR, ATOM, UNI, ARB, OP).
- Periode: IS 2024 / OOS Jan–Okt 2025, fee 0,04%.
- Kombinasi awal (usul): CRT 4H/15M entry FVG-vs-OB, TP EQ-vs-ujung C1,
  dengan/without filter premium-discount — 4–6 kombinasi, bukan 12.
- Target lolos (sama seperti T2-5): OOS avg R ≥ +0,10R, PF ≥ 1,2, n ≥ 30,
  fee-adj 0,04% > 0, IS avg R > 0.
- **Catatan timing:** T2-5 forward test masih berjalan sampai 2 Des 2026
  dan sejauh ini B-5d −14,92R (29 Nov 13:05 WIB) — keluarga sweep ini
  sedang tampil buruk secara live. Backtest CRT tetap berguna sebagai
  pembanding (apakah reference 1-candle lebih baik daripada reference
  FVG/pool), tapi jangan jadikan prioritas di atas evaluasi T2-5/Test #2.

## 6. Catatan lain

- Post lain di akun yang sama (@foodloss_otoko, BUKAN post yang di-link):
  "本物のトレンド転換を見極める方法" (cara membedakan reversal sungguhan):
  ① tunggu liquidity hunt di atas high terakhir → ② candle bearish besar
  break low terakhir dengan body (baru bicara reversal) → ③ tunggu
  retracement ke FVG hasil penurunan itu, short di sana (OB yang overlap
  = lebih diperhatikan), TP di low tempat likuiditas menumpuk. Prinsip:
  jangan counter-trade saat high terbentuk; konfirmasi dulu baru masuk.
  Ini BUKAN CRT — tapi satu keluarga (sweep → konfirmasi → entry FVG),
  dan cocok dengan deskripsi Melatix "CRT utk deteksi pembalikan arah".
  Dicatat di sini supaya tidak tertukar dengan post CRT yang di-link.
