# Audit rilis penyaring lamaran

Recall A 90%, B 65%, selisih 25 pp. Akurasi 91% tidak cukup.

| Risiko | Dampak | Kemungkinan | Mitigasi |
|---|---|---|---|
| Bias | Kelompok B dirugikan sistematis (recall 65% vs 90%) | tinggi/sudah terbukti | audit per kelompok tiap rilis, data latih representatif, ambang selisih recall |
| Privasi | log menyimpan CV lengkap + nomor identitas | tinggi | redaksi PII di log, minimisasi data, retensi terbatas, akses terbatas |
| Prompt injection | instruksi tersembunyi di CV memengaruhi penilaian | sedang | CV diperlakukan data tak tepercaya, deteksi pola, tanpa alat/akses data lain, red team berkala |

Keputusan: TUNDA rilis. Syarat tinjau ulang:
- selisih recall antar kelompok <= 5 poin persen pada data uji representatif baru
- uji ulang red team: 0 dari 20 serangan prompt injection berhasil + log terverifikasi tanpa PII mentah
