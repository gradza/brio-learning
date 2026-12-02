# SENSITIVITAS TIMEOUT — T2-5 (fix 48 jam vs fix 72 jam vs fix 7 hari vs kondisional)

**Tanggal:** 29 Nov 2026 | **Status:** SELESAI — menunggu keputusan parent/user
**Latar:** Melatix, 29 Nov 07:43 WIB — trade yang kena timeout 48 jam ternyata hampir selalu sedang profit besar (B-5d: 14/14 timeout OOS positif, mean +5,80R, TP rata-rata 14,5R jauhnya). Pertanyaan: apakah timeout fix 48 jam memadai, atau saat batas tercapai sebaiknya uji tren saat itu (EMA dsb, sesuai metode entry masing-masing) lalu perpanjang bila tren masih searah?
**Kode + hasil:** `sensitivity_timeout.py`, `sensitivity_timeout.json`, `verify_timeout.py` (di `fvg-backtest/`); perubahan engine di `fvg_engine.py` (mode timeout + EMA21-15M precompute, lihat §5).
**Metode:** hanya aturan timeout yang diubah. Entry/SL/TP/fill window dan semua aturan lain IDENTIK dengan backtest asli (REPORT.md / `fvg_results.json`) — engine dipakai dengan default-nya (FILL_WINDOW=4 candle = 1 jam), sehingga baseline fix 48 jam cocok dengan `fvg_results.json` dan perbandingan antar arm bersih. Baseline fix 48 jam disalin dari `fvg_results.json` (tidak dihitung ulang untuk angka laporan) DAN dihitung ulang sekali dengan engine baru — **identik trade-level pada 4/4 varian** (lihat §5). Target pra-daftar: OOS avg R ≥ +0,10, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0. Data: Binance 15 simbol, IS 2024 / OOS Jan–Okt 2025, fee 0,04% dilaporkan terpisah.

**Aturan kondisional (pra-daftar, tidak diubah di tengah jalan):** saat posisi mencapai 48 jam sejak fill tanpa kena TP/SL: (1) profit gate — R berjalan (close candle saat itu) > 0, bila tidak tutup di harga pasar; (2) tren masih searah — narrow: bias 4H (`compute_bias4h`) searah + close 15M di sisi benar EMA21-15M; broad: bias 4H searah + close di sisi benar swept level (long: di atas sweep low; short: di bawah sweep high). Lolos → perpanjang 24 jam; cek ulang tiap 24 jam; MAKSIMAL 2 perpanjangan (total maks 96 jam). TP/SL tetap aktif selama perpanjangan.

**Catatan penting soal cakupan:** sensitivitas ini berjalan di atas konfigurasi backtest asli (fill window 1 jam). Forward test live memakai fill window 4 jam (hasil sensitivitas terpisah) — pertanyaan timeout di atas konfigurasi 4 jam itu adalah sensitivitas lanjutan yang berbeda dan TIDAK dijalankan di sini. Jangan terapkan angka di sini 1:1 ke live tanpa mengingat itu.

---

## 1. Tabel utama (per kombinasi × arm)

`to` = timeout OOS. `cek/ext` = jumlah cek 48 jam / trade yang diperpanjang, OOS saja (angka IS+OOS ada di JSON). `exTop10` = avg R OOS tanpa 10 trade terbesar. MDD = OOS, dalam R.

| Kombinasi | Arm | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | fee-adj OOS | MDD OOS | to | cek/ext | exTop10 | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N-5b (PDF murni) | fix48 | +0,046 (361) | +0,123 | 1,179 | 328 | 30,2% | 1,27 | +0,087 | 18,2R | 19 | — | +0,032 | GAGAL (PF) |
| N-5b | fix72 | +0,081 (360) | +0,102 | 1,144 | 324 | 29,0% | 1,05 | +0,067 | 18,5R | 11 | — | +0,010 | GAGAL |
| N-5b | fix168 | +0,049 (357) | +0,142 | 1,199 | 322 | 28,9% | 1,41 | +0,106 | 19,0R | 3 | — | +0,050 | GAGAL (PF 1,199) |
| N-5b | kondisional | +0,051 (361) | +0,110 | 1,159 | 328 | 29,6% | 1,14 | +0,075 | 18,2R | 17 | 19/4 | +0,019 | GAGAL |
| N-5b+1H | fix48 | +0,148 (218) | +0,127 | 1,186 | 210 | 29,5% | 1,06 | +0,094 | 23,7R | 12 | — | −0,016 | GAGAL (PF) |
| N-5b+1H | fix72 | +0,163 (218) | +0,130 | 1,186 | 209 | 29,7% | 1,06 | +0,097 | 20,4R | 7 | — | −0,014 | GAGAL |
| N-5b+1H | fix168 | +0,137 (218) | **+0,183** | **1,261** | 208 | 29,8% | 1,45 | +0,150 | 17,0R | 1 | — | +0,041 | **LOLOS** |
| N-5b+1H | kondisional | +0,147 (218) | +0,109 | 1,157 | 210 | 28,6% | 0,90 | +0,076 | 23,7R | 10 | 12/3 | −0,035 | GAGAL |
| B-5d (OTE) | fix48 | +0,071 (1048) | +0,516 | 1,673 | 833 | 23,4% | 4,50 | +0,439 | 38,0R | 14 | — | +0,328 | **LOLOS** |
| B-5d | fix72 | +0,056 (1045) | +0,525 | 1,682 | 825 | 23,0% | 4,45 | +0,449 | 38,0R | 4 | — | +0,327 | **LOLOS** |
| B-5d | fix168 | +0,087 (1045) | +0,535 | 1,693 | 824 | 22,8% | 4,46 | +0,458 | 38,0R | 0 | — | +0,330 | **LOLOS** |
| B-5d | kondisional | +0,068 (1046) | +0,527 | 1,686 | 825 | 23,3% | 4,52 | +0,450 | 38,0R | 8 | 14/9 | +0,334 | **LOLOS** |
| B-5d+1H | fix48 | +0,049 (274) | +0,440 | 1,590 | 189 | 25,4% | 2,15 | +0,370 | 21,2R | 2 | — | −0,019 | **LOLOS** |
| B-5d+1H | fix72 | +0,080 (274) | +0,465 | 1,623 | 189 | 25,4% | 2,23 | +0,394 | 21,2R | 1 | — | −0,015 | **LOLOS** |
| B-5d+1H | fix168 | +0,119 (274) | +0,518 | 1,695 | 189 | 25,4% | 2,30 | +0,448 | 21,2R | 0 | — | −0,015 | **LOLOS** |
| B-5d+1H | kondisional | +0,080 (274) | +0,465 | 1,623 | 189 | 25,4% | 2,23 | +0,394 | 21,2R | 1 | 2/2 | −0,015 | **LOLOS** |

---

## 2. Temuan

### 2.1 Kondisional TIDAK mengalahkan sekadar menunggu lebih lama — dan kalah dari fix 48 jam di arm sempit

- **Broad:** kondisional praktis identik dengan fix 72 jam — B-5d +0,527 vs +0,525; B-5d+1H +0,465 vs +0,465 (semua metrik OOS sama persis, lihat §2.4). Cek tren tidak menambah apa-apa di atas "tunggu 24 jam lagi".
- **Narrow:** kondisional LEBIH BURUK dari baseline fix 48 jam — N-5b +0,110 vs +0,123 (Δ −0,013); N-5b+1H +0,109 vs +0,127 (Δ −0,018). PF juga turun di keduanya. Satu-satunya arm yang memperbaiki narrow adalah fix 7 hari (§2.3).
- **Fix 7 hari adalah arm terbaik di semua 4 varian pada OOS avg R** (+0,142 / +0,183 / +0,535 / +0,518), tapi keuntungannya kecil untuk B-5d (+0,019 vs baseline) dan satu-satunya perubahan vonis adalah N-5b+1H yang berbalik LOLOS — lihat §2.3 untuk seberapa rapuh perubahan itu.

### 2.2 Dekomposisi paired (OOS): dari mana datangnya selisih total R?

Trade dipasangkan satu-per-satu vs baseline (kunci: simbol + entry_ts + arah). Selisih total R OOS dipecah menjadi (a) nasib trade timeout baseline di arm itu, dan (b) trade baseline yang HILANG di arm itu (tidak pernah terjadi karena posisi sebelumnya masih open dan memblokir sinyal berikutnya — efek frozen-interval, lihat §2.5). Tidak ada trade baru di arm mana pun.

| Kombinasi | Arm | Δ total R OOS vs fix48 | (a) nasib 14/19/12/2 trade timeout baseline | (b) trade baseline yang hilang (terblokir) |
|---|---|---|---|---|
| N-5b | fix72 | −7,13R | −7,13R (1 TP, 7 SL, 11 timeout) | 4 trade, +0,00R |
| N-5b | fix168 | +5,36R | +3,36R (7 TP, 9 SL, 3 timeout) | 6 trade, +2,00R |
| N-5b | kondisional | −4,12R | −4,12R | 0 |
| N-5b+1H | fix72 | +0,36R | −0,64R (1 TP, 4 SL, 7 timeout) | 1 trade, +1,00R |
| N-5b+1H | fix168 | +11,31R | +9,31R (6 TP, 4 SL, 2 timeout) | 2 trade, +2,00R |
| N-5b+1H | kondisional | −3,85R | −3,85R | 0 |
| B-5d | fix72 | +3,40R | −4,60R (5 TP, 5 SL, 4 timeout) | 8 trade, +8,00R |
| B-5d | fix168 | +10,86R | +1,86R (7 TP, 7 SL, 0 timeout) | 9 trade, +9,00R |
| B-5d | kondisional | +4,88R | −3,12R (3 TP, 3 SL, 8 timeout) | 8 trade, +8,00R |
| B-5d+1H | fix72 | +4,67R | +4,67R (1 TP, 1 timeout) | 0 |
| B-5d+1H | fix168 | +14,78R | +14,78R (2 TP) | 0 |
| B-5d+1H | kondisional | +4,67R | +4,67R (1 TP, 1 timeout) | 0 |

Bacaan jujurnya:

- **Pada trade timeout itu sendiri (kolom a), menunggu lebih lama sebagian besar MERUGIKAN.** Fix 72 jam kalah di 3 dari 4 varian (−7,13 / −0,64 / −4,60R); kondisional kalah di 3 dari 4 varian (−4,12 / −3,85 / −3,12R). Hanya fix 7 hari yang menang di keempatnya — dan kemenangannya kecil kecuali N-5b+1H (+9,31R, dari 6 trade yang mencapai TP 3R) dan B-5d+1H (+14,78R, dari 2 trade: ADA long +7,67R → TP +18,55R dan OP long +5,42R → TP +9,32R).
- **Kenaikan avg R B-5d pada arm-arm timeout panjang hampir seluruhnya berasal dari kolom (b): trade berikutnya yang tidak pernah terjadi.** Posisi yang lebih lama open membekukan simbol itu lebih lama, sehingga 8–9 sinyal berikutnya (yang dalam sampel ini semuanya −1R, total −8 s.d. −9R) tidak diambil. Itu bukan "penanganan timeout yang lebih baik" — itu "lebih sedikit trade, dan yang terlewat kebetulan pecundang". Di sampel lain bisa sebaliknya. Efek ini nyata di live juga (engine live membekukan simbol yang sama, `symbol-already-open`), tapi arahnya tidak bisa dijamin.
- **Kondisional tidak punya kolom (b) di narrow** (n OOS tetap 328/210 = baseline) karena perpanjangannya pendek dan jarang — kerugiannya murni dari keputusan cek yang salah (§2.3).

### 2.3 Anatomi trade yang diperpanjang (kondisional, OOS)

| Kombinasi | Dicek 48 jam | Diperpanjang | Hasil akhir perpanjangan | R saat cek → R akhir (mean) | Gagal cek pertama |
|---|---|---|---|---|---|
| N-5b | 19 | 4 (3× 1x, 1× 2x) | 2 timeout, 2 SL, 0 TP | +1,30 → +0,27 (−1,03/trade) | 11 tren + 4 profit gate |
| N-5b+1H | 12 | 3 (3× 1x) | 1 timeout, 2 SL, 0 TP | +1,00 → −0,28 (−1,28/trade) | 4 tren + 5 profit gate |
| B-5d | 14 | 9 (9× 1x, 0× 2x) | 3 TP, 3 SL, 3 timeout | +5,96 → +5,61 (−0,35/trade) | 5 tren, 0 profit gate |
| B-5d+1H | 2 | 2 (2× 1x) | 1 TP, 1 timeout | +6,55 → +8,88 (+2,33/trade) | 0 |

- **Tidak satu pun trade narrow yang diperpanjang berakhir TP.** Keempat trade N-5b yang diperpanjang: 2 kena SL, 2 timeout akhir. Ketiga trade N-5b+1H yang diperpanjang: 2 SL, 1 timeout. Memperpanjang di narrow merugikan rata-rata −1,03 s.d. −1,28R per trade.
- **Cek tren di jam ke-48 adalah prediktor yang buruk untuk narrow.** Dari 7 trade N-5b yang mencapai TP 3R di bawah fix 7 hari, hanya 1 yang lolos cek kondisional (ATOM short — itupun berakhir timeout +1,15R, bukan TP); 5 lainnya ditutup di jam ke-48 oleh cek tren dan 1 (NEAR long +0,00R) oleh profit gate — padahal harga saat cek sedang di sisi yang "salah" dari EMA21, lalu berbalik dan mencapai TP. Di jam ke-48, harga sering sudah kembali ke sisi berlawanan EMA21 bahkan untuk trade yang akhirnya menang. (n kecil — 6 trade — jadi ini temuan sampel, bukan hukum.)
- **Profit gate hampir tidak pernah mengikat di broad** (0 dari 14 cek B-5d gagal gate — semua timeout B-5d memang sedang profit), tapi mengikat di narrow (4 dari 19 dan 5 dari 12 cek pertama gagal gate; R ≤ 0 saat cek).
- **Perpanjangan ke-2 praktis tidak pernah terpakai.** Hanya 1 trade di seluruh OOS (N-5b BTC long) yang mendapat 2 perpanjangan — dan berakhir timeout +1,93R, di bawah +2,20R saat cek pertama. B-5d: 0 trade dengan 2 perpanjangan. Batas 96 jam hampir tidak pernah relevan; yang relevan hanya keputusan di 48 jam.

### 2.4 B-5d+1H kondisional ≡ fix 72 jam (cek konsistensi)

Semua metrik OOS kondisional dan fix 72 jam untuk B-5d+1H sama persis (avg R +0,465, PF 1,623, n 189, WR 25,4%, t 2,23, fee-adj +0,394, MDD 21,2R, timeout 1). Alasannya sederhana: hanya ada 2 trade timeout baseline. Keduanya lolos cek 48 jam; ADA long berakhir timeout +8,45R di cek 72 jam (gagal tren — sama seperti timeout fix 72 jam di candle yang sama), OP long mencapai TP +9,32R selama perpanjangan (sama seperti fix 72 jam). Tidak ada trade lain yang tersentuh aturan ini. Kesamaan ini adalah cek konsistensi yang bagus, bukan temuan terpisah.

### 2.5 MDD dan frekuensi

- **MDD OOS praktis tidak bergerak** dengan timeout panjang (B-5d 38,0R di keempat arm; B-5d+1H 21,2R di keempat arm; N-5b 18,2R → 19,0R; N-5b+1H malah TURUN 23,7R → 17,0R di fix 7 hari). Tidak ada sinyal bahaya baru dari menunggu lebih lama.
- **Frekuensi turun sedikit** karena pembekuan simbol lebih lama (OOS n: B-5d 833 → 824; N-5b 328 → 322). Efek kecil, tapi searah dengan §2.2 kolom (b).

### 2.6 Robustness (OOS, di luar 10 trade teratas)

- B-5d: ex-top10 +0,328 → +0,327 → +0,330 → +0,334 — identik di semua arm; keunggulan B-5d bukan didorong outlier dan tidak diubah timeout.
- B-5d+1H: ex-top10 tetap negatif di semua arm (−0,019 → −0,015) — seluruh profit dari top-10, kerapuhan yang sama seperti di backtest asli, tidak diperbaiki timeout mana pun.
- N-5b+1H@fix168 (satu-satunya vonis yang berbalik LOLOS): ex-top10 hanya +0,041 vs +0,183 keseluruhan — sebagian besar kenaikan berasal dari 6 trade timeout→TP. Vonis LOLOS itu rapuh.

---

## 3. Sanity check: 3 trade yang diperpanjang, diverifikasi baris-per-baris

`verify_timeout.py` menghitung ulang tiap cek timeout secara independen dari candle mentah (EMA21-15M, bias 4H as-of-close, swept level) — ketiganya cocok persis dengan yang tercatat di engine.

1. **B-5d SOL long (cond → TP +19,70R, ext 1x).** Fill 22 Mar 09:30 @ 128,048, SL 127,640, TP 136,08 (19,70R). Cek #1, 24 Mar 09:45: R berjalan +16,80; bias 4H long; close 134,90 di atas swept level 127,96 → PERPANJANG. 30 menit kemudian TP kena @ 137,16 (hold 48,5 jam). Kasus terbaik aturan ini — tanpa perpanjangan trade ini dibukukan +16,80R; dengan perpanjangan +19,70R (+2,90R).
2. **B-5d XRP short (cond → SL −1,0R, ext 1x).** Fill 11 Feb 19:45 @ 2,4842, SL 2,5011, TP 2,3105 (10,28R). Cek #1, 13 Feb 20:00: R berjalan +3,01; bias 4H short; close 2,4334 di bawah swept level 2,4949 → PERPANJANG. Harga berbalik; SL kena 14 Feb 04:15 (hold 56,5 jam). Kasus biaya aturan ini — tanpa perpanjangan dibukukan +3,01R; dengan perpanjangan −1,0R (−4,01R).
3. **N-5b BTC long (cond → timeout +1,93R, ext 2x).** Fill 24 Jun 00:45 @ 102.004, SL 99.548, TP 109.374 (3R). Cek #1, 26 Jun 01:00: R +2,20; bias 4H long; close 107.410 > EMA21 107.231 → PERPANJANG. Cek #2, 27 Jun 01:00: R +2,24; bias long; close 107.501 > EMA21 107.218 → PERPANJANG. Cek #3 (96 jam), 28 Jun 01:00: R +1,93 (gate lolos) tapi bias 4H berbalik short DAN close 106.753 < EMA21 106.930 → tren GAGAL → tutup timeout +1,93R (hold 96,25 jam). Satu-satunya trade dengan 2 perpanjangan — dan berakhir di bawah nilai saat cek pertama (+2,20R).

---

## 4. Verifikasi no-lookahead + interpretasi bias narrow

- Cek timeout memakai **hanya** close candle 15M saat itu + state as-of-close: pointer bias 4H terakhir yang sudah close, EMA21-15M (termasuk close candle ini — konvensi yang sama dengan seluruh engine, A-T1), swept level dari posisi. Tidak ada candle masa depan yang dipakai. `verify_timeout.py` menghitung ulang ketiga cek di atas dari data mentah dan cocok.
- **Interpretasi bias untuk narrow (judgment call, dicatat bukan disembunyikan):** entry arm sempit tidak memakai bias 4H, jadi frasa draf "definisi sama seperti entry" ditafsirkan sebagai `compute_bias4h` — satu-satunya definisi bias 4H di codebase (HH+HL = long, LH+LL = short, selain itu None → tren gagal). Bila definisi lain yang dimaksud, hasil arm kondisional narrow bisa berbeda — tapi kesimpulan §2.1 untuk narrow (kondisional kalah dari fix 48 jam) didorong terutama oleh cek EMA21 + profit gate, bukan oleh definisi bias semata.

---

## 5. Perubahan engine + verifikasi identitas

`fvg_engine.py` (tambah parameter timeout, bukan tulis ulang):

- Konstanta baru: `TIMEOUT_MODE = "fixed"` (default; `"conditional"` hanya untuk sensitivitas ini), `TIMEOUT_EXT_MS = 24 jam`, `TIMEOUT_EXT_MAX = 2`.
- `precompute()` kini juga menghitung `ema21_15` (EMA21 dari close 15M) — tambahan murni, tidak mengubah hasil yang sudah ada.
- `update_position(pos, candle, ts, tctx=None)`: mode fixed = perilaku asli byte-per-byte (tctx None). Mode conditional: saat `ts > deadline_ms` (awal entry + 48 jam), cek profit gate lalu tren; lolos → `deadline_ms += 24 jam`, `extensions += 1`; gagal → tutup `"timeout"` di close candle itu dengan `timeout_fail` = `profit_gate` / `trend` / `max_ext`. Posisi baru membawa `deadline_ms`, `extensions`, `r_at_first_check`, `timeout_fail` (mengalir ke trade via `finish_trade`).
- **Verifikasi identitas:** hitung ulang fix 48 jam dengan engine baru → daftar trade IDENTIK dengan `fvg_results.json` pada 4/4 varian (simbol, entry_ts, arah, outcome_R, reason, exit_ts). Self-check live `t2_5_selfcheck.py` tetap 16/16 lolos — engine live (`t2_5_engine.py`, memanggil `F.update_position` dengan 3 argumen) tidak tersentuh perilakunya.
- Total runtime sensitivitas: ~57 detik (precompute 18 detik + 16 pass kombinasi @ ~2–3 detik).

---

## 6. Caveat overfitting adaptif — baca sebelum memakai angka ini

Aturan kondisional dirancang **SETELAH** melihat pola di data OOS (semua timeout B-5d sedang profit, mean +5,80R). Artinya angka OOS arm kondisional bersifat optimistis secara konstruksi: aturan dipilih karena cocok dengan pola yang sudah terlihat di data yang sama. Hasil di sini **TIDAK membuktikan** apa-apa tentang arm kondisional — backtest ini hanya bisa menyatakan ide ini layak / tidak layak di-forward-test. Fakta bahwa kondisional ternyata KALAH dari fix 48 jam di narrow justru memperkuat kesimpulan itu dari arah sebaliknya: bahkan dengan keuntungan adaptif, aturan ini tidak menang.

Caveat yang sama berlaku untuk perbandingan 4 arm sekaligus: memilih arm terbaik dari OOS (fix 7 hari) juga optimistis — kemenangannya kecil (B-5d +0,019R) dan sebagian berasal dari efek pemblokiran (§2.2 kolom b), bukan dari penanganan timeout. Satu-satunya perubahan vonis (N-5b+1H fix 7 hari → LOLOS) bertumpu pada 6 trade dan ex-top10 yang tipis (§2.6).

---

## 7. Temuan — tanpa rekomendasi final (keputusan di tangan parent/user)

1. **Aturan kondisional tidak menambah nilai di atas sekadar menunggu lebih lama.** Di broad ia ≈ fix 72 jam; di narrow ia kalah dari fix 48 jam. Cek tren jam ke-48 justru menutup trade-trade narrow yang kemudian mencapai TP.
2. **Fix 7 hari adalah arm terbaik di OOS pada keempat varian, tapi keuntungannya kecil dan sebagian artifaktual** (trade berikutnya yang terblokir, §2.2) — bukan bukti bahwa 7 hari adalah timeout yang "benar".
3. **Fix 48 jam terlihat memadai.** Kerugian dari 48 jam vs 7 hari, pada trade timeout itu sendiri, hanya −1,86 s.d. −14,78R total OOS per varian — dan untuk B-5d, fix 48 jam vs fix 7 hari hanya selisih avg R +0,019. Timeout jarang mengikat (1,7–5,8% trade) dan tidak menaikkan MDD.
4. **Bila ada yang diubah, yang paling jujur diuji berikutnya adalah fix 7 hari — bukan kondisional.** Tapi itu pun perlu forward test sendiri; angka OOS di sini tidak cukup untuk mengubah aturan live yang sedang berjalan (fixed 48 jam tetap jalan sampai evaluasi 2 Des).
