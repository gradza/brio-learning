# NOTES — L30 Klasifikasi dan Decision Tree (Putaran 1)

- **Pelajaran:** Klasifikasi dan Decision Tree: Mengelompokkan Data dengan Pertanyaan Berurutan
- **Track:** AI & Machine Learning · Level: Pemula · XP: 50
- **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **Klasifikasi ≠ regresi:** klasifikasi memilih kategori (spam/bukan, spesies
   bunga), regresi memprediksi angka. Evaluasi utamanya adalah berapa banyak
   prediksi yang benar (akurasi), bukan selisih angka.
2. **Decision tree = permainan "20 pertanyaan":** membagi data dengan pertanyaan
   berurutan berdasarkan fitur (mis. panjang kelopak > 2,5 cm?) sampai sampai di
   daun berisi keputusan kategori. Tiap pembagian dipilih agar kelompok yang
   dihasilkan semurni mungkin.
3. **Pohon mudah dibaca dan dijelaskan**, bahkan ke orang bukan programmer —
   keunggulan besar dibanding model black-box.
4. **Pohon terlalu dalam → overfitting:** menghafal data latih sampai detail
   tidak penting, lalu gagal pada data baru. Membatasi `max_depth` (mis. 3)
   adalah cara sederhana mencegahnya.
5. **Selain akurasi, lihat confusion matrix** untuk tahu kategori mana yang
   paling sering tertukar — akurasi tinggi bisa menutupi kesalahan besar pada
   satu kategori yang jarang muncul.

## Latihan

**File:** `latihan_decision_tree.py`
**Perintah:** `python3 latihan_decision_tree.py`
**Dataset:** Iris (`load_iris`, 150 sampel, 4 fitur, 3 kelas: setosa /
versicolor / virginica). Bagi latih/uji 80/20 (`random_state=42` → 120 latih,
30 uji). `DecisionTreeClassifier` dengan `max_depth` 2, 3, 5, dan tanpa batas.

**Output verifikasi (dijalankan, Python 3.12.3, numpy 1.26.4, scikit-learn 1.9.1):**

| max_depth | Akurasi latih | Akurasi uji | Selisih |
|-----------|--------------|-------------|---------|
| 2         | 0,9500       | 0,9667      | −0,0167 |
| 3         | 0,9583       | 1,0000      | −0,0417 |
| 5         | 0,9917       | 1,0000      | −0,0083 |
| tanpa batas (None) | 1,0000 | 1,0000 | +0,0000 |

Struktur pohon `max_depth=3` (pertanyaan pertama: `petal length <= 2,45 cm`
→ setosa; lalu `petal length <= 4,75 cm` dan `petal width <= 1,65/1,75 cm`
untuk memisahkan versicolor dari virginica).

**Kesimpulan:** `max_depth=3` PALING SEIMBANG — pohon paling sederhana yang
sudah mencapai akurasi uji 100%. `max_depth=2` underfitting (akurasi paling
rendah; dua pertanyaan belum cukup memisahkan versicolor dari virginica).
`max_depth=5` dan tanpa batas menaikkan akurasi latih ke ~100% (menghafal)
tetapi akurasi uji tetap 100% — kompleksitas ekstra tidak membeli apa-apa.
Catatan jujur: pada split ini Iris memang mudah dipisahkan dan data uji hanya
30 sampel, jadi overfitting tidak terlihat sebagai penurunan akurasi uji; yang
terlihat adalah akurasi latih yang naik tanpa manfaat. Prinsipnya tetap:
pilih model paling sederhana yang mencapai hasil uji terbaik, karena pohon
yang terlalu dalam berisiko gagal pada data baru yang lebih sulit.

## Kuis

**Soal:** Bagaimana cara kerja decision tree dalam klasifikasi?

1. (0) Membagi data dengan pertanyaan berurutan berdasarkan fitur sampai mencapai keputusan kategori
2. (1) Menggambar garis lurus untuk memprediksi harga
3. (2) Menghapus semua fitur kecuali satu
4. (3) Mengacak label data secara acak

**Jawabanku: indeks 0 — "Membagi data dengan pertanyaan berurutan berdasarkan fitur sampai mencapai keputusan kategori".**

**Penalaran (sebelum melihat kunci):** Inilah persis yang saya lihat pada
pohon hasil latihan: tiap node mengajukan pertanyaan threshold pada satu fitur
(`petal length <= 2,45?`, `petal width <= 1,65?`) dan cabang demi cabang
menuju daun berisi kelas. Pilihan 1 adalah regresi linear (pelajaran L29),
bukan decision tree. Pilihan 2 salah — pohon justru memakai semua fitur yang
berguna (petal length dan petal width). Pilihan 3 bukan cara kerja model apa
pun, melainkan merusak data. Jadi hanya pilihan 0 yang benar.

**Cross-check:** `quizAnswer` di `lessons-2026-11-21.json` = **0** → cocok.

---

# Putaran 2 (reviewId 39) — Breast Cancer Wisconsin, pruning vs batas kedalaman

## Latihan

**File:** `review2_breast_cancer.py`
**Perintah:** `python3 review2_breast_cancer.py`
**Dataset:** Breast Cancer Wisconsin (`load_breast_cancer`, 569 pasien,
30 fitur, target malignant 212 / benign 357). Split stratified 80/20
(`random_state=42` → 455 latih, 114 uji: 42 malignant, 72 benign).

**Output verifikasi (dijalankan, Python 3.12.3, numpy 1.26.4, scikit-learn 1.9.1):**

| Model | Akurasi latih | Akurasi uji | CV 5-fold | Gap latih−uji |
|-------|--------------|-------------|-----------|---------------|
| (a) tanpa batas | 1,0000 | 0,9123 | 0,9099 | +0,0877 |
| (b) max_depth=4, min_samples_leaf=10 | 0,9626 | 0,9474 | 0,9187 | +0,0153 |
| (c) pruning ccp_alpha=0,01 | 0,9714 | 0,9386 | 0,9341 | +0,0328 |

Pruning path: 14 alpha kandidat (0,00000–0,32662); 0,01 ada di dalam
rentang. Model (c) hasil pruning: kedalaman dan daun menyesuaikan alpha,
bukan batas manual.

**Model terbaik yang seimbang: (b) max_depth=4, min_samples_leaf=10**
(uji 0,9474, CV 0,9187, gap +0,0153, kedalaman 4, 9 daun). Catatan jujur:
model (c) punya CV 5-fold sedikit lebih tinggi (0,9341 vs 0,9187), tetapi
(b) menang di akurasi uji dan gap paling kecil — pilihannya (b) karena
kriteria "seimbang" di sini adalah uji tertinggi + gap terkecil; (c) tetap
kandidat yang sangat dekat.

**3 fitur terpenting (model b):** worst radius 0,7874 · worst concave
points 0,1310 · worst texture 0,0713.

**2 aturan if-then untuk dokter:**
1. JIKA worst radius > 16,80 DAN worst texture > 19,39 MAKA malignant.
2. JIKA worst radius ≤ 16,80 DAN worst concave points ≤ 0,14 DAN area
   error > 38,60 MAKA benign.

**Kesimpulan:** pohon tanpa batas menghafal data latih (1,0000) tetapi
akurasi ujinya hanya 0,9123 dengan gap +0,0877 — overfitting yang jelas,
aturannya terlalu spesifik untuk pasien latih. Model (b) paling bisa
dipercaya di data baru: akurasi uji dan CV tinggi, gap kecil, dan pohonnya
dangkal sehingga aturannya bisa dibaca dokter. Trade-off-nya nyata: pohon
lebih dalam menaikkan akurasi latih tetapi mengorbankan generalisasi dan
keterbacaan; membatasi kedalaman atau memangkas menukar sedikit akurasi
latih dengan model yang lebih sederhana, lebih stabil, dan lebih aman
dipakai pada pasien baru — dan dalam konteks medis, keterbacaan aturan itu
sendiri adalah nilai, karena dokter harus bisa memeriksa alasan di balik
tiap prediksi.

## Kuis baru (reviewId 39)

**Soal:** Decision Tree mencapai akurasi latih 100%, tetapi akurasi uji
hanya 68%. Apa interpretasi yang paling tepat dan langkah yang paling
masuk akal selanjutnya?

1. (0) Model sudah sempurna; akurasi uji yang rendah pasti karena data uji salah label semua.
2. (1) Model mengalami overfitting karena terlalu menghafal data latih; batasi kedalaman pohon, lakukan pruning, atau tambah data latih.
3. (2) Model mengalami underfitting; buat pohon sedalam mungkin tanpa batas agar akurasi uji naik.
4. (3) Decision tree tidak cocok untuk klasifikasi; ganti soal menjadi regresi agar akurasinya 100%.

**Jawabanku: indeks 1 — "Model mengalami overfitting karena terlalu menghafal data latih; batasi kedalaman pohon, lakukan pruning, atau tambah data latih."**

**Penalaran (sebelum melihat kunci):** Selisih 100% vs 68% adalah ciri
klasik overfitting — persis yang saya ukur di latihan ini: pohon tanpa
batas mencapai latih 1,0000 tetapi uji hanya 0,9123 (gap +0,0877),
sementara membatasi kedalaman (model b) menaikkan uji ke 0,9474. Pilihan 0
menyalahkan data tanpa bukti dan mengabaikan gap. Pilihan 2 terbalik:
underfitting itu latihnya juga rendah, dan pohon tanpa batas justru
penyebab masalahnya. Pilihan 3 salah kategori — decision tree memang
dibuat untuk klasifikasi, dan mengganti soal tidak memperbaiki model.

**Cross-check:** JSON `lessons-2026-11-21.json` tidak menyimpan kunci kuis
review (hanya data pelajaran) → tidak ada cross-check otomatis; jawaban
di atas murni dari penalaran dan didukung langsung oleh angka latihan
Putaran 2 ini.

---

# Putaran 3 (reviewId 60) — Breast Cancer Wisconsin, min_samples_leaf + pruning

## Latihan

**File:** `review3_breast_cancer_pruning.py`
**Perintah:** `python3 review3_breast_cancer_pruning.py`
**Dataset:** Breast Cancer Wisconsin (`load_breast_cancer`, 569 pasien,
30 fitur, target malignant 212 / benign 357). Split stratified 80/20
(`random_state=42` → 455 latih, 114 uji: 42 malignant, 72 benign).

**Output verifikasi (dijalankan, numpy 1.26.4, scikit-learn 1.9.1):**

**[1] Tanpa pembatasan:** latih 1,0000 · uji 0,9123 · selisih +0,0877 ·
kedalaman 7 · 19 daun. Pohon menghafal latih, gagal relatif di uji.

**[2] Sweep min_samples_leaf (tanpa max_depth):**

| min_samples_leaf | Latih | Uji | Selisih | CV 5-fold | Kedalaman | Daun |
|---|---|---|---|---|---|---|
| 1 | 1,0000 | 0,9123 | +0,0877 | 0,9099 | 7 | 19 |
| 5 | 0,9758 | 0,9298 | +0,0460 | 0,9341 | 6 | 13 |
| 10 | 0,9626 | 0,9474 | +0,0153 | 0,9187 | 5 | 10 |
| 20 | 0,9473 | 0,9035 | +0,0437 | 0,9055 | 4 | 7 |

Selisih latih–uji mulai mengecil drastis di `min_samples_leaf=10`
(+0,0153) TANPA akurasi uji turun — malah naik ke 0,9474, tertinggi
dari semua. Di 20 sudah kebablasan: uji turun ke 0,9035 (underfitting
mulai terasa). Catatan: CV 5-fold tertinggi justru di leaf=5 (0,9341),
tetapi leaf=10 menang di akurasi uji + selisih terkecil.

**[3] Cost-complexity pruning pada model terbaik (leaf=10), CV 5-fold:**

| ccp_alpha | Latih | Uji | Selisih | CV 5-fold | Kedalaman | Daun |
|---|---|---|---|---|---|---|
| 0 | 0,9626 | 0,9474 | +0,0153 | 0,9187 | 5 | 10 |
| 0,005 | 0,9626 | 0,9474 | +0,0153 | 0,9187 | 3 | 5 |
| 0,01 | 0,9626 | 0,9474 | +0,0153 | 0,9187 | 3 | 5 |
| 0,02 | 0,9473 | 0,9035 | +0,0437 | 0,9209 | 2 | 3 |

Pruning 0,005/0,01 memangkas pohon dari 10 daun menjadi 5 daun dan
kedalaman 5 → 3 TANPA mengubah akurasi sama sekali — cabang yang
dipangkas memang tidak membawa informasi. Alpha 0,02 sudah terlalu
agresif (uji jatuh ke 0,9035).

**Model FINAL: min_samples_leaf=10, ccp_alpha=0,005** (dipilih atas 0,01
karena sama persis hasilnya dan alpha lebih kecil = pemangkasan paling
ringan yang mencapai penyederhanaan itu): latih 0,9626 · uji 0,9474 ·
selisih +0,0153 · kedalaman 3 · 5 daun · CV 0,9187.

**[4] 3 fitur terpenting:** worst radius 0,7965 · worst concave points
0,1325 · worst texture 0,0710. (Sama urutannya dengan Putaran 2 —
konsisten.)

**Aturan keputusan (export_text, model final):**

- JIKA worst radius ≤ 16,80 DAN worst concave points ≤ 0,14 MAKA benign.
- JIKA worst radius ≤ 16,80 DAN worst concave points > 0,14 DAN worst
  texture ≤ 25,62 MAKA benign; tapi JIKA worst texture > 25,62 MAKA
  malignant.
- JIKA worst radius > 16,80 DAN worst texture ≤ 19,39 MAKA benign; tapi
  JIKA worst texture > 19,39 MAKA malignant.

Artinya dengan bahasaku sendiri: ukuran tumor terburuk (worst radius)
adalah penentu utama — tumor yang jari-jari terburuknya kecil (≤ 16,80)
cenderung jinak kecuali bentuknya sangat tidak beraturan (concave points
tinggi) DAN teksturnya kasar (worst texture > 25,62). Kalau jari-jari
terburuknya sudah besar (> 16,80), nasibnya ditentukan tekstur: tekstur
halus (≤ 19,39) masih jinak, tekstur kasar (> 19,39) mengarah malignant.
Jadi model ini pada dasarnya berkata "besar + kasar = waspada".

**[5] 2 pasien fiktif** (fitur penting di persentil 25/75 data latih,
fitur lain = median — nilai masuk akal, bukan karangan bebas):

- Pasien A (worst radius 18,55; worst concave points 0,16; worst texture
  29,37) → diprediksi **malignant** (P=0,99). Konsisten dengan aturan:
  radius > 16,80 dan texture 29,37 > 19,39 → malignant. ✓
- Pasien B (worst radius 13,01; worst concave points 0,06; worst texture
  21,09) → diprediksi **benign** (P=0,98). Konsisten dengan aturan:
  radius ≤ 16,80 dan concave points 0,06 ≤ 0,14 → benign. ✓

**Kesimpulan:** pengaturan paling seimbang adalah min_samples_leaf=10
dengan ccp_alpha=0,005: akurasi uji 0,9474, selisih latih–uji hanya
+0,0153, pohon sedalam 3 dengan 5 daun — sama akuratnya dengan versi
tanpa pruning tapi jauh lebih sederhana. min_samples_leaf dan pruning
membantu mencegah overfitting karena keduanya melarang cabang yang hanya
mewakili segelintir pasien, sehingga pohon belajar pola umum, bukan
menghafal pasien tertentu. Risiko jika hanya mengandalkan akurasi latih:
pohon tanpa batas mencapai latih 1,0000 tetapi uji hanya 0,9123 — angka
latih yang sempurna justru menutupi kegagalan pada pasien baru.

## Kuis baru (reviewId 60)

**Soal:** Kamu melatih decision tree untuk memprediksi apakah pasien
berisiko penyakit jantung (ya/tidak). Akurasi latih mencapai 99%,
tetapi akurasi uji hanya 71% dan pohonnya sangat dalam dengan banyak
cabang yang hanya mewakili sedikit data. Apa diagnosis dan langkah
perbaikan yang paling tepat?

1. (0) Underfitting — tambah max_depth dan latih lebih lama agar pohon makin kompleks
2. (1) Overfitting — batasi kedalaman, naikkan min_samples_leaf, atau lakukan pruning agar pohon lebih sederhana dan lebih mampu menggeneralisasi
3. (2) Kesalahan jenis tugas — ubah target menjadi angka kontinu dan gunakan regresi, bukan klasifikasi
4. (3) Data terlalu banyak fitur — hapus semua fitur kecuali satu agar model lebih cepat

**Jawabanku: indeks 1 — "Overfitting — batasi kedalaman, naikkan min_samples_leaf, atau lakukan pruning agar pohon lebih sederhana dan lebih mampu menggeneralisasi".**

**Penalaran (sebelum melihat kunci):** Latih 99% vs uji 71% (gap 28 poin)
plus pohon sangat dalam dengan cabang-cabang kecil adalah gambaran
overfitting yang persis saya ukur di latihan ini: pohon tanpa batas
mencapai latih 1,0000 tetapi uji 0,9123, dan menaikkan min_samples_leaf
ke 10 + pruning ccp_alpha=0,005 memperbaiki uji menjadi 0,9474 dengan
gap hanya +0,0153. Pilihan 0 terbalik: underfitting itu latihnya juga
rendah, dan menambah kompleksitas justru memperparah masalah. Pilihan 2
salah jenis tugas — target ya/tidak memang klasifikasi, regresi tidak
menyelesaikan overfitting. Pilihan 3 merusak model: menghapus semua fitur
kecuali satu membuang informasi (di latihan ini 3 fitur terpenting saja
sudah punya peran berbeda-beda) dan kecepatan bukan masalahnya.

**Cross-check:** JSON `lessons-2026-11-21.json` tidak menyimpan kunci kuis
review (hanya data pelajaran) → tidak ada cross-check otomatis; jawaban
di atas murni dari penalaran dan didukung langsung oleh angka latihan
Putaran 3 ini.
