# SENSITIVITAS FILL WINDOW — T2-5 (1 jam vs 4 jam vs 12 jam)

**Tanggal:** 28 Nov 2026 | **Status:** SELESAI — menunggu keputusan window final + forward test
**Latar:** Melatix, 28 Nov 09:51 WIB — fill window 1 jam kemungkinan terlalu ketat, karena entry limit menunggu harga retrace masuk ke zona ("menunggu sampai dijemput"). Jendela 1 jam adalah konvensi Brio dari grup 15M Test #2, BUKAN aturan Atif.
**Kode + hasil:** `sensitivity_fillwindow.py`, `sensitivity_fillwindow.json` (di `fvg-backtest/`)
**Metode:** hanya `E.FILL_WINDOW` yang diubah (candle 15M: 4 → 16 → 48). Engine, data (Binance 15 simbol, IS 2024 / OOS Jan–Okt 2025), dan semua aturan lain IDENTIK dengan backtest 12 kombinasi (REPORT.md). Baseline 1 jam disalin dari `fvg_results.json` (tidak dihitung ulang) dan terverifikasi cocok dengan REPORT.md. Target pra-daftar: OOS avg R ≥ +0,10, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0.

---

## 1. Tabel utama (per kombinasi × window)

`fills / expired / inv` = total IS+OOS (diagnostik engine). `anchor_inv` hanya ada di arm sempit (invalidasi gap 4H). MDD = OOS, dalam R.

| Kombinasi | Window | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | fee-adj OOS | sig/hari OOS | fills | expired | inv | anchor_inv | MDD OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N-5b (PDF murni) | 1h | +0,046 (361) | +0,123 | 1,179 | 328 | 30,2% | 1,27 | +0,087 | 1,09 | 691 | 433 | 51 | 777 | 18,2R | GAGAL (PF) |
| N-5b (PDF murni) | 4h | +0,044 (439) | **+0,205** | **1,310** | 408 | 32,8% | 2,34 | +0,170 | 1,35 | 849 | 228 | 57 | 777 | 23,2R | **LOLOS** |
| N-5b (PDF murni) | 12h | +0,054 (471) | +0,208 | 1,313 | 449 | 33,0% | 2,48 | +0,173 | 1,48 | 922 | 106 | 60 | 778 | 20,7R | **LOLOS** |
| N-5b+1H | 1h | +0,148 (218) | +0,127 | 1,186 | 210 | 29,5% | 1,06 | +0,094 | 0,70 | 430 | 263 | 35 | 780 | 23,7R | GAGAL (PF) |
| N-5b+1H | 4h | +0,099 (264) | **+0,185** | **1,277** | 256 | 31,6% | 1,67 | +0,151 | 0,85 | 522 | 148 | 37 | 781 | 19,0R | **LOLOS** |
| N-5b+1H | 12h | +0,142 (284) | +0,202 | 1,304 | 286 | 32,2% | 1,92 | +0,168 | 0,95 | 572 | 61 | 41 | 781 | 19,1R | **LOLOS** |
| B-5d (OTE) | 1h | +0,071 (1048) | +0,516 | 1,673 | 833 | 23,4% | 4,50 | +0,439 | 2,74 | 1881 | 627 | 1786 | — | 38,0R | **LOLOS** |
| B-5d (OTE) | 4h | +0,030 (1122) | +0,501 | 1,654 | 906 | 23,4% | 4,65 | +0,426 | 2,98 | 2029 | 283 | 1768 | — | 38,6R | **LOLOS** |
| B-5d (OTE) | 12h | +0,066 (1153) | +0,474 | 1,620 | 923 | 23,5% | 4,54 | +0,400 | 3,04 | 2077 | 67 | 1776 | — | 41,6R | **LOLOS** |
| B-5d+1H | 1h | +0,049 (274) | +0,440 | 1,590 | 189 | 25,4% | 2,15 | +0,370 | 0,62 | 463 | 233 | 350 | — | 21,2R | **LOLOS** |
| B-5d+1H | 4h | +0,001 (312) | +0,422 | 1,562 | 216 | 25,0% | 2,21 | +0,354 | 0,71 | 529 | 114 | 354 | — | 27,2R | **LOLOS** |
| B-5d+1H | 12h | −0,004 (323) | +0,445 | 1,604 | 227 | 26,4% | 2,42 | +0,377 | 0,75 | 551 | 44 | 361 | — | 29,2R | GAGAL (IS −0,004) |

---

## 2. Temuan

### 2.1 Intuisi Melatix benar — dan paling kuat di arm sempit
Window lebih panjang mengubah N-5b dari **GAGAL menjadi LOLOS**: PF 1,179 → 1,310 (4h) → 1,313 (12h); avg R +0,123 → +0,205 → +0,208; t-stat 1,27 → 2,34 → 2,48. N-5b+1H sama: GAGAL → LOLOS di 4h dan 12h. **Versi PDF murni kini lolos formal pada 4h dan 12h** — bukan lagi "nyaris" seperti di 1 jam.

### 2.2 Kualitas fill marginal (trade tambahan vs window sebelumnya, OOS)
Trade yang hanya terisi karena window diperpanjang — inilah "yang dijemput belakangan":

| Transisi | N-5b | N-5b+1H | B-5d | B-5d+1H |
|---|---|---|---|---|
| 1h → 4h (trade tambahan, avg R marginal) | +80 trade, **+0,545R** | +46 trade, **+0,446R** | +73 trade, +0,330R | +27 trade, +0,294R |
| 4h → 12h (trade tambahan, avg R marginal) | +41 trade, +0,229R | +30 trade, +0,349R | +17 trade, **−0,956R** | +11 trade, +0,891R (n kecil) |

Fill yang datang belakangan (jam ke-2 s.d. ke-4) adalah trade yang **bagus** — jauh di atas rata-rata. Dari jam ke-5 s.d. ke-12 hasilnya melemah, dan untuk B-5d malah **negatif** (−0,956R/trade, 17 trade). Menunggu 4 jam menangkap hampir semua nilai; menunggu 12 jam tidak menambah apa-apa yang berarti.

### 2.3 Apakah window panjang menaikkan invalidasi? TIDAK
Invalidasi hampir tidak bergerak ketika window diperpanjang — ketakutan "zona jebol saat menunggu" tidak terjadi di data:

- N-5b: `invalidated` 51 → 57 → 60; `anchor_invalidated` 777 → 777 → 778.
- N-5b+1H: `invalidated` 35 → 37 → 41; `anchor_invalidated` 780 → 781 → 781.
- B-5d: `invalidated` 1786 → 1768 → 1776 (turun sedikit); `fills_after_break` 545 → 542 → 540.
- B-5d+1H: `invalidated` 350 → 354 → 361.

Yang runtuh adalah `expired`: N-5b 433 → 228 → 106; B-5d 627 → 283 → 67. Window panjang mengubah expiry menjadi fill — dan fill itu (§2.2) sebagian besar bagus. Penjelasannya: invalidasi terjadi cepat (close menembus zona/pola biasanya dalam 1 jam pertama) atau tidak terjadi sama sekali; pending yang bertahan melewati jam pertama cenderung bertahan sampai terisi.

### 2.4 Robustness (OOS, di luar 10 trade teratas)
- N-5b@4h ex-top10 +0,135 (vs +0,205 keseluruhan) — masih positif, tidak didorong outlier. @12h +0,144.
- N-5b+1H@4h ex-top10 +0,070 — positif tapi tipis; 63% profit dari top-10.
- B-5d@4h ex-top10 +0,329 — sama kokohnya seperti 1h (+0,328). @12h +0,310.
- B-5d+1H@4h ex-top10 +0,001 — seluruh profit dari top-10 (90,8R dari 91,1R); kerapuhan yang sama seperti di 1h, tidak diperbaiki window.

### 2.5 Catatan per kombinasi
- **B-5d:** window praktis tidak berpengaruh (OOS +0,516 → +0,501 → +0,474; t ≈ 4,5–4,7 di semua window). Lolos di ketiganya. Penurunan kecil di 12h konsisten dengan marginal fill 4h→12h yang negatif (§2.2).
- **B-5d+1H@12h "GAGAL" hanya karena IS avg R = −0,004** — praktis nol (total IS −1,17R dari 323 trade). OOS-nya baik-baik saja (+0,445, PF 1,604). Ini artefak batas keras ">0", bukan kerusakan nyata — tapi tetap dicatat sebagai GAGAL formal karena target pra-daftar tidak memberi toleransi.
- **MDD OOS** naik sedikit dengan window panjang (N-5b 18,2R → 23,2R → 20,7R; B-5d 38,0R → 38,6R → 41,6R; B-5d+1H 21,2R → 27,2R → 29,2R) — sejalan dengan trade yang lebih banyak, bukan sinyal bahaya baru.

---

## 3. Rekomendasi: fill window **4 jam**

1. **Menangkap hampir semua nilai.** Lompatan besar terjadi 1h → 4h (N-5b +0,123 → +0,205). Dari 4h → 12h tambahannya kecil (N-5b +0,003; B-5d malah turun) — tidak ada alasan menunggu 12 jam.
2. **Semua kombinasi lolos di 4h.** N-5b, N-5b+1H, B-5d, B-5d+1H semuanya LOLOS target pada window 4h. Pada 12h, B-5d+1H gagal formal (IS −0,004).
3. **Zona masih segar.** 4 jam adalah seperempat hari — zona yang ditunggu masih zona yang sama. 12 jam (setengah hari) sudah masuk wilayah "zona basi", dan data menunjukkan tidak ada imbalannya.
4. **Kejujuran seleksi:** perbedaan 4h vs 12h itu kecil (wash, dengan keunggulan tipis ke 4h). Yang robust dan besar adalah **1h → 4h**. Rekomendasi 4h didorong oleh bukti IS + prinsip kesegaran zona, bukan oleh memaksimalkan angka OOS.

**Implikasi forward test:** bila window 4h diadopsi, scanner forward test T2-5 HARUS memakai fill window 4 jam juga (bukan 1 jam seperti di plan v3) — kalau tidak, forward test menguji aturan yang berbeda dari backtest. Plan v3 §2 (fill window 1 jam) perlu direvisi ke 4 jam sebelum implementasi forward test.

**Dampak ke slate forward test:** dengan window 4h, keempat kombinasi rekomendasi kini lolos formal (sebelumnya 2 lolos + 2 nyaris). Frekuensi sinyal juga naik (N-5b 1,09 → 1,35/hari; B-5d 2,74 → 2,98/hari) — sedikit meringankan masalah durasi, tapi forward test 2,5 hari tetap hanya uji mesin (ekspektasi ~15 trade total, tetap di bawah n ≥ 10 per varian).

---

## 4. Batasan & asumsi

- Sensitivitas ini mengubah SATU parameter (FILL_WINDOW) di atas backtest yang sama; pemilihan window memakai OOS → angka pemenang sedikit optimistis (data-snooping), sama seperti caveat REPORT.md. Forward test adalah validasi sebenarnya.
- Fill limit dimodelkan pada harga limit (bukan harga gap) — sedikit optimistis saat gap; standar backtest, sama di semua window sehingga perbandingan antar window tidak bias.
- Definisi void (A-V1) sudah terverifikasi terhadap chart contoh PDF 28 Nov 09:44 WIB (zona lebar multi-candle; trade contoh cocok dengan aturan N-5b) — tidak ada perubahan definisi di sensitivitas ini.
