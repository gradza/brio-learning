# Audit Go/No-Go Fine-Tuning (493 r3) — satu halaman

## Tabel diagnosis
| Jenis | Bukti skenario | Dampak |
|---|---|---|
| Masalah data | 300 contoh, label 'urgent' tidak konsisten, hampir semua satu produk | Model belajar label kabur + sempit |
| Kebocoran evaluasi | 25% evaluasi parafrase dekat data latih | Skor internal 94% menggelembung |
| Pergeseran distribusi | Tiket nyata 71% vs baseline 78% | Gagal generalisasi ke produk/pola lain |

## Evaluasi ulang yang adil
Held-out baru terdedup semantik (bukan hanya exact-match), baseline
prompt few-shot terkuat pada kasus uji yang sama, penilaian buta,
laporan terpisah normal / edge / out-of-distribution, metrik format,
biaya+latensi, dan kegagalan kritis (darurat terlewat = gagal total).

## 6 kasus uji baru
Ada di main.py (2 normal, 2 edge, 2 adversarial/tidak-tahu) beserta
acuan dan alasan tidak boleh masuk data latih; kemiripan Jaccard
terhadap contoh latih < 0,5 terverifikasi saat run.

## Keputusan
REVISI, belum go (teks lengkap + ambang di keluaran main.py).
Alternatif bila ambang tak tercapai: prompt few-shot + RAG.
