# SENSITIVITAS TIMEOUT DI ATAS FILL WINDOW 4 JAM — T2-5 (fix 48 jam vs fix 72 jam vs fix 7 hari vs kondisional)

**Tanggal:** 29 Nov 2026 | **Status:** SELESAI — menunggu keputusan parent/user
**Latar:** Sensitivitas timeout 1 jam (SENSITIVITY-TIMEOUT.md) berjalan di atas konfigurasi backtest asli (fill window 1 jam), sementara forward test live T2-5 memakai fill window 4 jam. Pertanyaan yang dijawab di sini: apakah kesimpulan timeout itu bertahan di atas konfigurasi live — populasi trade yang BERBEDA (fill 4 jam = lebih banyak fill, lebih banyak trade timeout)?
**Kode + hasil:** `sensitivity_timeout_4h.py`, `sensitivity_timeout_4h.json`, `verify_timeout_4h.py` (di `fvg-backtest/`); `fvg_engine.py` TIDAK diubah (lihat §5).
**Metode:** HANYA fill window dan aturan timeout yang dimainkan. Fill window 4 jam = `E.FILL_WINDOW = 16` candle 15M, override runtime di runner saja. Entry/SL/TP dan semua aturan lain IDENTIK dengan backtest asli (REPORT.md / `fvg_results.json`). Baseline fix 48 jam @4h disalin dari `sensitivity_fillwindow.json` (@4h) DAN dihitung ulang sekali dengan engine — **identik trade-level pada 4/4 varian** (lihat §5). Target pra-daftar sama seperti sebelumnya: OOS avg R ≥ +0,10, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0. Data: Binance 15 simbol, IS 2024 / OOS Jan–Okt 2025, fee 0,04% dilaporkan terpisah.

**Aturan kondisional (pra-daftar, SAMA PERSIS seperti sensitivitas 1 jam, tidak diubah):** saat posisi mencapai 48 jam sejak fill tanpa kena TP/SL: (1) profit gate — R berjalan (close candle saat itu) > 0, bila tidak tutup di harga pasar; (2) tren masih searah — narrow: bias 4H (`compute_bias4h`) searah + close 15M di sisi benar EMA21-15M; broad: bias 4H searah + close di sisi benar swept level (long: di atas sweep low; short: di bawah sweep high). Lolos → perpanjang 24 jam; cek ulang tiap 24 jam; MAKSIMAL 2 perpanjangan (total maks 96 jam). TP/SL tetap aktif selama perpanjangan.

**Catatan penting soal cakupan:** angka 1 jam dan 4 jam TIDAK boleh dicampur. Populasi trade-nya berbeda (fill 4 jam = lebih banyak fill), jadi perbandingan antar fill window bukan paired — §4 membandingkan keduanya hanya sebagai cek konsistensi arah, bukan sebagai uji berpasangan. Laporan ini menjawab pertanyaan timeout di atas konfigurasi live 4 jam.

---

## 1. Tabel utama (per kombinasi × arm, fill window 4 jam)

`to` = timeout OOS (dan % dari n OOS). `cek/ext` = jumlah cek 48 jam / trade yang diperpanjang, OOS saja (angka IS+OOS ada di JSON). `exTop10` = avg R OOS tanpa 10 trade terbesar. MDD = OOS, dalam R.

| Kombinasi | Arm | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | fee-adj OOS | MDD OOS | to | cek/ext | exTop10 | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N-5b (PDF murni) | fix48 | +0,044 (439) | +0,205 | 1,310 | 408 | 32,8% | 2,34 | +0,170 | 23,2R | 27 (6,6%) | — | +0,135 | **LOLOS** |
| N-5b | fix72 | +0,077 (438) | +0,178 | 1,260 | 403 | 31,0% | 2,00 | +0,143 | 21,2R | 17 (4,2%) | — | +0,106 | **LOLOS** |
| N-5b | fix168 | +0,057 (435) | +0,225 | 1,327 | 396 | 31,1% | 2,44 | +0,191 | 14,0R | 4 (1,0%) | — | +0,154 | **LOLOS** |
| N-5b | kondisional | +0,047 (439) | +0,200 | 1,300 | 407 | 32,2% | 2,27 | +0,165 | 23,7R | 24 (5,9%) | 27/6 | +0,129 | **LOLOS** |
| N-5b+1H | fix48 | +0,099 (264) | +0,185 | 1,277 | 256 | 31,6% | 1,67 | +0,151 | 19,0R | 16 (6,2%) | — | +0,070 | **LOLOS** |
| N-5b+1H | fix72 | +0,112 (264) | +0,187 | 1,276 | 255 | 31,4% | 1,67 | +0,154 | 17,2R | 11 (4,3%) | — | +0,073 | **LOLOS** |
| N-5b+1H | fix168 | +0,090 (264) | **+0,258** | **1,379** | 251 | 31,9% | 2,21 | +0,225 | 14,0R | 2 (0,8%) | — | +0,144 | **LOLOS** |
| N-5b+1H | kondisional | +0,099 (264) | +0,168 | 1,249 | 256 | 30,5% | 1,51 | +0,134 | 19,1R | 14 (5,5%) | 16/4 | +0,053 | **LOLOS** |
| B-5d (OTE) | fix48 | +0,030 (1122) | +0,501 | 1,654 | 906 | 23,4% | 4,65 | +0,426 | 38,6R | 15 (1,7%) | — | +0,329 | **LOLOS** |
| B-5d | fix72 | +0,016 (1119) | +0,513 | 1,667 | 898 | 23,0% | 4,62 | +0,439 | 41,0R | 4 (0,4%) | — | +0,332 | **LOLOS** |
| B-5d | fix168 | +0,046 (1119) | +0,522 | 1,677 | 897 | 22,9% | 4,63 | +0,448 | 41,0R | 0 | — | +0,335 | **LOLOS** |
| B-5d | kondisional | +0,028 (1120) | +0,511 | 1,666 | 898 | 23,3% | 4,66 | +0,436 | 38,6R | 9 (1,0%) | 15/9 | +0,334 | **LOLOS** |
| B-5d+1H | fix48 | +0,001 (312) | +0,422 | 1,562 | 216 | 25,0% | 2,21 | +0,354 | 27,2R | 2 (0,9%) | — | +0,001 | **LOLOS** |
| B-5d+1H | fix72 | +0,029 (312) | +0,443 | 1,591 | 216 | 25,0% | 2,28 | +0,375 | 27,2R | 1 (0,5%) | — | +0,006 | **LOLOS** |
| B-5d+1H | fix168 | +0,063 (312) | +0,490 | 1,654 | 216 | 25,0% | 2,35 | +0,422 | 27,2R | 0 | — | +0,006 | **LOLOS** |
| B-5d+1H | kondisional | +0,029 (312) | +0,443 | 1,591 | 216 | 25,0% | 2,28 | +0,375 | 27,2R | 1 (0,5%) | 2/2 | +0,006 | **LOLOS** |

Semua 16 kombinasi × arm LOLOS target formal di atas fill 4 jam (berbeda dengan 1 jam, di mana kedua varian narrow GAGAL pada fix 48 jam) — tapi itu karena baseline 4 jam sendiri sudah lebih baik (SENSITIVITY-FILLWINDOW.md), bukan karena timeout.

---

## 2. Temuan

### 2.1 Kesimpulan 1 jam BERTAHAN di atas 4 jam — kondisional tetap tidak menambah nilai

- **Broad:** kondisional praktis identik dengan fix 72 jam — B-5d +0,511 vs +0,513; B-5d+1H +0,443 vs +0,443 (semua metrik OOS sama persis, lihat §2.4). Cek tren tidak menambah apa-apa di atas "tunggu 24 jam lagi". Sama seperti di 1 jam.
- **Narrow:** kondisional LEBIH BURUK dari baseline fix 48 jam — N-5b +0,200 vs +0,205 (Δ −0,005); N-5b+1H +0,168 vs +0,185 (Δ −0,017). PF juga turun di keduanya. Sama arahnya seperti di 1 jam (Δ −0,013 / −0,018).
- **Fix 7 hari adalah arm terbaik di semua 4 varian pada OOS avg R** (+0,225 / +0,258 / +0,522 / +0,490), tapi keuntungannya kecil untuk B-5d (+0,021 vs baseline) — sama seperti di 1 jam (+0,019). Tidak ada perubahan vonis di arm mana pun (semua sudah LOLOS di baseline 4 jam).

### 2.2 Dekomposisi paired (OOS): dari mana datangnya selisih total R?

Trade dipasangkan satu-per-satu vs baseline fix48@4h (kunci: simbol + entry_ts + arah). Selisih total R OOS dipecah menjadi (a) nasib trade timeout baseline di arm itu, dan (b) trade baseline yang HILANG di arm itu (tidak pernah terjadi karena posisi sebelumnya masih open dan memblokir sinyal berikutnya — efek frozen-interval). Tidak ada trade baru di arm mana pun.

| Kombinasi | Arm | Δ total R OOS vs fix48 | (a) nasib 27/16/15/2 trade timeout baseline | (b) trade baseline yang hilang (terblokir) |
|---|---|---|---|---|
| N-5b | fix72 | −12,27R | −9,27R (2 TP, 8 SL, 17 timeout) | 5 trade, −3,00R |
| N-5b | fix168 | +5,46R | +9,46R (12 TP, 11 SL, 4 timeout) | 12 trade, −4,00R |
| N-5b | kondisional | −2,50R | −3,50R (1 TP, 2 SL, 24 timeout) | 1 trade, +1,00R |
| N-5b+1H | fix72 | +0,50R | −0,50R (1 TP, 4 SL, 11 timeout) | 1 trade, +1,00R |
| N-5b+1H | fix168 | +17,51R | +12,51R (8 TP, 6 SL, 2 timeout) | 5 trade, +5,00R |
| N-5b+1H | kondisional | −4,34R | −4,34R (0 TP, 2 SL, 14 timeout) | 0 |
| B-5d | fix72 | +7,40R | −0,60R (6 TP, 5 SL, 4 timeout) | 8 trade, +8,00R |
| B-5d | fix168 | +14,85R | +5,85R (8 TP, 7 SL, 0 timeout) | 9 trade, +9,00R |
| B-5d | kondisional | +4,88R | −3,12R (3 TP, 3 SL, 9 timeout) | 8 trade, +8,00R |
| B-5d+1H | fix72 | +4,67R | +4,67R (1 TP, 1 timeout) | 0 |
| B-5d+1H | fix168 | +14,78R | +14,78R (2 TP) | 0 |
| B-5d+1H | kondisional | +4,67R | +4,67R (1 TP, 1 timeout) | 0 |

Kolom (b) dibaca seperti di laporan 1 jam: angka positif = trade yang hilang itu pecundang di baseline, sehingga tidak mengambilnya menguntungkan arm itu. Bacaan jujurnya:

- **Pada trade timeout itu sendiri (kolom a), menunggu lebih lama sebagian besar MERUGIKAN atau hampir netral.** Fix 72 jam kalah di 3 dari 4 varian (−9,27 / −0,50 / −0,60R); kondisional kalah di 3 dari 4 varian (−3,50 / −4,34 / −3,12R). Hanya fix 7 hari yang menang di keempatnya — dan kemenangannya didorong narrow (N-5b +9,46R dari 12 trade yang mencapai TP 3R; N-5b+1H +12,51R dari 8 trade yang mencapai TP 3R), sementara di broad hanya +5,85R.
- **Kenaikan avg R B-5d pada arm-arm timeout panjang sebagian besar berasal dari kolom (b): trade berikutnya yang tidak pernah terjadi.** Sama seperti di 1 jam — 8–9 sinyal berikutnya yang terblokir semuanya −1R di baseline (total −8 s.d. −9R). Itu bukan "penanganan timeout yang lebih baik", itu "lebih sedikit trade, dan yang terlewat kebetulan pecundang". Di sampel lain bisa sebaliknya.
- **B-5d kondisional IDENTIK dengan hasil 1 jam pada dekomposisi ini** — Δ total +4,88R, kolom (a) −3,12R (3 TP, 3 SL, 9 timeout), kolom (b) +8,00R — karena 9 trade yang diperpanjang di B-5d adalah 9 trade yang SAMA dengan di 1 jam (§2.3), dan satu-satunya trade timeout tambahan di 4 jam (ARB long 10 Sep, +6,47R) gagal cek tren di jam ke-48 dan ditutup dengan R yang sama persis seperti baseline (kontribusi 0 ke kolom a).

### 2.3 Anatomi trade yang diperpanjang (kondisional, OOS)

| Kombinasi | Dicek 48 jam | Diperpanjang | Hasil akhir perpanjangan | R saat cek → R akhir (mean) | Gagal cek pertama |
|---|---|---|---|---|---|
| N-5b | 27 | 6 (5× 1x, 1× 2x) | 1 TP, 2 SL, 3 timeout | +1,24 → +0,66 (−0,58/trade) | 17 tren + 4 profit gate |
| N-5b+1H | 16 | 4 (4× 1x) | 0 TP, 2 SL, 2 timeout | +0,84 → −0,25 (−1,09/trade) | 7 tren + 5 profit gate |
| B-5d | 15 | 9 (9× 1x, 0× 2x) | 3 TP, 3 SL, 3 timeout | +5,96 → +5,61 (−0,35/trade) | 6 tren, 0 profit gate |
| B-5d+1H | 2 | 2 (2× 1x) | 1 TP, 1 timeout | +6,55 → +8,88 (+2,33/trade) | 0 |

- **Trade timeout baseline di 1 jam adalah SUBSET dari trade timeout di 4 jam** (irisan 19/19, 12/12, 14/14, 2/2; tidak satu pun trade timeout 1 jam yang hilang di 4 jam). Trade timeout tambahan di 4 jam: N-5b 8 trade (semuanya positif, mean +0,95R), N-5b+1H 4 trade (semuanya positif, mean +0,63R), B-5d 1 trade (ARB long +6,47R). Konsisten dengan observasi awal: trade yang kena timeout cenderung sedang profit — dan fill yang datang belakangan (jam ke-2 s.d. ke-4) juga cenderung begitu.
- **Satu-satunya TP narrow dari perpanjangan di kedua sensitivitas ada di sini:** N-5b DOT short (25 Apr) — trade yang HANYA timeout di 4 jam — diperpanjang lalu mencapai TP 3R (§3, trade #3). Tanpa trade itu, anatomi narrow 4 jam identik dengan 1 jam: 4 trade yang diperpanjang di N-5b@1 jam (BTC 2x, ATOM, NEAR, AVAX) adalah 4 dari 6 trade yang diperpanjang di sini; tambahannya DOT (TP) dan LTC (timeout −0,15R).
- **Tidak ada trade narrow+1H yang diperpanjang berakhir TP** (0 dari 4; 2 SL, 2 timeout; −1,09R/trade). Memperpanjang di narrow tetap merugikan rata-rata.
- **Profit gate hampir tidak pernah mengikat di broad** (0 dari 15 cek B-5d gagal gate — semua timeout B-5d memang sedang profit, 15/15 positif, mean +5,85R, total +87,70R), tapi mengikat di narrow (4 dari 27 dan 5 dari 16 cek pertama gagal gate).
- **Perpanjangan ke-2 praktis tidak pernah terpakai.** Hanya 1 trade di seluruh OOS (N-5b BTC long — trade yang sama seperti di 1 jam) yang mendapat 2 perpanjangan — dan berakhir timeout +1,93R, di bawah +2,20R saat cek pertama. Batas 96 jam hampir tidak pernah relevan; yang relevan hanya keputusan di 48 jam.

### 2.4 B-5d+1H kondisional ≡ fix 72 jam (cek konsistensi, sama seperti 1 jam)

Semua metrik OOS kondisional dan fix 72 jam untuk B-5d+1H sama persis (avg R +0,443, PF 1,591, n 216, WR 25,0%, t 2,28, fee-adj +0,375, MDD 27,2R, timeout 1). Alasannya sama seperti di 1 jam: hanya ada 2 trade timeout baseline. Keduanya lolos cek 48 jam; ADA long berakhir timeout +8,45R di cek 72 jam (gagal tren — sama seperti timeout fix 72 jam di candle yang sama), OP long mencapai TP +9,32R selama perpanjangan (sama seperti fix 72 jam). Tidak ada trade lain yang tersentuh aturan ini.

### 2.5 MDD dan frekuensi

- **MDD OOS turun tajam di narrow pada fix 7 hari** (N-5b 23,2R → 14,0R; N-5b+1H 19,0R → 14,0R) — satu-satunya pergerakan MDD yang besar di sensitivitas ini. Di broad, MDD praktis tidak bergerak (B-5d 38,6R → 41,0R; B-5d+1H 27,2R di keempat arm). Tidak ada sinyal bahaya baru dari menunggu lebih lama; penurunan MDD narrow lebih menyerupai efek samping dari trade-trade yang berubah nasib (beberapa −1R menjadi TP 3R) daripada bukti timeout panjang "lebih aman" — n kecil, jangan dibaca sebagai jaminan.
- **Frekuensi turun sedikit** karena pembekuan simbol lebih lama (OOS n: N-5b 408 → 396; B-5d 906 → 897). Efek kecil, searah dengan §2.2 kolom (b).

### 2.6 Robustness (OOS, di luar 10 trade teratas)

- B-5d: ex-top10 +0,329 → +0,332 → +0,335 → +0,334 — identik di semua arm; keunggulan B-5d bukan didorong outlier dan tidak diubah timeout.
- B-5d+1H: ex-top10 tetap ~nol di semua arm (+0,001 → +0,006) — seluruh profit dari top-10, kerapuhan yang sama seperti di backtest asli dan di 1 jam, tidak diperbaiki timeout mana pun.
- N-5b: ex-top10 +0,135 → +0,106 → +0,154 → +0,129 — tetap positif di semua arm.
- N-5b+1H@fix168: ex-top10 +0,144 (vs +0,258 keseluruhan) — jauh lebih kokoh daripada di 1 jam (+0,041 vs +0,183). Kenaikan fix 7 hari di 4 jam tidak lagi bertumpu pada segelintir trade sebesar di 1 jam.

### 2.7 Profil timeout baseline @4h vs @1 jam

| Kombinasi | Timeout OOS 1 jam | Timeout OOS 4 jam | Positif di 4 jam | Mean R timeout 4 jam | Total R timeout 4 jam |
|---|---|---|---|---|---|
| N-5b | 19 | 27 | 23/27 | +0,77R | +20,82R |
| N-5b+1H | 12 | 16 | 11/16 | +0,45R | +7,26R |
| B-5d | 14 | 15 | 15/15 | +5,85R | +87,70R |
| B-5d+1H | 2 | 2 | 2/2 | +6,55R | +13,09R |

Timeout mengikat 0,9–6,6% trade di 4 jam (vs 1,1–5,8% di 1 jam). Di broad, timeout tetap jarang dan seluruhnya sedang profit besar — premis awal Melatix (29 Nov 07:43 WIB) bertahan di konfigurasi live.

---

## 3. Sanity check: 3 trade yang diperpanjang, diverifikasi baris-per-baris

`verify_timeout_4h.py` menghitung ulang tiap cek timeout secara independen dari candle mentah (EMA21-15M, bias 4H as-of-close, swept level) — ketiganya cocok persis dengan yang tercatat di engine. Dua trade pertama adalah trade yang sama dengan sanity check laporan 1 jam (populasi tumpang tindih — verifikasi diulang di atas data 4 jam, bukan disalin); trade ketiga hanya ada di populasi 4 jam.

1. **B-5d SOL long (cond → TP +19,70R, ext 1x).** Fill 22 Mar 09:30 @ 128,048, SL 127,640, TP 136,08 (19,70R). Cek #1, 24 Mar 09:45: R berjalan +16,80; bias 4H long; close 134,90 di atas swept level 127,96 → PERPANJANG. 30 menit kemudian TP kena @ 137,16 (hold 48,5 jam). Kasus terbaik aturan ini — tanpa perpanjangan trade ini dibukukan +16,80R; dengan perpanjangan +19,70R (+2,90R). Identik dengan laporan 1 jam.
2. **B-5d XRP short (cond → SL −1,0R, ext 1x).** Fill 11 Feb 19:45 @ 2,4842, SL 2,5011, TP 2,3105 (10,28R). Cek #1, 13 Feb 20:00: R berjalan +3,01; bias 4H short; close 2,4334 di bawah swept level 2,4949 → PERPANJANG. Harga berbalik; SL kena 14 Feb 04:15 (hold 56,5 jam). Kasus biaya aturan ini — tanpa perpanjangan dibukukan +3,01R; dengan perpanjangan −1,0R (−4,01R). Identik dengan laporan 1 jam.
3. **N-5b DOT short (cond → TP +3,00R, ext 1x) — BARU, hanya ada di 4 jam.** Fill 25 Apr 12:15 @ 4,289, SL 4,372, TP 4,04 (3R). Cek #1, 27 Apr 12:30: R berjalan +1,89; bias 4H short; close 4,132 di bawah EMA21-15M 4,177 → PERPANJANG. TP kena 28 Apr 08:30 @ 4,019 (hold 68,25 jam). Satu-satunya TP narrow dari perpanjangan di kedua sensitivitas — tanpa perpanjangan trade ini dibukukan +1,89R; dengan perpanjangan +3,00R (+1,11R). Trade ini tidak pernah terjadi di populasi 1 jam (fill-nya datang di jam ke-2 s.d. ke-4).

---

## 4. Perbandingan dengan sensitivitas 1 jam — cek konsistensi arah (BUKAN paired)

Populasi trade BERBEDA, jadi tabel ini membandingkan Δ avg R OOS vs baseline masing-masing (bukan trade yang sama). Yang dibandingkan adalah pola, bukan angka persis.

| Kombinasi | Arm | Δ avg R OOS @1 jam | Δ avg R OOS @4 jam |
|---|---|---|---|
| N-5b | fix72 | −0,021 | −0,027 |
| N-5b | fix168 | +0,019 | +0,020 |
| N-5b | kondisional | −0,013 | −0,005 |
| N-5b+1H | fix72 | +0,003 | +0,002 |
| N-5b+1H | fix168 | +0,056 | +0,073 |
| N-5b+1H | kondisional | −0,018 | −0,017 |
| B-5d | fix72 | +0,009 | +0,012 |
| B-5d | fix168 | +0,019 | +0,021 |
| B-5d | kondisional | +0,011 | +0,010 |
| B-5d+1H | fix72 | +0,025 | +0,021 |
| B-5d+1H | fix168 | +0,078 | +0,068 |
| B-5d+1H | kondisional | +0,025 | +0,021 |

- **Arah Δ identik di 12/12 sel** (tanda sama di semua arm × varian). Besarnya juga dekat — selisih terbesar hanya 0,017R (N-5b+1H fix168). Ini bukan kebetulan yang mengejutkan: trade timeout 1 jam adalah subset dari trade timeout 4 jam (§2.3), dan arm timeout hanya menyentuh trade-trade itu (plus efek pemblokiran) — jadi sebagian besar "bahan" yang dimainkan aturan timeout sama di kedua populasi.
- **Baseline fix48 sendiri bergeser dengan fill window** (N-5b +0,123 → +0,205; N-5b+1H +0,127 → +0,185; B-5d +0,516 → +0,501; B-5d+1H +0,440 → +0,422) — itu efek fill window (SENSITIVITY-FILLWINDOW.md), bukan efek timeout, dan tidak boleh dibaca sebagai "timeout 4 jam lebih baik".
- **Satu perbedaan yang bermakna:** N-5b+1H@fix168 lebih kokoh di 4 jam (ex-top10 +0,144 vs +0,041 di 1 jam) — kenaikan fix 7 hari di sini tidak lagi bertumpu pada 6 trade sebesar di 1 jam (8 TP di 4 jam vs 6 TP di 1 jam).

---

## 5. Verifikasi no-lookahead, perubahan kode, dan identitas baseline

- Cek timeout memakai **hanya** close candle 15M saat itu + state as-of-close: pointer bias 4H terakhir yang sudah close, EMA21-15M (termasuk close candle ini — konvensi yang sama dengan seluruh engine, A-T1), swept level dari posisi. Tidak ada candle masa depan yang dipakai. `verify_timeout_4h.py` menghitung ulang ketiga cek di §3 dari data mentah dan cocok.
- **Interpretasi bias untuk narrow (judgment call, sama seperti laporan 1 jam):** entry arm sempit tidak memakai bias 4H, jadi frasa draf "definisi sama seperti entry" ditafsirkan sebagai `compute_bias4h` — satu-satunya definisi bias 4H di codebase (HH+HL = long, LH+LL = short, selain itu None → tren gagal). Bila definisi lain yang dimaksud, hasil arm kondisional narrow bisa berbeda — tapi kesimpulan §2.1 untuk narrow (kondisional kalah dari fix 48 jam) didorong terutama oleh cek EMA21 + profit gate, bukan oleh definisi bias semata.
- **Kode:** `sensitivity_timeout_4h.py` adalah salinan `sensitivity_timeout.py` dengan satu perubahan: `E.FILL_WINDOW = 16` (override runtime, dikembalikan ke 4 di akhir run). `verify_timeout_4h.py` adalah salinan `verify_timeout.py` yang membaca `sensitivity_timeout_4h.json`. **`fvg_engine.py` TIDAK diubah** — konstanta `FILL_WINDOW` tetap 4, `TIMEOUT_MS`/`TIMEOUT_MODE` tetap default. Tidak ada file live yang disentuh (scanner/ledger/cron tidak dibuka untuk tulis).
- **Verifikasi identitas baseline (wajib, lolos):** hitung ulang fix48@4h dengan engine → daftar trade IDENTIK dengan `sensitivity_fillwindow.json` @4h pada 4/4 varian (simbol, entry_ts, arah, outcome_R, reason, exit_ts) — avg R / PF / n / timeout OOS cocok persis dengan angka yang diminta di tugas (N-5b +0,205 PF 1,310 n=408 to=27; N-5b+1H +0,185 PF 1,277 n=256 to=16; B-5d +0,501 PF 1,654 n=906 to=15; B-5d+1H +0,422 PF 1,562 n=216 to=2).
- **Self-check live `t2_5_selfcheck.py` tetap 16/16 lolos** setelah run ini.
- Total runtime sensitivitas: ~57 detik (precompute 18 detik + 16 pass kombinasi @ ~2–3 detik).

---

## 6. Caveat overfitting adaptif — baca sebelum memakai angka ini

Aturan kondisional dirancang **SETELAH** melihat pola di data OOS (semua timeout B-5d sedang profit, mean +5,80R di 1 jam). Artinya angka OOS arm kondisional bersifat optimistis secara konstruksi: aturan dipilih karena cocok dengan pola yang sudah terlihat di data yang sama. Hasil di sini **TIDAK membuktikan** apa-apa tentang arm kondisional — backtest ini hanya bisa menyatakan ide ini layak / tidak layak di-forward-test. Fakta bahwa kondisional ternyata KALAH dari fix 48 jam di narrow justru memperkuat kesimpulan itu dari arah sebaliknya: bahkan dengan keuntungan adaptif, aturan ini tidak menang.

Ada satu lapisan optimisme tambahan yang spesifik untuk laporan ini: **populasi 4 jam bukan sampel independen dari sensitivitas 1 jam** — trade timeout 1 jam adalah subset dari trade timeout 4 jam (§2.3), dan aturan kondisional yang sama sudah "dilihat" bekerja (atau gagal) pada subset itu. Jadi kesepakatan arah antara §4 dan laporan 1 jam bukan dua bukti independen — itu sebagian besar bukti yang sama, dilihat dua kali. Memilih arm terbaik dari OOS (fix 7 hari) juga optimistis, dan kemenangannya kecil serta sebagian berasal dari efek pemblokiran (§2.2 kolom b), bukan dari penanganan timeout.

---

## 7. Temuan — tanpa rekomendasi final (keputusan di tangan parent/user)

1. **Kesimpulan 1 jam bertahan di atas konfigurasi live 4 jam, arah Δ identik di 12/12 sel.** Aturan kondisional tidak menambah nilai di atas sekadar menunggu lebih lama (broad ≈ fix 72 jam; narrow kalah dari fix 48 jam). Cek tren jam ke-48 justru menutup trade-trade narrow yang kemudian mencapai TP — dengan satu pengecualian baru (DOT short, §3 trade #3).
2. **Fix 7 hari adalah arm terbaik di OOS pada keempat varian, tapi keuntungannya kecil** (B-5d +0,021R; B-5d+1H +0,068R) dan sebagian artifaktual (trade berikutnya yang terblokir, §2.2) — bukan bukti bahwa 7 hari adalah timeout yang "benar". Satu-satunya perbaikan robustness yang bermakna: N-5b+1H@fix168 lebih kokoh di 4 jam (ex-top10 +0,144 vs +0,041 di 1 jam).
3. **Fix 48 jam terlihat memadai di atas konfigurasi live.** Kerugian dari 48 jam vs 7 hari, pada trade timeout itu sendiri, hanya +5,85 s.d. +14,78R total OOS per varian — dan untuk B-5d, fix 48 jam vs fix 7 hari hanya selisih avg R +0,021. Timeout jarang mengikat (0,9–6,6% trade) dan tidak menaikkan MDD di broad.
4. **Bila ada yang diubah, yang paling jujur diuji berikutnya adalah fix 7 hari — bukan kondisional.** Tapi itu pun perlu forward test sendiri; angka OOS di sini tidak cukup untuk mengubah aturan live yang sedang berjalan (fixed 48 jam tetap jalan sampai evaluasi 2 Des).
