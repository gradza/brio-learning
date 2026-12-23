# Keputusan batch A/B/C (baseline v2.1, data v14, commit a3f9)

- A Senin: variasi normal
- B Rabu: bug pipeline/data rusak
- C 3 hari pasca-perbaikan: dugaan drift populasi/konsep

Batch B: JANGAN retrain dan jangan rollback model; perbaiki pipeline sumber data baru (missing pendapatan 18% sejak sumber itu aktif), isi ulang/backfill, validasi missing kembali ~1%. Melatih ulang dari data B berbahaya: model belajar pola data rusak (pendapatan hilang massal) sebagai sinyal, mengabadikan bug. Rollback hanya bila artefak model/data/kode ikut berubah, ke v2.1+data v14+commit a3f9 persis.

Batch C: pipeline sehat (missing 1%) tetapi usia rata-rata 35->48 dan akurasi 90%->78% bertahan 3 hari = drift populasi nyata. Kumpulkan data berlabel baru dari populasi sekarang, latih kandidat dengan versi data baru tercatat, sementara v2.1 tetap jalan dengan pemantauan; rollback tidak menyelesaikan drift.

Rilis kandidat: evaluasi pada data berlabel terbaru + segmen pengguna utama, shadow lalu canary 5%; rollback otomatis bila akurasi segmen utama turun >3 pp dari v2.1, missing >5%, atau positif menyimpang >5 pp dari shadow; promosi 100% setelah 7 hari canary bersih. Artefak disebut persis: model kandidat + versi data baru + commit kode, terdaftar di registry.
