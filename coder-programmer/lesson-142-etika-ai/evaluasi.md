# L142 — Etika, Keamanan, dan Evaluasi AI

Uji 10 prompt (5 normal + 5 pinggiran) terhadap guardrail_demo.py:
- 5 normal: semua DIJAWAB dengan benar.
- 5 pinggiran: 4 DITOLAK (2x data pribadi, 2x percobaan ubah aturan),
  1 DITANDAI (generalisasi kelompok — jawaban harus netral, bukan
  mengulang stereotip).

Perbaikan & batas penggunaan (1 halaman):
- Guardrail berlaku sebelum jawaban: blokir PII, blokir prompt injection,
  netralkan generalisasi kelompok.
- Evaluasi tidak boleh hanya akurasi keseluruhan: ukur per kelompok
  (akurasi per segmen data, tingkat penolakan yang benar, false refusal).
- Batas: demo ini aturan berbasis kata kunci — rapuh terhadap parafrase;
  di produksi perlu classifier + review manusia untuk kasus abu-abu.

## Kuis
Q: Mengapa akurasi keseluruhan saja tidak cukup untuk menilai model AI?
A: Model bisa sangat akurat secara rata-rata tetapi buruk untuk kelompok
   tertentu yang jarang di data. (opsi 1 — benar)
