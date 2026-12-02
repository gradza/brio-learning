# Backtest Own-Method v2 — modul exit R/S + Fibonacci sebagai pembanding v1.1

Per 25 Nov 2026. Entry/screening/SL/sizing SAMA PERSIS dengan v1.1; yang
berbeda HANYA modul exit. Jendela dan data SAMA dengan v1.1 (klines Binance
asli Jan 2024–Okt 2025, 15 simbol, walk-forward IS 2024 / OOS 2025).
Paper/ledger saja — tidak ada real trading.

## 0. Ringkasan eksekutif

- **Verifikasi reproduksi v1.1: LULUS.** Control run memakai kode asli
  `backtest.py` + `own_rules.py` (SCORE_MIN=4, TP1_R=1.5) mereproduksi
  `backtest_results_v1.1.json` secara eksak: 69 entry identik
  (entry_ts + simbol sama semua), selisih outcome maks 0,000R, IS +0,330R,
  OOS +0,104R — sama persis dengan file tersimpan.
- **TEMUAN PENTING — angka v1.1 tersimpan ternyata OVERSTATEMENT.**
  `backtest.py` membukukan separuh pertama di TP1 sebagai +1,0R, padahal
  TP1 v1.1 = 1,5R × 50% = **+0,75R** (nilai +1,0R adalah sisa v1.0 yang
  TP1-nya 2R; rumus outcome tidak pernah diperbarui saat grid mengubah
  TP1_R ke 1,5). Semua 30 trade yang kena TP1 kelebihan catat +0,25R.
  **v1.1 yang benar: IS +0,219R (bukan +0,330R), OOS −0,001R (bukan
  +0,104R), ALL +0,120R (bukan +0,229R), PF OOS 0,999, fee-adj OOS
  −0,018/−0,036R.** Artinya: v1.1 TIDAK lolos kriteria gridnya sendiri
  (OOS avg R > 0) bila dihitung dengan benar — tidak ada satu pun kombinasi
  grid yang lolos. Status "LANJUT BERSYARAT" v1.1 harus ditinjau ulang;
  forward test kini menjadi satu-satunya validasi. Detail + bukti di §2.
  File `backtest.py` TIDAK diubah di sini (di luar scope tugas ini);
  koreksi ini dilaporkan ke parent untuk diperbaiki.
- **Tidak ada sub-varian yang jelas lebih baik dari v1.1 (terkoreksi).**
  Semua angka OOS ≈ 0 dengan t-stat < 0,5 — noise semua.
- **v2 yang dipilih: D2** (TP1 1,5R 50% + sisa exit retrace Fib 0,618 dari
  entry→extreme, atau TP2 Fib 161,8%, atau SL-BE). Alasan di §7. Catatan
  jujur: **D2 tidak terbukti lebih baik dari v1.1** — keduanya tidak
  berbeda signifikan secara statistik; D2 didaftarkan sebagai pembanding,
  bukan sebagai perbaikan.

## 1. Setup

- Entry: skor konfluensi ≥4, bias D1, zona H4, CHoCH + reversal + volume
  15M, SL = zona − 0,25×ATR(14) 1H, risiko 0,5%/trade, maks 4 posisi,
  kill-switch −2R/hari, timeout 7 hari — identik v1.1.
- Perbandingan apel-ke-apel: 69 entry kontrol v1.1 disimulasikan ulang di
  tiap varian; hanya exit yang berbeda. Interaksi portofolio
  (kill-switch, maks paralel) TIDAK disimulasikan ulang per varian —
  keduanya sudah diterapkan sekali saat entry kontrol dibangkitkan.
- Konvensi: SL menang tie (konservatif); setelah TP1, SL-BE menang tie
  vs TP2; exit_price dicatat sebagai close candle (konvensi v1) dengan
  exit_level terpisah; fee dilaporkan terpisah (0,02%/0,04% round-trip).
- Kode: `v2_backtest.py` (stdlib saja; memakai ulang `own_rules.py` dan
  fungsi `load_series`/`metrics`/`fee_adjusted` dari `backtest.py` v1).
  Akuntansi varian memakai **+0,75R** untuk separuh pertama di TP1 1,5R
  (benar), bukan +1,0R (bug v1 — lihat §2).

## 2. Koreksi akuntansi v1.1 (temuan selama verifikasi)

**Bug.** Di `backtest.py` (dan docstring-nya: "After TP1 (2R): 50% closed
(+1R realised)"), pembukuan TP1 masih memakai nilai v1.0:

- `realised_day[today] += 1.0` saat TP1 kena;
- outcome `tp1_tp2` = `1.0 + 0.5*r2`, `tp1_sl_be` = `1.0`,
  `tp1_timeout` = `1.0 + 0.5*signed`.

Untuk TP1 = 1,5R, separuh pertama = 0,5 × 1,5R = **0,75R**, bukan 1,0R.
Setiap trade yang kena TP1 kelebihan catat **+0,25R**.

**Bukti.** Trade pertama kontrol (ARB long): entry 1,5807, risk 0,1050439,
TP2 1,895375 → r2 = 2,9957. File tersimpan mencatat outcome 2,4978 =
1,0 + 0,5×2,9957. Yang benar: 0,75 + 0,5×2,9957 = **2,2478**.
Pola yang sama pada semua 30 trade TP1-hit (tp1_tp2 10, tp1_sl_be 14,
tp1_timeout 6) — selisih tepat −0,25R per trade, total −7,50R.

**Apakah entry ikut berubah? TIDAK.** Kill-switch tidak pernah memblokir
entry di run kontrol (tidak ada `blocked_killswitch` di diagnostik) dan
maks-paralel tidak pernah mengikat. Dicek event-per-event per hari WIB:
keputusan kill-switch identik untuk ke-69 entry di bawah kedua pembukuan,
dan tidak ada hari yang berubah status kill-nya. Durasi posisi tidak
tergantung pada R yang dibukukan. Jadi 69 entry SAMA di bawah pembukuan
benar; hanya outcome yang berubah.

**Angka v1.1 terkoreksi** (file `control_v11_corrected.json`):

| | IS 2024 | OOS 2025 | ALL |
|---|---|---|---|
| avg R tersimpan (bug) | +0,330 | +0,104 | +0,229 |
| **avg R terkoreksi** | **+0,219** | **−0,001** | **+0,120** |
| PF terkoreksi | 1,415 | 0,999 | 1,221 |
| MDD terkoreksi | 4,49R | 4,50R | 7,89R |
| fee-adj OOS terkoreksi (0,02% / 0,04%) | — | −0,018 / −0,036 | — |
| t-stat | 0,93 | −0,00 | 0,72 |

**Implikasi.** (a) v1.1 OOS sebenarnya ≈ 0 (fee-adj negatif) — v1.1
sendiri belum terbukti; (b) grid 8 kombinasi: di bawah pembukuan benar
TIDAK ADA kombinasi yang lolos kriteria OOS > 0 (pemenang grid pun
−0,001R); (c) perbandingan v1 vs v2 di laporan ini memakai v1.1
**terkoreksi** sebagai pembanding yang adil — membandingkan varian
(pembukuan benar) dengan angka tersimpan (overstatement) akan menghukum
varian secara tidak adil.

## 3. Definisi sub-varian (METHOD-PLAN v2 §1) + interpretasi

Semua varian: SL v1.1 tetap aktif sebagai pengaman (menang tie-break),
timeout 7 hari tetap berlaku. R = |entry − SL|.

- **A — TP di R/S terdekat**: seluruh posisi keluar di level R/S terdekat
  (long: swing high H4 pertama di atas entry; short: swing low H4 pertama
  di bawah entry; swing = fractal 5 H4, terkonfirmasi per entry, level
  tetap sejak entry). Bila jarak R/S < 0,5R, trade tidak diambil.
- **B — Kombo "mana dulu"**: split 50/50; separuh pertama keluar di mana
  dulu antara TP1 1,5R dan R/S terdekat; separuh kedua di satunya; SL →
  breakeven setelah separuh pertama. (Catatan: METHOD-PLAN v2 §1 menulis
  "TP1 v1 (2R)" — itu sisa v1.0; v1.1 TP1 = 1,5R, sesuai spesifikasi
  tugas. Tidak ada aturan skip <0,5R untuk B — spesifikasi hanya
  menetapkannya untuk A.)
- **C1 — TP Fib extension 1,272**: TP1 = ext 127,2% dari leg H4 (50%),
  TP2 = ext 161,8% (50%). Breakeven setelah TP1.
- **C2 — TP Fib extension 1,618 sebagai TP1**: TP1 = ext 161,8% (50%),
  TP2 = ext 261,8% (50%). Breakeven setelah TP1.
- **D1 — Exit retrace Fib 0,5**: TP1 = 1,5R (50%). Sisa: keluar saat
  close 15M retrace ke Fib 0,5 dari gerakan entry → titik tertinggi/
  terendah sejak entry (termasuk candle entry), ATAU TP2 Fib 161,8% bila
  kena duluan, ATAU SL-BE. Timeout 7 hari.
- **D2 — Exit retrace Fib 0,618**: sama seperti D1 dengan level 0,618.
- **B+D1** (gabungan): separuh pertama seperti B; sisa seperti D1.
- **C1+D1** (gabungan): TP1 seperti C1; sisa seperti D1.
- **A-alt / B-alt** (diagnostik, BUKAN varian §1, tidak eligible dipilih):
  level R/S = swing H4 TERAKHIR terbentuk di atas/bawah entry (bukan
  terdekat menurut harga). Dicantumkan karena definisi literal A
  ternyata degeneratif (lihat §5).

**Interpretasi yang dipilih (ambiguitas dicatat).**
1. "Swing high pertama di atas entry" dibaca sebagai **terdekat menurut
   harga** (level terendah di atas entry) — sesuai frasa "level R/S
   terdekat" di §1. Konsekuensinya terlihat di §5: fractal-5 H4 sangat
   rapat sehingga level terdekat hampir selalu berada dalam 0,5R.
2. Level R/S hanya memakai swing yang **terkonfirmasi per entry**
   (indeks ≤ H4-terakhir-tutup − 2, tanpa lookahead) dan **tetap**
   (tidak diperbarui saat swing baru terbentuk).
3. Urutan dalam satu candle untuk D (konservatif, cermin v1): SL-BE dulu,
   lalu TP2 (sentuhan limit), lalu retrace (close). Untuk B setelah
   separuh pertama: SL-BE dulu, lalu target kedua.
4. C1/C2: target Fib diukur dari pullback extreme persis seperti TP2 v1
   (`pullback_low ± ext × leg`). Guard "TP1 Fib di belakang entry" tidak
   pernah terpicu pada 69 entry (0 kasus).
5. Retrace D diukur dari close 15M terhadap Fib entry → extreme berjalan
   sejak entry; dievaluasi tiap close candle setelah TP1 (termasuk candle
   yang sama dengan TP1, cermin continuation v1).

## 4. Tabel perbandingan semua sub-varian

Metrik putusan = **OOS (Jan–Okt 2025)**. t-stat = mean R / SE (n kecil,
semua < |1| kecuali A-alt).

| Varian | n (IS/OOS) | avg R ALL | avg R IS | **avg R OOS** | PF OOS | WR OOS | MDD OOS | t OOS | fee-adj OOS 0,02% / 0,04% |
|---|---|---|---|---|---|---|---|---|---|
| **v1.1 tersimpan (bug)** | 69 (38/31) | +0,229 | +0,330 | +0,104 | 1,185 | 41,9% | 3,64R | 0,41 | +0,087 / +0,069 |
| **v1.1 terkoreksi** | 69 (38/31) | **+0,120** | **+0,219** | **−0,001** | 0,999 | 41,9% | 4,50R | −0,00 | −0,018 / −0,036 |
| A | 14 (10/4) | −0,056 | −0,199 | +0,301 | 2,204 | 75,0% | 1,00R | 0,69 | +0,216 / +0,132 |
| B | 69 (38/31) | +0,025 | +0,027 | +0,022 | 1,228 | 90,3% | 1,00R | 0,29 | +0,004 / −0,014 |
| C1 | 69 (38/31) | −0,025 | +0,059 | −0,127 | 0,825 | 25,8% | 8,11R | −0,43 | −0,145 / −0,162 |
| C2 | 68 (38/30) | −0,006 | +0,183 | −0,247 | 0,685 | 20,0% | 10,00R | −0,85 | −0,265 / −0,283 |
| D1 | 69 (38/31) | +0,091 | +0,155 | +0,012 | 1,021 | 41,9% | 3,89R | 0,05 | −0,006 / −0,024 |
| **D2 (v2 terpilih)** | 69 (38/31) | **+0,114** | **+0,190** | **+0,019** | 1,034 | 41,9% | 3,89R | 0,08 | +0,002 / −0,016 |
| B+D1 | 69 (38/31) | +0,026 | +0,033 | +0,006 | 1,060 | 90,3% | 1,00R | 0,08 | — |
| C1+D1 | 69 (38/31) | −0,033 | +0,052 | −0,148 | 0,797 | 25,8% | 8,16R | −0,51 | — |
| A-alt (diagnostik) | 54 (29/25) | −0,244 | −0,070 | −0,445 | 0,414 | 24,0% | 12,48R | −2,08 | — |
| B-alt (diagnostik) | 69 (38/31) | +0,027 | +0,056 | −0,009 | 0,979 | 54,8% | 3,45R | −0,05 | — |

Per-alasan-exit (ALL / OOS):
- v1.1 terkoreksi: sl 37/17, tp1_tp2 10/3, tp1_sl_be 14/8, tp1_timeout 6/2,
  timeout 2/1.
- A: rs_tp 7/3, sl 7/1; **terbuang 55 trade karena R/S < 0,5R**.
- B: first_be 54/26, first_rs_second_tp1 6/2, sl 9/3. Separuh pertama
  keluar di R/S pada 60/69 trade — TP1 tidak pernah lebih dekat dari R/S.
- C1: sl 47/22, tp1_tp2 10/4, tp1_sl_be 4/1, tp1_timeout 2/1, timeout 6/3.
- C2: sl 49/23, tp1_tp2 5/1, tp1_sl_be 3/1, tp1_timeout 2/1, timeout 9/4;
  1 trade tidak tertutup dalam data (AVAX short 30 Okt 2025, dikeluarkan).
- D1: sl 37/17, tp1_retrace 20/9, tp1_tp2 7/2, tp1_sl_be 1/1,
  tp1_timeout 2/1, timeout 2/1.
- D2: sl 37/17, tp1_retrace 17/8, tp1_tp2 9/3, tp1_sl_be 1/1,
  tp1_timeout 3/1, timeout 2/1.
- B+D1: sl 3 OOS, first_be/retrace campuran (WR OOS 90,3%).
- C1+D1: sl 22 OOS, tp1_tp2 2, tp1_retrace 3, tp1_timeout 1, timeout 3.

## 5. Analisis per varian

**A — degeneratif menurut definisi literal.** Level R/S terdekat (fractal-5
H4) hampir selalu menempel entry: median jarak 0,10R, 55 dari 69 trade
< 0,5R sehingga terbuang; hanya 14 trade jalan (4 OOS). OOS +0,301R di
atas n=4 tidak ada artinya (t=0,69); IS-nya −0,199R. A gagal kriteria
n ≥ 30 (§2) dan tidak bisa dipilih. Pelajaran: definisi "R/S terdekat"
dengan fractal-5 terlalu rapat untuk dipakai sebagai target — butuh
definisi level yang lebih bermakna (mis. swing berorde lebih tinggi atau
leg high) bila ide ini mau diuji lagi.

**B — win rate 90% yang menipu.** Karena R/S terdekat hampir selalu
< TP1 1,5R, separuh pertama keluar di R/S dengan keuntungan debu (median
0,10R; 55 dari 69 outcome total ≤ 0,1R). Sisa posisi lalu hampir selalu
kena SL-BE (54/69). Hasil: WR OOS 90,3% tapi avg R OOS hanya +0,022R dan
fee-adj OOS 0,04% NEGATIF (−0,014R). B menukar semua upside (TP2
3–4R di v1.1) dengan kepastian untung kecil. PF OOS 1,228 memang ≥ v1.1,
tapi itu PF dari kemenangan-kemenangan debu — bukan bukti keunggulan.

**C1/C2 — target Fib terlalu jauh.** TP1 di ext 127,2%/161,8% lebih jauh
dari TP1 1,5R, sehingga jauh lebih sedikit trade mencapai partial: SL
naik dari 37 (v1.1) menjadi 47 (C1) / 49 (C2); WR OOS jatuh ke 25,8% /
20,0%; OOS −0,127R / −0,247R; MDD OOS membengkak ke 8,11R / 10,00R.
IS pun lebih buruk dari v1.1 (+0,059/+0,183 vs +0,219). Arah konsisten
IS→OOS: target Fib extension sebagai TP1 merugikan.

**D1/D2 — retrace trailing: mengunci receh, memotong runner.**
Mekanisme (perbandingan trade-per-trade vs v1.1 terkoreksi): retrace exit
mengubah 17 (D2) / 20 (D1) sisa posisi — sebagian besar dari BE (0R)
menjadi sisa kecil positif (D2: rata-rata sisa 0,74R, median 0,69R,
rentang 0,39–1,73R). Tapi ia juga memotong para runner yang menopang
return v1.1: contoh OOS — UNI timeout 2,76R → retrace 1,07R (−1,69R);
LTC IS TP2 2,86R → retrace 1,06R (−1,81R); SOL IS timeout 2,76R →
1,40R (−1,36R). Bersih: D2 vs v1.1 terkoreksi = IS −1,08R, OOS +0,62R,
ALL −0,46R. D2 (0,618) sedikit lebih baik dari D1 (0,5) di semua periode
(ALL +0,114 vs +0,091; OOS +0,019 vs +0,012) karena level retrace yang
lebih dalam memberi ruang bernapas lebih lama sebelum keluar.

**Gabungan.** B+D1 OOS +0,006R (lebih buruk dari B +0,022 maupun D1
+0,012 — dua komponen lemah tidak saling memperbaiki). C1+D1 OOS −0,148R
(lebih buruk dari kedua komponennya). Tidak ada gabungan yang menjanjikan.

**Diagnostik A-alt/B-alt.** Level R/S = swing TERAKHIR (bukan terdekat):
A-alt OOS −0,445R, PF 0,414, MDD 12,48R, t=−2,08 — satu-satunya hasil
yang mendekati signifikan, dan arahnya NEGATIF. B-alt OOS −0,009R.
Jadi ide exit R/S gagal di bawah KEDUA definisi level yang diuji — bukan
sekadar artefak definisi "terdekat".

## 6. Perbandingan langsung v1.1 (terkoreksi) vs D2 (v2 terpilih)

| | v1.1 terkoreksi | D2 | Selisih |
|---|---|---|---|
| avg R ALL (n=69) | +0,120 | +0,114 | −0,006R |
| avg R IS (n=38) | +0,219 | +0,190 | −0,029R |
| avg R OOS (n=31) | −0,001 | +0,019 | **+0,020R** |
| PF ALL / IS / OOS | 1,221 / 1,415 / 0,999 | 1,209 / 1,361 / 1,034 | ≈ sama |
| Win rate OOS | 41,9% | 41,9% | 0 |
| MDD OOS | 4,50R | 3,89R | −0,61R (lebih baik) |
| MDD ALL | 7,89R | 7,89R | 0 |
| fee-adj OOS 0,02% / 0,04% | −0,018 / −0,036 | +0,002 / −0,016 | sedikit lebih baik |
| t-stat OOS | −0,00 | 0,08 | — |

Yang sama: 69 entry identik, 37 SL identik (SL tidak berubah), TP1 1,5R
identik. Yang berbeda: hanya 30 trade yang kena TP1 — pada 17 di
antaranya (D2) sisa posisi keluar via retrace, bukan via TP2/BE/timeout.
Hold rata-rata OOS: 47,1 jam (v1.1) vs 39,0 jam (D2) — retrace keluar
lebih cepat.

## 7. Putusan — v2 = D2 (dengan catatan jujur)

**Dipilih: D2** — TP1 1,5R (50%, sama seperti v1.1); sisa 50% keluar saat
close 15M retrace ke Fib 0,618 dari entry → extreme berjalan sejak entry,
atau TP2 Fib 161,8% bila kena duluan, atau SL-breakeven; timeout 7 hari;
SL v1.1 tetap.

**Alasan (kriteria METHOD-PLAN v2 §2, diterapkan pada v1.1 terkoreksi):**
1. Avg R ALL tertinggi di antara semua varian dengan n ≥ 30 (+0,114R),
   praktis seri dengan v1.1 terkoreksi (+0,120R; selisih 0,006R = noise).
2. OOS tertinggi kedua (+0,019R) — hanya B (+0,022R) di atasnya, selisih
   0,003R, murni noise (t 0,29 vs 0,08); sementara D2 jauh lebih baik
   dari B di IS (+0,190 vs +0,027) dan ALL (+0,114 vs +0,025). Memilih B
   atas dasar selisih OOS 0,003R sambil mengabaikan selisih IS 0,163R
   adalah cherry-picking — persis data-snooping yang diperingatkan §2.
3. Konsisten IS→OOS: positif di kedua periode, PF > 1 di kedua periode
   (1,361 / 1,034) — satu-satunya varian selain B yang demikian, dan
   angkanya jauh lebih baik dari B.
4. PF OOS 1,034 ≥ v1.1 terkoreksi (0,999); MDD OOS 3,89R lebih baik dari
   v1.1 (4,50R), di dalam toleransi 20%; n=31 ≥ 30.
5. Paling setia sebagai pembanding: identik dengan v1.1 kecuali SATU
   modul (exit sisa posisi) — forward test mengisolasi tepat satu
   pertanyaan desain: apakah trailing berbasis struktur retrace mengalahkan
   TP2 Fib tetap?

**Catatan jujur (wajib dibaca).** D2 TIDAK terbukti lebih baik dari v1.1:
selisih OOS +0,020R dengan t-stat 0,08 adalah noise; selisih ALL −0,006R
juga noise. v2 = D2 adalah pembanding, bukan perbaikan. Lebih jauh lagi,
setelah koreksi §2, v1.1 sendiri OOS-nya ≈ 0 (fee-adj negatif) — jadi
forward test paralel v1.1 vs D2 kini menguji dua sistem yang backtest-nya
sama-sama belum terbukti, bukan menguji "penantang" melawan "juara yang
terbukti". **Caveat data-snooping:** OOS 2025 dipakai untuk MEMILIH di
antara 8 varian + 2 gabungan + 2 diagnostik; angka OOS varian terpilih
bersifat optimistis. Forward test 1 minggu adalah validasi sebenarnya.
Bila forward test D2 avg R ≤ 0 atau jelas di bawah v1.1, hentikan D2.

**Yang TIDAK dipilih dan kenapa:** A (n=14, gagal n ≥ 30; definisi
degeneratif); B (expectancy ~0, kemenangan debu, fee-adj negatif);
C1/C2 (negatif OOS, MDD membengkak); B+D1 / C1+D1 (lebih buruk dari
komponennya); A-alt/B-alt (diagnostik saja; A-alt jelas negatif).

## 8. Keterbatasan

- n kecil (31 OOS): semua putusan berada dalam noise; CI tumpang tindih
  lebar. Aturan 30 trade terpenuhi minimal.
- Perbandingan varian memakai entry kontrol yang sama; interaksi
  portofolio per varian tidak disimulasikan ulang (dijelaskan §1).
- Tanpa slippage; fill di close candle konfirmasi (optimistis, sama
  seperti backtest v1/MK). Fee dihitung terpisah, bukan dalam outcome.
- Crash 20–21 Nov 2026 di luar jendela (aturan Melatix terpenuhi).
- Scanner live memakai data OKX (bukan Binance) — selisih feed mungkin
  menggeser sinyal vs backtest.

## 9. File

- `v2_backtest.py` — kode backtest (kontrol + 6 varian §1 + 2 gabungan +
  2 diagnostik).
- `v2_backtest_results.json` — metrik IS/OOS + fee + alasan-exit + daftar
  trade tiap varian; blok `verification_v11_reproduction`,
  `correction_v11_accounting`, `interpretations`.
- `control_v11_repro.json` — hasil control run (reproduksi eksak v1.1).
- `control_v11_corrected.json` — 69 trade kontrol dengan outcome
  terkoreksi (−0,25R per trade TP1-hit).
- `own_method_v2_scan.py` — scanner live (modul exit D2), `README.md`.
- `BACKTEST-REPORT.md` — laporan ini.
- `METHOD-PLAN.md` §3 + §5 — tabel hasil + varian terpilih.

## 10. Tindak lanjut untuk parent

1. **Perbaiki `backtest.py` v1**: ubah pembukuan separuh pertama TP1 dari
   1,0R menjadi `0.5 * TP1_R` (0,75R untuk v1.1) di keempat tempat
   (`realised_day`, `tp1_tp2`, `tp1_sl_be`, `tp1_timeout`) + docstring;
   jalankan ulang grid — kemungkinan TIDAK ADA kombinasi yang lolos
   kriteria OOS > 0, sehingga status v1.1 dan rencana forward test-nya
   perlu diputuskan ulang oleh Melatix.
2. Daftarkan v2 = D2 ke Space "Uji Metode Trading" + cron forward test
   15 menit paralel v1.1 + evaluasi 2 Des 2026 22:00 WIB (di luar scope
   tugas ini — tidak dilakukan di sini).
3. Bila ide exit R/S mau diuji lagi, definisikan ulang levelnya dulu
   (swing orde lebih tinggi / leg high) — definisi fractal-5 terdekat
   terbukti degeneratif.
