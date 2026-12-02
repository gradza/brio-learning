# LAPORAN BACKTEST CRT — Candle Range Theory (6 kombinasi)

**Tanggal:** 29 Nov 2026 | **Status:** BACKTEST SELESAI — semua kombinasi GAGAL target
**Spec:** brief parent 29 Nov 2026 14:32 WIB (disetujui Melatix "gpp backtest skrg") +
`STUDY.md` — pra-daftar, tidak diubah selama backtest
**Data:** Binance UM klines, dipakai ulang dari own-method-v3/engine_v3
(monthly zips, `data/klines/`); 15 simbol; walk-forward IS 2024 / OOS Jan–Okt 2025;
fee 0,04% dilaporkan terpisah
**Kode + hasil:** `crt/backtest/` — `crt_engine.py`, `crt_runner.py`,
`verify_trade.py`, `crt_results.json` (27.246 trade tertutup + 13 open_left)

**Konteks singkat:** CRT = model 3 candle (C1 range, C2 sweep satu sisi + close
kembali di dalam range, C3 distribusi ke ujung berlawanan) = ICT Power of Three
per candle, dipopulerkan Romeo (RomeoTPT); BUKAN konsep resmi ICT. Post X yang
memicu studi ini hanya berisi hype "katanya win rate 99% lol" + video — klaim
itu TIDAK terverifikasi dan dibantah balasan di post itu sendiri (lihat STUDY.md §1).

---

## 1. Ringkasan eksekutif

- **0 dari 6 kombinasi lolos target pra-daftar** (OOS avg R ≥ +0,10R, PF ≥ 1,2,
  n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0).
- **Yang paling dekat: CRT-5 (daily/1H)** — OOS **+0,067R, PF 1,176, n=540,
  fee-adj +0,054** — tapi gagal 3 bar sekaligus: avg R < 0,10, PF < 1,2, dan
  **IS −0,084R (t=−2,35, signifikan negatif)**. Seluruh profit OOS-nya berasal
  dari 10 trade teratas (+38,5R dari total +36,2R); di luar itu avg R −0,004.
- **CRT-3 (TP midpoint) paling dekat breakeven** — OOS −0,009R, PF 0,968,
  WR 71,4%, tapi fee-adj −0,049 (negatif setelah biaya) dan IS hanya +0,005.
- **CRT-4 (entry agresif) paling buruk dan paling berbahaya** — OOS −0,087R,
  PF 0,880, t=−3,34 (signifikan negatif), MDD OOS **402R (≈ 201% ekuitas —
  akun hipotetis bangkrut)**, WR hanya 27,0%.
- **Filter premium/discount (CRT-2) TIDAK membantu** — avg R OOS sama dengan
  base (−0,046 vs −0,045) dengan n −18%.
- **Sweep-cap 40% (CRT-6) justru MERUGIKAN** — OOS −0,075 vs base −0,045.
  Sweep dalam ternyata BUKAN sumber kerugian (lihat §5.4).
- **CRT dengan C1 = setiap candle 4H ternyata SANGAT sering** — CRT-1
  7,43 trade/hari OOS (CRT-4: 14,14/hari). Ini bukan metode "jarang-tapi-akurat";
  frekuensinya setara atau di atas MK Test #1. Hanya CRT-5 yang mendekati
  jarang (1,78/hari).
- **Temuan struktural (§5.1):** dari semua sweep satu sisi, mayoritas adalah
  **breakout (57,3% di 4H; 59,0% di daily)**, bukan CRT (42,7% / 41,0%).
  Premis "sweep lalu balik" kalah lawan "sweep lalu lanjut" di data ini.
- **Drawdown semua varian 4H dalam** — MDD OOS 123–164R (61–82% ekuitas) untuk
  CRT-1/2/6; bahkan CRT-3 yang paling kalem 55R (28%).

---

## 2. Tabel hasil (IS 2024 / OOS Jan–Okt 2025)

Target pra-daftar: OOS avg R ≥ +0,10 **dan** PF ≥ 1,2 **dan** n ≥ 30 **dan** fee-adj 0,04% > 0 **dan** IS avg R > 0.

| Kombinasi | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | OOS MDD | fee-adj 0,04% | sinyal/hari OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|
| CRT-1 base 4H/15M FVG, TP ujung | −0,034 (2795) | −0,045 | 0,900 | 2256 | 55,1% | −1,96 | 143,4R | −0,075 | 7,43 | GAGAL |
| CRT-2 base + filter premium/discount | −0,059 (2260) | −0,046 | 0,906 | 1854 | 50,5% | −1,72 | 122,8R | −0,082 | 6,10 | GAGAL |
| CRT-3 base, TP midpoint/EQ | +0,005 (2053) | −0,009 | 0,968 | 1627 | 71,4% | −0,48 | 55,2R | −0,049 | 5,35 | GAGAL |
| CRT-4 entry agresif retest level | −0,049 (5105) | −0,087 | 0,880 | 4289 | 27,0% | −3,34 | 402,0R | −0,138 | 14,14 | GAGAL |
| CRT-5 C1 daily, entry 1H | −0,084 (629) | +0,067 | 1,176 | 540 | 56,5% | +1,47 | 34,3R | +0,054 | 1,78 | GAGAL (IS < 0, avgR, PF) |
| CRT-6 base + skip sweep > 40% | −0,049 (2102) | −0,075 | 0,847 | 1736 | 50,4% | −2,71 | 163,7R | −0,105 | 5,71 | GAGAL |

Catatan: t-stat dan MDD bukan bagian dari target pra-daftar — ditampilkan sebagai
konteks kekuatan bukti. MDD = max drawdown kronologis dalam R (pada risk 0,5%/trade,
MDD 143R ≈ 72% ekuitas; MDD CRT-4 402R ≈ 201% — akun hipotetis habis). Ekuitas akhir
OOS (start 100, risk 0,5%): CRT-1 49,6; CRT-2 57,2; CRT-3 92,5; CRT-4 −87,4
(negatif); CRT-5 118,1; CRT-6 34,7.

Alasan exit OOS (TP / SL / timeout 48 jam):

| Kombinasi | TP | SL | Timeout |
|---|---|---|---|
| CRT-1 | 1233 | 1002 | 21 |
| CRT-2 | 930 | 910 | 14 |
| CRT-3 | 1161 | 466 | 0 |
| CRT-4 | 1129 | 3131 | 29 |
| CRT-5 | 233 | 191 | 116 (21,5%!) |
| CRT-6 | 868 | 850 | 18 |

---

## 3. Rekomendasi forward test

**Tidak ada kombinasi yang direkomendasikan untuk forward test.**

- **CRT-5** adalah satu-satunya yang OOS-nya positif, tapi buktinya lemah di
  semua sisi: IS signifikan negatif (−0,084R, t=−2,35), OOS t=1,47 (tidak
  signifikan), seluruh profit OOS dari 10 trade teratas (ex-top-10 avg R
  −0,004), dan 116 dari 540 exit OOS (21,5%) adalah timeout — dari timeout
  itu saja +39,5R, melebihi total OOS +36,2R. Artinya "profit" CRT-5 bukan
  dari mekanisme CRT (TP di ujung C1), melainkan dari drift 48 jam +
  segelintir outlier. Forward test CRT-5 tidak direkomendasikan dalam bentuk
  ini; bila Melatix tetap ingin mengujinya, perlakukan sebagai slot
  eksperimental dengan jendela panjang, bukan kandidat utama.
- **CRT-3** (TP midpoint) adalah yang paling "sehat" secara risiko (MDD
  terkecil, WR 71%), tapi avg R-nya praktis nol sebelum biaya dan negatif
  setelah biaya (−0,049). Tidak ada edge yang bisa di-forward-test.
- **CRT-4 dilarang untuk forward test** dalam bentuk ini: MDD 402R (bangkrut),
  t=−3,34 signifikan negatif di OOS, WR 27%. Entry agresif di level sweep
  tanpa konfirmasi CHoCH/FVG adalah resep kena SL beruntun (73% SL).
- **CRT-1/2/6** gagal di kedua periode dengan t-stat negatif — tidak ada
  alasan forward test.

---

## 4. Perbandingan pra-daftar

### 4.1 Efek filter premium/discount (CRT-1 → CRT-2, berpasangan)

| | OOS avg R | OOS n | Sinyal/hari OOS |
|---|---|---|---|
| CRT-1 (tanpa filter) | −0,045 | 2256 | 7,43 |
| CRT-2 (+ filter PD) | −0,046 | 1854 | 6,10 |

Filter PD memangkas 2.799 setup (semua setup yang close C2-nya di sisi
range yang "salah") dan n −18%, tapi avg R **tidak berubah** (−0,045 →
−0,046) dan IS malah memburuk (−0,034 → −0,059). Sebagai filter dia tidak
menambah nilai — sama seperti filter 1H di T2-5, aturan tambahan ini hanya
mengurangi frekuensi tanpa memperbaiki kualitas. **Vonis: filter PD tidak
direkomendasikan.**

### 4.2 TP ujung vs TP midpoint (CRT-1 → CRT-3)

| | OOS avg R | OOS WR | TP_R median yang ditawarkan | Rata-rata win OOS | MDD OOS |
|---|---|---|---|---|---|
| CRT-1 (TP ujung C1) | −0,045 | 55,1% | 0,779 | +0,728R | 143,4R |
| CRT-3 (TP EQ 50%) | −0,009 | 71,4% | 0,345 | +0,388R | 55,2R |

TP midpoint menukar ukuran win dengan frekuensi win: WR naik 55% → 71%,
tapi win rata-rata menyusut +0,73R → +0,39R, sementara loss tetap −1,0R.
Aritmetikanya: 0,71 × 0,39 ≈ 0,28 vs 0,29 × 1,0 = 0,29 — praktis impas
sebelum biaya, kalah setelah biaya. TP midpoint juga membuat 3.307 setup
tidak valid (entry FVG di luar EQ → TP di bawah entry untuk long) dan
menyingkat hold (rata-rata 1,9 jam vs 5,3 jam) sehingga MDD jauh lebih
kecil. **Vonis: TP midpoint adalah versi yang paling tidak buruk, tapi
tetap bukan edge.**

### 4.3 Entry agresif vs entry konfirmasi (CRT-1 → CRT-4)

| | OOS avg R | OOS WR | TP_R median | Sinyal/hari OOS | MDD OOS |
|---|---|---|---|---|---|
| CRT-1 (CHoCH+FVG) | −0,045 | 55,1% | 0,779 | 7,43 | 143,4R |
| CRT-4 (retest langsung) | −0,087 | 27,0% | 2,628 | 14,14 | 402,0R |

Entry agresif menggandakan frekuensi (semua 14.181 setup langsung jadi
pending; 9.402 fill) tapi WR runtuh ke 27%: level yang di-sweep ternyata
lebih sering ditembus lagi daripada menahan. TP_R median 2,63R tidak
menyelamatkan — 73% trade kena SL penuh. **Ini bukti langsung untuk
aturan STUDY.md §2.2 poin 3 ("sweep bukan entry; reversal-nya yang
ditrade") — dan bukti bahwa bahkan DENGAN konfirmasi pun CRT-1 tetap
negatif, jadi masalahnya bukan (hanya) di entry.**

### 4.4 4H vs daily (CRT-1 → CRT-5)

| | OOS avg R | OOS n | IS avg R | Timeout OOS | Sinyal/hari OOS |
|---|---|---|---|---|---|
| CRT-1 (4H/15M) | −0,045 | 2256 | −0,034 | 21 (0,9%) | 7,43 |
| CRT-5 (daily/1H) | +0,067 | 540 | −0,084 | 116 (21,5%) | 1,78 |

Daily lebih jarang dan OOS-nya positif, tapi IS-nya negatif signifikan —
**rezim berbalik**: 2024 (IS, uptrend kuat) CRT daily merugi, 2025 (OOS)
untung tipis. Pola yang sama dengan B-5d di T2-5 (IS ex-top-10 negatif).
Ditambah timeout 21,5% (target ujung daily sering tidak tercapai dalam
48 jam) dan konsentrasi outlier (§5.3), CRT-5 tidak bisa dipercaya sebagai
pemenang. **Vonis: daily bukan penyelamat; inkonsistensi IS/OOS adalah
sinyal bahaya, bukan noise yang bisa diabaikan.**

### 4.5 Sweep-cap 40% (CRT-1 → CRT-6)

CRT-6 membuang 3.906 setup dengan sweep > 40% range — dan hasilnya
**memburuk** (OOS −0,045 → −0,075; PF 0,900 → 0,847; t −1,96 → −2,71).
Sweep dalam ternyata relatif LEBIH BAIK daripada sweep dangkal di data ini
(median kedalaman sweep setup valid 23,7% range; bucket >40% berisi 4.456
dari 17.062 setup valid). Aturan "skip sweep >40%" dari literatur CRT
tidak berlaku di universe crypto ini — bila ada yang di-skip, seharusnya
sweep dangkal, bukan sweep dalam (hipotesis lanjutan, belum diuji).

---

## 5. Temuan diagnostik

### 5.1 Corong (funnel) — kebanyakan sweep BUKAN CRT

Klasifikasi C2 untuk semua candle C1 kandidat di window (15 simbol):

**4H** (60.285 kandidat): CRT valid 17.062 (28,3%) · breakout (sweep lalu
close di luar) 22.921 (38,0%) · inside bar 10.592 · kedua sisi tersapu
6.868 · sweep terlalu dangkal (< 0,05 ATR) 2.842.
Dari 39.983 sweep satu sisi: **CRT 42,7% vs breakout 57,3%.**

**Daily** (10.035 kandidat): CRT valid 2.800 (27,9%) · breakout 4.027 ·
inside 1.701 · kedua sisi 1.053 · dangkal 454. Dari 6.827 sweep satu sisi:
**CRT 41,0% vs breakout 59,0%.**

Distribusi kedalaman sweep (setup valid 4H, % dari range C1): median
23,7%, p10 8,0%, p90 65,0%; bucket 0–10% 2.707 · 10–20% 4.489 · 20–30%
3.228 · 30–40% 2.182 · >40% 4.456 (26,1% setup valid sweep-nya dalam).

**Implikasi:** premis inti CRT — "setelah sweep, harga balik ke ujung
berlawanan" — kalah lawan realita di data ini: sweep lebih sering
**melanjutkan** (breakout) daripada berbalik. CRT adalah fade terhadap
mayoritas perilaku sweep. Ini konsisten dengan hasil negatif semua varian.

Funnel per kombinasi (total IS+OOS; setup = CRT valid yang lolos filter
dan tidak terblokir posisi terbuka):

| Kombinasi | Setup | Pending | Fill | Expired | Cancelled | Tanpa CHoCH/FVG di C3 | Skip posisi terbuka |
|---|---|---|---|---|---|---|---|
| CRT-1 | 14.361 | 8.017 | 5.054 | 2.904 | 59 | 6.041 | 7.374 |
| CRT-2 | 11.955 | 6.653 | 4.115 | 2.483 | 55 | 5.208 | 6.524 |
| CRT-3 | 16.301 | 6.112 | 3.680 | 2.366 | 66 | 6.882 | 2.067 |
| CRT-4 | 14.181 | 14.181 | 9.402 | 4.779 | 0 | — | 9.723 |
| CRT-5 | 2.383 | 1.678 | 1.169 | 471 | 38 | 666 | 1.075 |
| CRT-6 | 11.030 | 6.111 | 3.839 | 2.221 | 51 | 4.714 | 5.796 |

Catatan funnel:
- 42% setup valid (6.041/14.361 di CRT-1) **tidak pernah** menghasilkan
  CHoCH+FVG di dalam C3 — entry konfirmasi adalah filter yang ketat.
- 36% pending (2.904/8.017) expired tanpa fill dalam 1 candle 4H.
- Cancelled kecil (51–66 per varian 4H; 0 di CRT-4) — lihat §7 A-C5
  (koreksi: cancelled hanya mungkin bila FVG terbentuk di bawah ekstrem
  wick).
- CRT-3 punya skip posisi terbuka jauh lebih sedikit (2.067 vs 7.374)
  karena hold-nya pendek (1,9 jam) — posisi cepat selesai, slot cepat
  kosong lagi.

### 5.2 Distribusi TP_R yang ditawarkan — win kecil, loss penuh

TP_R = jarak entry→TP dibagi risk (entry→SL):

| Kombinasi | TP_R median OOS | p10 | p90 | Rata-rata | Maks |
|---|---|---|---|---|---|
| CRT-1 | 0,779 | 0,181 | 2,285 | 1,39 | 232,7 |
| CRT-2 | 0,925 | 0,315 | 2,429 | 1,73 | 232,7 |
| CRT-3 | 0,345 | 0,061 | 1,264 | 0,91 | 160,5 |
| CRT-4 | 2,628 | 1,159 | 5,982 | 3,17 | 26,1 |
| CRT-5 | 1,036 | 0,239 | 2,836 | 1,49 | 46,0 |
| CRT-6 | 0,898 | 0,223 | 2,439 | 1,46 | 181,0 |

Median TP_R CRT-1 hanya 0,78R: **lebih dari separuh trade menawarkan
kurang dari 1R** — menang pun tidak menutup satu kekalahan penuh. Inilah
aritmetika di balik WR 55% yang tetap merugi. TP_R maksimum 232,7R adalah
kasus risk mikroskopis (FVG terbentuk persis di atas wick; risk ≈ 0) —
27 trade CRT-1 punya TP_R > 10. Outlier-outlier ini menggelembungkan
rata-rata (1,39 vs median 0,78) dan menutupi kelemahan basis (lihat §5.3).

### 5.3 Konsentrasi outlier — semua varian rapuh

| Kombinasi | OOS total R | 10 trade teratas | Ex-top-10 avg R |
|---|---|---|---|
| CRT-1 | −100,79 | +71,71 | **−0,077** (lebih buruk dari −0,045) |
| CRT-2 | −85,57 | +67,58 | −0,083 |
| CRT-3 | −14,96 | +39,75 | −0,034 |
| CRT-4 | −374,89 | +103,30 | −0,112 |
| CRT-5 | **+36,17** | **+38,46 (106% dari total!)** | **−0,004** |
| CRT-6 | −130,66 | +71,71 | −0,117 |

Tidak ada varian yang kokoh: di luar 10 trade teratas, SEMUA varian
negatif, termasuk CRT-5 (yang "menang" hanya karena 10 trade itu).
Trade terbesar CRT-1: AVAX long +15,54R (entry 9 Apr 2025 03:45 UTC —
hari reversal crash tarif; TP 17,179 kena). Satu hari seperti itu tidak
bisa direncanakan.

### 5.4 Per simbol (OOS avg R) — tidak ada simbol yang konsisten menang

| Simbol | CRT-1 | CRT-2 | CRT-3 | CRT-4 | CRT-5 | CRT-6 |
|---|---|---|---|---|---|---|
| BTC | −0,072 | −0,094 | −0,042 | −0,093 | −0,050 | −0,114 |
| ETH | −0,182 | −0,240 | −0,004 | +0,059 | +0,059 | −0,231 |
| SOL | −0,004 | +0,001 | +0,059 | −0,263 | +0,133 | −0,102 |
| XRP | −0,025 | −0,014 | −0,034 | −0,227 | −0,007 | −0,041 |
| DOGE | −0,052 | −0,064 | +0,041 | +0,075 | +0,219 | −0,035 |
| ADA | −0,062 | −0,058 | +0,057 | −0,040 | −0,076 | −0,027 |
| LINK | −0,038 | −0,001 | −0,077 | −0,074 | +0,224 | −0,017 |
| AVAX | +0,104 | +0,087 | +0,096 | −0,287 | −0,168 | +0,110 |
| LTC | −0,102 | −0,114 | −0,092 | −0,064 | −0,072 | −0,230 |
| DOT | +0,200 | +0,253 | +0,085 | −0,126 | +0,227 | +0,190 |
| NEAR | −0,051 | −0,034 | −0,006 | −0,186 | −0,052 | −0,101 |
| ATOM | −0,259 | −0,243 | −0,122 | −0,089 | −0,122 | −0,296 |
| UNI | −0,075 | −0,103 | −0,094 | +0,157 | −0,161 | −0,177 |
| ARB | +0,031 | +0,068 | +0,119 | +0,152 | +0,323 | +0,029 |
| OP | −0,102 | −0,109 | −0,153 | −0,310 | −0,268 | −0,134 |

ATOM negatif di semua 6 varian; DOT positif di 5 dari 6 (tapi didorong
outlier +9,01R / +5,96R). Tidak ada simbol yang lolos di semua varian —
tidak ada "universe yang lebih baik" yang bisa diselamatkan dari sini
tanpa data-snooping.

Ex-top-10 MC (NEAR, ATOM, UNI, ARB, OP) vs top-10 MC, OOS avg R:
CRT-1 −0,093 vs −0,021; CRT-2 −0,086 vs −0,026; CRT-3 −0,049 vs +0,009;
CRT-4 −0,059 vs −0,102; CRT-5 **+0,112 vs +0,046** (satu-satunya varian
di mana luar-top-10 lebih baik — didorong ARB +0,323 dan OP +0,268, dan
tetap rapuh per §5.3); CRT-6 −0,137 vs −0,046. Secara umum CRT bekerja
lebih buruk di luar top-10 MC — sejalan dengan temuan Test #1 dan T2-5.

### 5.5 Timeout 48 jam — menangkap drift, bukan edge CRT

- CRT-1/2/3/6: timeout jarang (0–21 trade OOS) dan kecil pengaruhnya.
- **CRT-5: 116 timeout OOS (21,5%), rata-rata +0,34R, total +39,46R —
  LEBIH BESAR dari total OOS +36,17R.** Tanpa timeout, CRT-5 OOS negatif.
  Timeout di sini bukan "trade CRT yang berhasil" — ini posisi yang tidak
  mencapai TP ujung daily dalam 48 jam lalu ditutup di harga pasar yang
  kebetulan lebih tinggi (drift naik 2025). Trade timeout terbesar:
  OP short +8,79R (timeout, bukan TP).
- **CRT-4: 29 timeout OOS, rata-rata +1,64R, total +47,57R** — lagi-lagi
  timeout menyelamatkan sebagian kerugian, tapi total tetap −374,89R.
- Pelajaran yang sama seperti sensitivitas timeout T2-5: force close 48 jam
  kadang memanen drift yang menguntungkan, tapi itu bukan bukti metode —
  dan di CRT-4 bahkan drift sebesar itu tidak cukup menutup kerugian inti.

### 5.6 Frekuensi — CRT (C1 = semua candle) bukan metode jarang

Sinyal/hari OOS: CRT-1 7,43 · CRT-2 6,10 · CRT-3 5,35 · CRT-4 14,14 ·
CRT-5 1,78 · CRT-6 5,71. Dengan C1 = setiap candle 4H, CRT adalah metode
frekuensi TINGGI — 5–7 trade/hari untuk 15 simbol gabungan, jauh di atas
T2-5 N-5b (1,09/hari) dan di atas ambang "jarang-tapi-akurat" Melatix.
Bila CRT mau diuji lagi dengan klaim "jarang", C1 harus dibatasi ke
candle jam kunci saja (01:00/05:00/09:00/13:00 NY) — itu pun masih ~67%
dari semua candle 4H, jadi pengurangan frekuensinya terbatas. Frekuensi
bukan penyebab gagalnya CRT (hasilnya negatif di semua frekuensi), tapi
ini meluruskan ekspektasi: CRT versi ini adalah mesin sinyal harian,
bukan sniper reversal.

---

## 6. Sanity check (hand-check 3 trade vs candle mentah)

Tiga trade CRT-1 OOS dipilih acak (seed 29; 1 TP, 1 SL, 1 timeout) dan
diverifikasi baris-per-baris terhadap candle mentah dengan
`verify_trade.py` (klines dimuat ulang dari zip, independen dari precompute
engine). **Ketiganya cocok persis** — C1/C2 (sweep satu sisi ≥ 0,05 ATR +
close di dalam range), CHoCH + FVG (entry = near edge FVG terbaru yang
belum terisi), candle fill pertama yang menyentuh entry, dan candle exit
(TP/SL/timeout) + aritmetika outcome_R:

1. **ARB long TP +0,3747R** (26 Jul 2025): C1 08:00 [0,4452, 0,4513];
   C2 12:00 sweep low 0,4425 (kedalaman 0,0027 = 44% range, ≥ min 0,00080),
   close 0,45 di dalam; CHoCH 16:15 (close 0,4505 di atas swing high
   terakhir); FVG bull terbentuk, entry 0,4486; fill 16:45 (low 0,4485);
   TP 0,4513 kena 18:15 (high 0,4514).
2. **ETH long SL −1,0R** (20–21 Mar 2025): C1 12:00 [1964,95, 2009,74];
   C2 16:00 sweep low 1951,15 (kedalaman 13,8 = 31% range), close 1974,10
   di dalam; CHoCH 20:30; entry FVG 1977,64; fill 20:45; SL 1946,27 kena
   21 Mar 12:30 (low 1932,0).
3. **AVAX long timeout +1,4079R** (28 Feb–2 Mar 2025): C1 00:00
   [20,524, 22,6] (candle turun besar); C2 04:00 sweep low 20,201
   (kedalaman 0,323 = 16% range), close 20,613 di dalam; CHoCH 08:45;
   pending 09:00 (FVG terbentuk satu candle setelah CHoCH — sesuai
   desain); entry 20,919; fill 10:30; TP 22,6 TIDAK tercapai, SL 20,1505
   TIDAK kena; timeout 48 jam di close 2 Mar 10:30 @ 22,001.

Tidak ditemukan lookahead (semua keputusan memakai candle yang sudah
close; fill hanya pada candle setelah pending dibuat), kesalahan level,
atau fill yang mustahil. Engine dinyatakan benar. (Satu temuan verifikasi:
`tp_r` di record dibulatkan 3 desimal sementara `outcome_R` dihitung dari
presisi penuh lalu dibulatkan 4 desimal — selisih pembulatan 0,0003 pada
trade #1; `outcome_R` adalah yang otoritatif.)

---

## 7. Asumsi & tafsir tambahan (di luar brief — semua didokumentasikan)

| # | Asumsi/tafsir | Catatan |
|---|---|---|
| A-C1 | CHoCH = close LTF menembus swing high/low terakhir yang terkonfirmasi (fractal-5, indeks ≤ k−2) — definisi harfiah brief, TANPA syarat lower-low/higher-high, hammer/engulfing, atau volume seperti `own_rules.choch_and_reversal`. | CHoCH di sini lebih longgar dari definisi ICT penuh; versi yang lebih ketat akan menghasilkan LEBIH SEDIKIT trade, bukan hasil yang lebih baik secara otomatis. |
| A-C2 | Swing yang ditembus harus terbentuk selama C2 atau C3 (indeks swing ≥ indeks LTF pertama C2) — level basi dari sebelum C2 tidak dihitung. | Mencegah CHoCH dari swing high/low lama yang tidak terkait sweep. |
| A-C3 | FVG entry harus terbentuk SETELAH C2 close (form_i di dalam jendela C3) dan belum terisi penuh saat pending dibuat; dipakai FVG terbaru yang memenuhi syarat. | FVG yang terbentuk selama C2 (saat sweep masih berjalan) tidak dihitung. |
| A-C4 | Timestamp fill/exit = close-time candle tempat kejadian (ts + tf_ms). Periode IS/OOS memakai entry_ts (fill). | Konsisten dengan konvensi T2-5/v3. |
| A-C5 | **KOREKSI dari perkiraan awal:** cancelled (wick C2 tertembus sebelum fill) ternyata MUNGKIN terjadi — 51–66 kasus per varian 4H — bila FVG terbentuk DI BAWAH ekstrem wick (entry < wick), sehingga candle bisa menembus wick tanpa menyentuh entry. Untuk CRT-4 (entry = level sweep) cancelled mustahil secara struktural (0 kasus) karena entry selalu di antara harga dan wick. | Perkiraan "cancelled ≈ 0" di docstring engine terbukti salah untuk kasus tepi ini; angka di laporan ini yang benar. |
| A-C6 | Satu posisi per simbol per kombinasi; setup yang C2-nya close saat posisi masih terbuka di-skip. Tidak ada cap max-open (brief tidak menyebutkannya). | Skip posisi terbuka besar di CRT-1 (7.374) karena hold 5–6 jam × frekuensi tinggi. |
| A-C7 | Timeout 48 jam dicek pada close candle: bila candle yang close-nya ≥ entry_ts + 48 jam tidak kena TP/SL, tutup di harga close candle itu (force close). | Sama seperti T2-5. |
| A-D1 | Data: semua 15 simbol tersedia penuh (4H/15M/1H/1D, Des 2023–Okt 2025). Satu-satunya yang hilang: 2 arsip 1D ARB Jan–Feb 2023 (warmup saja, tidak memengaruhi window; ARB 1D dimulai Mar 2023 — ATR(14) sudah terdefinisi jauh sebelum Jan 2024). | Tidak ada simbol unevaluable. |
| A-D2 | Fill limit dimodelkan pada harga limit (bukan harga gap) — sedikit optimistis saat gap; standar backtest. | Sama seperti T2-5. |

**Batasan yang masih terbuka:**
- Seleksi pemenang memakai OOS → angka pemenang optimistis (data-snooping);
  di sini tidak ada pemenang, jadi caveat ini tidak mengubah vonis.
- Definisi CHoCH yang longgar (A-C1) berarti hasil ini adalah batas ATAS
  frekuensi CRT versi konfirmasi — versi ketat (hammer/engulfing + volume)
  akan lebih jarang dengan n lebih kecil, dan tidak ada alasan mengharapkan
  avg R membaik secara material mengingat basisnya negatif di kedua periode.
- C1 "semua candle" adalah pilihan pra-daftar; varian C1 "hanya jam kunci"
  belum diuji (lihat §8).

---

## 8. Vonis akhir

- **CRT sebagai paket (6 kombinasi): TIDAK terbukti** — 0 dari 6 lolos target;
  5 dari 6 negatif di KEDUA periode (IS dan OOS); satu-satunya OOS positif
  (CRT-5) negatif signifikan di IS dan seluruh profitnya dari outlier +
  timeout.
- **Klaim "win rate 99%" dari post X terbantahkan secara empiris** — WR
  tertinggi di sini 71,4% (CRT-3) dengan avg R negatif; WR CRT-1 55% dengan
  avg R −0,045. Win rate tanpa ukuran win adalah angka kosong, persis
  seperti kata balasan di post itu sendiri.
- **Rekomendasi: JANGAN forward test CRT dalam 6 bentuk ini.** Bila Melatix
  tetap ingin melanjutkan CRT, kandidat yang paling masuk akal untuk
  penelitian lanjutan (bukan forward test langsung):
  1. CRT-5 dengan batasan lebih ketat (mis. C1 daily HANYA bila searah bias
     daily/weekly + timeout lebih panjang dari 48 jam, mengingat 21,5%
     timeout) — tapi ingat IS-nya negatif signifikan; ini taruhan melawan
     bukti, bukan kelanjutan bukti.
  2. Varian C1 "hanya jam kunci" (01:00/05:00/09:00/13:00 NY) — belum diuji;
     frekuensi turun, tapi tidak ada alasan kuat avg R akan membaik.
  3. CRT sebagai FILTER/konfirmasi di dalam metode lain (mis. entry Delivery
     T2-5 sudah memakai logika yang sama) — bukan sebagai metode mandiri.
- **Tidak direkomendasikan:** CRT-4 (bangkrut), CRT-2 (filter PD tidak
  berguna), CRT-6 (sweep-cap merugikan), CRT-1 (basis negatif di kedua
  periode dengan MDD 143R).
- Temuan ini KONSISTEN dengan satu-satunya uji kuantitatif sebelumnya yang
  ditemukan di studi (ProEA: varian terdekat, 108 versi/7 market, tidak ada
  edge setelah biaya) — dua pengujian independen yang berbeda kini sepakat:
  **CRT tidak punya edge yang terukur di data ini.**
