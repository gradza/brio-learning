# Riset Own-Method v3 + Uji Adjust Parameter — Laporan Penelitian

Per 27 Nov 2026. **BACKTEST ONLY** — tidak ada perubahan pada live scanner,
ledger, atau cron; tidak ada forward test; tidak ada trade live. Forward test
own v1/v2 DIHENTIKAN atas keputusan Melatix 27 Nov 02:55 WIB (avg R hampir 0
yang paling bermasalah); cron forward test v1/v2 + cek 48 jam + evaluasi
2 Des sudah dinonaktifkan, ledger 0 posisi.

## 0. Ringkasan putusan

**v3c LAYAK diuji forward-test (paper) sebagai penantang — belum terbukti.**
v3c = v1.1 + invalidation exit EMA21-15M + leg 2,0×ATR + full exit di TP1
1,5R. Satu-satunya varian yang lolos target lengkap yang ditetapkan
sebelum melihat hasil: OOS **+0,151R**, PF 1,80, n=49, WR 44,9%,
fee-adj 0,04% +0,070, IS +0,079R, MDD 3,17R. Mekanismenya jelas dan
terukur: 37 SL penuh (v1.1) → 8; kerugian pre-TP1 rata-rata −0,09R;
hold 57 jam → 2,6 jam.

Tapi jujur: t-stat OOS +1,45 (tidak signifikan pada 95%), IS hanya
+0,079R (t +1,00), dan seleksi memakai OOS atas 12 varian → angka OOS
optimistis. **Forward test adalah validasi sebenarnya.** Bila forward
test gagal, jalur own-method perlu dipikirkan ulang secara fundamental
(logika entry yang berbeda), bukan tweak parameter lagi.

Kandidat kedua: **G6** (v1.1 tanpa gate volume) lolos kriteria grid
(OOS +0,133R, PF 1,247, n=40) tapi IS-nya hanya +0,031R — inkonsisten
IS→OOS, kemungkinan besar noise. Bukan penantang utama; paling banter
varian paralel bila Melatix menginginkannya.

Yang harus diputuskan Melatix: (a) setujui forward test paper v3c
(durasi yang disarankan 2 minggu atau sampai 30 closed trade, universe
top-100 OKX, risiko 0,5%/trade); (b) apakah G6 ikut dijalankan paralel;
(c) daftarkan v3c ke Space Uji Metode Trading (id baru) — implementasi
scanner v3 (exit EMA21-15M + leg 2,0 + full exit TP1) menunggu
persetujuan ini.

## 1. Target "avg R memadai" (ditetapkan sebelum melihat hasil)

Sebuah metode own dinyatakan layak diuji forward-test bila, walk-forward
IS 2024 / OOS Jan–Okt 2025, 15 simbol Binance USDT-perp:

| Kriteria | Ambang | Alasan |
|---|---|---|
| OOS avg R | ≥ +0,10R | Di atas breakeven dengan margin yang berarti; +0,10R ≈ +5% modal per 100 trade pada risiko 0,5% — cukup untuk menutupi biaya tak termodelkan (slippage, fill) |
| OOS profit factor | ≥ 1,2 | Menang harus membayar kalah dengan margin; PF 1,0 = coin-flip yang impas |
| OOS n | ≥ 30 | Aturan 30 trade kurikulum (L62) sebelum menilai sistem |
| OOS fee-adjusted 0,04% | > 0 | Edge harus bertahan pada fee round-trip 0,04% (skenario realistis) |
| IS avg R | > 0 | Arah konsisten IS → OOS; bila IS negatif tapi OOS positif, itu hampir pasti noise/regime luck |
| t-stat OOS (pendukung) | dilaporkan | t = mean / (sd/√n); n≈30–70 memberi daya statistik kecil, jadi t dipakai sebagai bukti pendukung, bukan gate keras |

Kriteria seleksi grid 2 SAMA dengan grid 1 (OOS avg R > 0, PF > 1, n ≥ 30)
ditambah fee-adjusted 0,04% > 0. OOS dipakai untuk seleksi → angka pemenang
bersifat optimistis (caveat data-snooping, §8); forward test tetap validasi
sebenarnya.

## 2. Anatomi masalah — mengapa avg R v1.1 hampir 0

Angka dari `backtest_results_v1.1.json` (terkoreksi; bug pembukuan TP1 sudah
diperbaiki — TP1_HALF = 0,5 × TP1_R):

| Metrik | IS 2024 | OOS 2025 |
|---|---|---|
| n / WR / avg R / PF | 38 / 47,4% / +0,219R / 1,415 | 31 / 41,9% / −0,001R / 0,999 |
| MDD | 4,49R | 4,50R |
| t-stat avg R | +0,94 (tidak bermakna) | −0,00 (nol persis) |
| Fee-adj 0,04% | — | −0,036R |

Alasan exit OOS (n=31): **SL penuh 17 (55%)**, TP1 lalu SL-BE 8, TP1 lalu
TP2 3, TP1 lalu timeout 2, timeout 1. TP1 tercapai 13/31 (42%).

Distribusi outcome OOS (31 trade): 17× −1,0R; 1× −0,50R; 8× +0,75R
(TP1 lalu BE); 1× +1,50R; 4× +1,61/+2,08/+2,76/+3,54R (TP1 lalu TP2).
Total −0,02R. Gambarannya: **yang kalah selalu kalah penuh −1R (17 kali),
yang menang kebanyakan cuma +0,75R (8 kali)** — hanya 4 trade yang membawa
ekor TP2. Ekspektasi dihancurkan oleh 17 SL penuh, bukan oleh kurangnya
pemenang besar.

Geometri R: jarak entry→SL median **3,55% dari harga** (mean 5,07%, maks
19,93%) — SL jauh secara harga, sehingga TP1 1,5R menuntut gerakan harga
~5%+ yang jarang terjadi. SL penuh hidup median 28 jam (mean 39,6 jam).

Corong sinyal backtest (v1.0, 64.320 langkah 15M × 15 simbol): zona
dibangun 1.051×, skor <4 memblokir 73.500× langkah, no-CHoCH 24.096×,
CHoCH tanpa reversal 1.074×, tanpa volume 122× → 69 sinyal. Diagnostik
live 27 Nov 02:40 WIB (`own-method/diag-2026-11-27.md`): 55 berbias →
7 berzona → 5 terskor → 3 lolos skor ≥4 → 2 tersentuh → 0 lolos CHoCH;
48/100 simbol tanpa zona valid (leg < 3×ATR H4); universe efektif 74
(26 listing baru < 205 candle D1). Near-miss: PUMP/DOT skor 5/5 sudah
touch, gagal di CHoCH.

Kesimpulan anatomi: masalah utama BUKAN frekuensi sinyal semata (itu
masalah kedua), melainkan **geometri dan exit**: SL penuh −1R terlalu
sering dan terlalu "penuh", sementara pemenang kebanyakan berhenti di
+0,75R. Dua tuas yang masuk akal: (a) potong kerugian sebelum mencapai
SL penuh saat pemicu LTF sudah terinvalidasi, (b) lebih banyak zona
(leg lebih kecil) agar n naik dan statistik bisa bicara.

## 3. Grid parameter atas v1.1 (Tugas 1)

Reproduksi G0 **LOLOS PERSIS** (IS +0,219R/n=38, OOS −0,001R/n=31 —
identik dengan `grid_results.json` terkoreksi). Kriteria lolos:
OOS avg R > 0, PF > 1, n ≥ 30, fee-adj 0,04% > 0.

| Kombinasi | IS avg R / PF / n | OOS avg R / PF / n | OOS WR | OOS MDD | Fee-adj 0,04% | Lolos? |
|---|---|---|---|---|---|---|
| G0 baseline v1.1 | +0,219 / 1,415 / 38 | −0,001 / 0,999 / 31 | 41,9% | 4,50R | −0,036 | ✗ |
| G1 leg 2,0×ATR | +0,149 / 1,275 / 72 | −0,067 / 0,885 / 48 | 41,7% | 7,00R | −0,149 | ✗ |
| G2 leg 2,0 + skor ≥3 | +0,079 / 1,136 / 106 | −0,057 / 0,902 / 76 | 42,1% | 14,08R | −0,119 | ✗ |
| G3 TP1 1,0R | +0,094 / 1,193 / 39 | +0,007 / 1,013 / 31 | 48,4% | 4,14R | −0,029 | ✗ (fee) |
| G4 SL 0,5 + leg 2,0 | +0,086 / 1,155 / 73 | −0,135 / 0,781 / 47 | 38,3% | 9,67R | −0,162 | ✗ |
| G5 SL 0,5 + skor ≥3 + TP1 1,0R + leg 2,0 | −0,029 / 0,947 / 110 | −0,082 / 0,840 / 76 | 48,7% | 13,59R | −0,108 | ✗ |
| **G6 tanpa gate volume (VOL 1,0×)** | **+0,031 / 1,053 / 55** | **+0,133 / 1,247 / 40** | **45,0%** | **4,73R** | **+0,099** | **✓** |
| G7 timeout 3 hari | +0,101 / 1,238 / 38 | +0,025 / 1,052 / 31 | 45,2% | 4,04R | −0,010 | ✗ (fee) |
| G8 leg 2,0 + TP1 2,0R | +0,159 / 1,267 / 72 | −0,171 / 0,750 / 47 | 31,9% | 10,88R | −0,254 | ✗ |

**Penilaian:** hanya G6 yang lolos — tapi lemah. IS-nya hanya +0,031R
(PF 1,053), jauh lebih lemah dari OOS-nya (+0,133R): pola terbalik
dari metode ber-edge (biasanya IS ≥ OOS). Melepas gate volume menambah
17 trade IS yang *menurunkan* IS dari +0,219 (G0) ke +0,031, tapi
menambah 9 trade OOS yang *menaikkan* OOS dari −0,001 ke +0,133 —
lebih mirip noise. OOS n=40 dengan sebaran ±~1R → standard error
≈ ±0,15R, jadi +0,133R itu <1 sigma dari nol. G6 TIDAK direkomendasikan
sebagai penantang utama.

Pelajaran grid: **melonggarkan leg (G1/G2/G8) menambah trade tapi
memperburuk OOS dan MDD membengkak** (sampai 14–19R di IS); SL 0,5×ATR
(G4/G5) memperburuk OOS; TP1 1,0R (G3) dan timeout 3 hari (G7)
positif mentah tapi gugur di fee 0,04%. Adjust parameter saja —
tanpa perubahan aturan exit — tidak memperbaiki v1.1. Catatan kecil:
field `timeout` di per-combo `backtest_results.json` G7 masih tertulis
"7 days" (string hardcode); nilai yang benar adalah 3 hari seperti
tercatat di `params` grid2_results.json, dan hasil trade-nya memang
memakai timeout 3 hari (exit `timeout` OOS naik 1 → 4 vs G0).

Referensi grid 1 (terkoreksi): tidak ada kombinasi yang lolos bermakna
(satu-satunya "lolos", SL 0,5/skor ≥3/TP1 2R, OOS +0,018R dengan IS
+0,003R — breakeven di mana-mana, MDD 13,06R).

## 4. Desain v3 (ditetapkan sebelum melihat hasil v3)

**Nama:** Brio Top-Down Confluence + EMA21 Invalidation Exit.

Arsitektur tetap (kurikulum L62: bias HTF → pullback → konfirmasi →
eksekusi): bias D1 (close vs EMA200 + struktur HH/HL) → zona H4 golden
zone 0,618–0,786 + skor ≥4 → timing 15M (CHoCH + reversal + volume
≥1,5×) → entry close candle konfirmasi. Yang dipertahankan dari v1.1:
skor ≥4 (skor ≥3 terbukti gagal OOS), TP1 1,5R + split 50% + TP2 Fib
161,8%, SL zona −0,25×ATR 1H, timeout 7 hari, kill-switch −2R/hari,
maks 4 paralel, risiko 0,5%/trade.

**Perubahan 1 (utama) — EMA21-15M invalidation exit.** Selama posisi
terbuka, bila sebuah candle 15M *close* kembali menembus EMA21(15M)
melawan arah trade (long: close < EMA21; short: close > EMA21), tutup
seluruh posisi tersisa di harga pasar (sebelum TP1: outcome = signed R
saat itu; sesudah TP1: outcome = +0,75R + 0,5 × signed R). Aturan
konservatif yang lama tetap menang pada candle yang sama (SL dulu, lalu
TP1/TP2/BE, baru invalidation). Dasar:
- Analisis SL-reversal 24 Nov 2026 (metode MK): ~50% trade yang kena SL
  sempat close kembali menembus EMA21 sebelum SL kena; median puncak
  tiba 1 candle setelah entry; 79–84% puncak adalah wick rejection.
- Anatomi v1.1 (§2): 17 SL penuh OOS — memotong sebagian saja dari
  −1R menjadi ~−0,3R sudah mengubah total OOS secara material
  (ilustrasi: 8 dari 17 SL dipotong ke −0,3R ≈ +5,6R ≈ +0,18R/trade).
- Kurikulum: L20 (EMA sebagai rezim), L19 (CHoCH — bila karakter
  berbalik, tesis LTF gugur), L62 (exit berbasis invalidasi, bukan
  hanya SL/TP statis).

**Perubahan 2 — leg minimum 3×ATR → 2×ATR H4.** Lebih banyak zona
valid (diagnostik: 48/100 simbol gagal di gerbang ini), n naik,
statistik lebih bisa bicara. Harga: zona dari leg yang lebih kecil
lebih berisik — itulah yang diukur oleh ablasi.

**Varian yang diuji:**
- v3sanity: flag mati, parameter v1.1 — harus mereproduksi v1.1 persis.
- v3a: invalidation exit SAJA (leg 3,0) — mengisolasi aturan baru.
- v3: invalidation exit + leg 2,0 — kandidat v3.
- v3c: v3 + full exit di TP1 (tanpa split/TP2) — menguji apakah struktur
  split memang menghasilkan nilai (sisa posisi pasca-TP1 bernilai
  +0,60R per trade yang kena TP1 di OOS v1.1 — jadi split harus
  dibuktikan, bukan diasumsikan).

**Yang sengaja TIDAK diubah:** skor ≥3 (gagal OOS), SL 0,5×ATR (grid 1:
breakeven di mana-mana), pelonggaran CHoCH (entry pada candle basi
berisiko; near-miss PUMP/DOT di live bisa saja terpicu candle
berikutnya), gate bias D1 (L46: filter bias HTF adalah bukti kurikulum
terkuat), TP2 Fib 161,8% (diuji lewat v3c, bukan dihapus diam-diam).

## 5. Hasil backtest v3

Sanity check **LULUS**: engine v3 dengan flag mati mereproduksi v1.1
persis (IS +0,219R/n=38, OOS −0,001R/n=31). Semua angka di bawah memakai
pembukuan TP1 yang benar (TP1_HALF = 0,5 × TP1_R).

| Varian | IS avg R / PF / n / WR | OOS avg R / PF / n / WR | OOS MDD | OOS t | Fee-adj OOS 0,04% |
|---|---|---|---|---|---|
| v1.1 (kontrol) | +0,219 / 1,415 / 38 / 47,4% | −0,001 / 0,999 / 31 / 41,9% | 4,50R | −0,00 | −0,036 |
| v3a (invalidation exit saja) | −0,007 / 0,958 / 40 / 35,0% | **+0,170 / 2,54 / 31 / 54,8%** | 1,49R | +1,72 | +0,135 |
| v3 (exit + leg 2,0) | +0,020 / 1,099 / 75 / 34,7% | +0,098 / 1,52 / 49 / 44,9% | 3,17R | +1,04 | +0,017 |
| **v3c (v3 + full exit TP1)** | **+0,079 / 1,397 / 75 / 34,7%** | **+0,151 / 1,80 / 49 / 44,9%** | **3,17R** | **+1,45** | **+0,070** |

Target §1 (OOS avg R ≥ +0,10, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0,
IS avg R > 0): **hanya v3c yang lolos penuh**. v3 nyaris lolos (OOS
+0,098 — kurang 0,002R dari ambang). v3a lolos OOS dengan margin besar
tapi **gagal IS** (−0,007) sehingga tidak lolos target lengkap.

**Mekanisme — aturan exit mengubah karakter sistem total:**
- SL penuh: v1.1 = 37 trade → v3a = 3, v3/v3c = 8. Alasan exit OOS v3c:
  early-exit 36, SL 4, TP1-full 9.
- Kerugian pre-TP1 pada early exit rata-rata hanya **−0,03R (v3a) /
  −0,09R (v3/v3c)** (min −0,63R) — EMA21-15M berada dekat entry,
  sehingga trade yang gagal tercoret hampir di breakeven, bukan −1R.
- Hold rata-rata: 56,9 jam (v1.1) → 3,4 jam (v3a) / 2,9 jam (v3) /
  2,6 jam (v3c). Sistem berubah dari swing lebar menjadi invalidation
  cepat.
- Standar deviasi outcome: 1,28–1,43R (v1.1) → 0,55–0,73R (v3*) —
  varians terkompresi, itulah sebab PF melonjak (OOS PF 2,54 v3a /
  1,80 v3c) meski mean hanya +0,15–0,17R.
- Sinyal: 69 (v1.1) → 71 (v3a) → 124 (v3/v3c, berkat leg 2,0×ATR).

**Peringatan jujur:**
- **v3a tidak konsisten IS→OOS** (IS −0,007 vs OOS +0,170): nilai
  aturan exit ini tergantung rezim. Di IS 2024, exit dini memotong
  12 trade yang seharusnya mencapai TP1 (TP1-hit 17 → 5); di OOS
  ia menyelamatkan 16 SL penuh (17 → 1). Leg 2,0 memperbaiki sisi IS
  (v3/v3c IS positif), tapi IS v3c hanya +0,079R dengan t +1,00 —
  lemah.
- **Tidak ada t-stat yang signifikan pada 95%**: t OOS tertinggi
  adalah v3a +1,72; v3c +1,45; v3 +1,04. Dengan n≈30–50, CI 95%
  avg R masih lebar (±0,3–0,5R).
- **Seleksi memakai OOS** (3 varian v3 + 9 kombinasi grid = 12
  tatapan ke OOS) → angka OOS v3c (+0,151R) optimistis. v3c adalah
  kandidat terbaik yang lolos saringan, BUKAN metode yang terbukti.
- Per-symbol OOS v3c tersebar merata (BTC 5, ETH 4, SOL 6, AVAX 6,
  DOT 5, dst.; LTC/NEAR 0) — tidak ada satu simbol yang mendominasi.

## 6. Perbandingan v1.1 vs v2 vs grid terbaik vs v3

| Metode | IS avg R / PF / n | OOS avg R / PF / n | OOS WR | OOS MDD | Fee-adj 0,04% | OOS t | Lolos target? |
|---|---|---|---|---|---|---|---|
| v1.1 (dihentikan) | +0,219 / 1,415 / 38 | −0,001 / 0,999 / 31 | 41,9% | 4,50R | −0,036 | −0,00 | Tidak |
| v2 D2 (exit Fib 0,618) | +0,190 / — / 38 | +0,019 / 1,034 / 31 | 41,9% | 3,89R | −0,016 | +0,08 | Tidak |
| G6 grid (tanpa gate volume) | +0,031 / 1,053 / 55 | +0,133 / 1,247 / 40 | 45,0% | 4,73R | +0,099 | ~+0,9 | Ya (grid), tapi IS lemah |
| v3a (exit saja) | −0,007 / 0,958 / 40 | +0,170 / 2,54 / 31 | 54,8% | 1,49R | +0,135 | +1,72 | Tidak (IS negatif) |
| v3 (exit + leg 2,0) | +0,020 / 1,099 / 75 | +0,098 / 1,52 / 49 | 44,9% | 3,17R | +0,017 | +1,04 | Nyaris (kurang 0,002R) |
| **v3c (v3 + full exit TP1)** | **+0,079 / 1,397 / 75** | **+0,151 / 1,80 / 49** | **44,9%** | **3,17R** | **+0,070** | **+1,45** | **Ya (penuh)** |

(t-stat v2 D2 dihitung dari avg/sd/n pada data v2; G6 t-stat
diperkirakan dari sebaran trade.)

Pola yang konsisten: **satu-satunya perubahan yang menggerakkan OOS
secara material adalah aturan exit** — invalidation exit EMA21
(v3a/v3/v3c) menaikkan OOS dari −0,001 ke +0,098…+0,170, sementara
semua adjust parameter (grid 1 + grid 2, 17 kombinasi) mentok di
breakeven kecuali satu pemenang yang lemah (G6). Exit Fib 0,618 (v2)
hampir tidak mengubah apa pun (+0,019R). Kesimpulan metodologis:
ekspektasi sistem ini ditentukan oleh **bagaimana kerugian dipotong**,
bukan oleh seberapa ketat filter entry-nya.

## 7. Putusan

**v3c LAYAK diuji forward-test (paper) sebagai penantang.** Ini
keputusan model turnamen: v3c membuktikan diri di backtest (satu-satunya
yang lolos target lengkap yang ditetapkan sebelum melihat hasil), jadi
ia berhak menantang di forward test. v1.1/v2 tetap dihentikan — hasil
mereka (avg R ~0) tidak berubah oleh riset ini.

**Yang direkomendasikan:**
1. Forward test paper v3c (scanner baru dari engine v3: exit EMA21-15M
   + leg 2,0×ATR + full exit TP1 1,5R; skor ≥4 dan semua aturan lain
   sama dengan v1.1), universe top-100 OKX, risiko 0,5%/trade,
   **durasi 2 minggu atau sampai 30 closed trade** (bukan 1 minggu:
   laju backtest ~1,2 sinyal/hari pada 100 simbol, hold ~2,6 jam —
   1 minggu hanya menghasilkan ~8 closed trade, terlalu sedikit untuk
   dinilai).
2. Kriteria evaluasi forward test (ditetapkan sekarang, sebelum jalan):
   avg R > 0 dan PF > 1 pada ≥30 closed trade, atau evaluasi interim
   bila 2 minggu habis dengan <15 closed (metode terlalu selektif
   untuk live).
3. G6 (tanpa gate volume) TIDAK dijalankan sebagai penantang utama.
   Bila Melatix menginginkan, G6 boleh jalan paralel sebagai varian
   paper kedua — tapi ekspektasi jujurnya adalah kembali ke breakeven.
4. v3 (versi split) disimpan sebagai fallback bila v3c gagal di
   forward test — selisih keduanya hanya struktur TP1 (split vs full
   exit), jadi hasil v3c memberi informasi tentang v3 juga.

**Yang TIDAK direkomendasikan:** menganggap v3c "terbukti" dari
backtest ini; mengubah parameter lagi tanpa forward test; atau
menghidupkan kembali v1.1/v2. Bila forward test v3c gagal (avg R ≤ 0
atau <15 closed dalam 2 minggu), jalur own-method perlu dipikirkan
ulang secara fundamental — mis. logika entry yang berbeda (bukan
CHoCH 15M + zona H4), atau menerima bahwa pendekatan top-down
confluence ini tidak punya edge pada data yang tersedia.

**Langkah berikut (menunggu keputusan Melatix):** bangun scanner v3c
(dari `engine_v3/`, bukan dari live scanner v1/v2), daftarkan metode
baru ke Space Uji Metode Trading (id baru — id 1–7 sudah terpakai),
buat cron forward test + evaluasi. TIDAK ADA yang diimplementasikan
sebelum Melatix menyetujui.

## 8. Caveat

- Data-snooping: OOS 2025 dipakai untuk seleksi grid dan desain v3
  (aturan invalidation exit dipilih berdasarkan analisis SL-reversal
  yang memakai data yang sama) → angka OOS pemenang optimistis.
  Forward test adalah validasi sebenarnya; v3 yang "lolos" di sini
  tetap harus membuktikan diri di forward test sebelum dipakai.
- Satu rezim: IS 2024 + OOS 2025 adalah 22 bulan data Binance, 15
  simbol liquid. Tidak ada jaminan rezim 2026 (pasca-crash Nov 2026)
  berperilaku sama.
- Model fill optimistis: entry diasumsikan ter-fill di close konfirmasi
  (limit-fill tidak dimodelkan), tanpa slippage; fee dihitung terpisah.
- n kecil: n OOS ≈ 30–70 → CI 95% avg R lebar (±0,3–0,5R); putusan
  "lolos" pada ambang +0,10R tetap rapuh secara statistik dan harus
  dibaca bersama t-stat dan konsistensi IS→OOS.
- Crash 20–21 Nov 2026 di luar jendela backtest (aturan Melatix).

## 9. File

- `v3_runner.py` — runner v3 (sanity + v3a/v3/v3c)
- `engine_v3/` — salinan engine (own_rules.py + backtest.py + data symlink)
- `grid2/` — grid parameter atas v1.1 (grid2_results.json)
- `v3_results.json` — ringkasan hasil v3
- Referensi: `../own-method/BACKTEST-REPORT.md`,
  `../own-method/grid/grid_results.json`,
  `../own-method-v2/BACKTEST-REPORT.md`,
  `../own-method/diag-2026-11-27.md`
