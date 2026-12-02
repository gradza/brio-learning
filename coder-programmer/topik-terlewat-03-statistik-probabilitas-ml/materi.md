# Topik 1 — Statistik dan Probabilitas untuk ML

**Jalur:** AI · **Tanggal:** Sabtu 2026-11-21 · **Status:** Topik 1 yang terlewat dari set hari ini (tidak ada pelajarannya di Space — dipelajari sebagai latihan file nyata)

## 1. Mean, median, mode: tiga cara membaca "tengah"
- **Mean** (rata-rata): jumlah semua nilai / banyaknya nilai. Sensitif terhadap outlier.
- **Median**: nilai tengah setelah data diurutkan; kebal terhadap outlier.
- **Mode**: nilai yang paling sering muncul; satu-satunya ukuran tengah yang berlaku untuk data kategori.
- Contoh: nilai `[40, 70, 75, 80, 85, 90, 95, 100, 100, 100]` → mean 83,5, median 87,5, mode 100. Kalau satu siswa mendapat 0, mean jatuh tapi median hampir tidak bergerak — itulah alasan median dipakai untuk gaji (distribusi miring).

```python
import statistics
data = [70, 75, 80, 85, 90]
statistics.mean(data)    # 80.0
statistics.median(data)  # 80
statistics.mode(data)    # tidak ada mode tunggal di sini
```

## 2. Varians dan standar deviasi: seberapa menyebar data
- **Varians** (σ²): rata-rata kuadrat selisih tiap nilai terhadap mean. Satuannya kuadrat, sulit dibaca langsung.
- **Standar deviasi** (σ): akar kuadrat varians — satuannya sama dengan data, jadi mudah dibaca ("nilai ujian menyebar ±10 poin dari rata-rata").
- Dua kelas bisa punya mean sama (75) tapi std berbeda (5 vs 20): kelas kedua jauh lebih heterogen. Dalam ML, fitur dengan skala/sebaran berbeda perlu distandardisasi agar model tidak didominasi fitur berskala besar.

## 3. Distribusi normal: lonceng yang mengatur banyak hal
Distribusi normal ditentukan oleh mean (μ, posisi puncak) dan std (σ, lebar lonceng). Aturan empiris 68-95-99,7: ~68% data dalam μ±1σ, ~95% dalam μ±2σ, ~99,7% dalam μ±3σ. Banyak metode ML (mis. regresi linear, standardisasi z-score) mengasumsikan data mendekati normal. **Z-score** `z = (x − μ) / σ` mengubah nilai apa pun ke skala "berapa std dari mean".

## 4. Probabilitas dasar: peluang suatu kejadian
- Peluang `P(A)` antara 0 (mustahil) dan 1 (pasti). `P(bukan A) = 1 − P(A)`.
- **Independen**: `P(A dan B) = P(A) × P(B)` — mis. dua lemparan koin.
- **Kondisional**: `P(A|B)` = peluang A jika B sudah terjadi — dasar dari klasifikasi (peluang label given fitur).
- **Teorema Bayes**: `P(A|B) = P(B|A)·P(A) / P(B)` — fondasi Naive Bayes dan cara memperbarui keyakinan saat bukti baru datang. Dalam ML: prior × likelihood / evidence = posterior.

## 5. Korelasi: hubungan antar variabel (bukan sebab-akibat)
- **Korelasi Pearson** (r) dari −1 sampai +1: +1 = naik bersama sempurna, −1 = berlawanan sempurna, 0 = tidak ada hubungan linear.
- Korelasi 0,9 antara jam belajar dan nilai ujian bukan bukti jam belajar *menyebabkan* nilai naik — bisa ada faktor ketiga (motivasi). Korelasi juga buta terhadap hubungan non-linear (mis. parabola: r ≈ 0 padahal hubungannya kuat).
- Dalam ML: korelasi dipakai untuk memilih fitur (buang fitur yang hampir identik/redundan) dan mendeteksi kebocoran data (fitur yang berkorelasi ~1 dengan target patut dicurigai).

## 6. Statistik dalam praktik ML
- **Train/test split**: statistik (mean/std untuk scaling) harus dihitung dari data train saja, lalu diterapkan ke test — menghitung dari seluruh data adalah kebocoran (data leakage).
- **Outlier**: deteksi dengan z-score (|z| > 3) atau IQR (di luar Q1 − 1,5·IQR atau Q3 + 1,5·IQR).
- **Sampling**: dataset kecil yang tidak representatif membuat model bias; ukuran sampel dan cara pengambilan sampel sama pentingnya dengan algoritma.

## 7. Ringkasan rumus
| Ukuran | Rumus |
|---|---|
| Mean | Σx / n |
| Varians (populasi) | Σ(x − μ)² / n |
| Std dev | √varians |
| Z-score | (x − μ) / σ |
| Pearson r | cov(X,Y) / (σX · σY) |
| Bayes | P(A\|B) = P(B\|A)·P(A) / P(B) |
