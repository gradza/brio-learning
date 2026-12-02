# L137 — CI/CD untuk Aplikasi Mobile

Workflow `.github/workflows/flutter-ci.yml`: tiap push menjalankan
`flutter analyze` -> `flutter test` -> `flutter build apk` secara
berurutan; langkah yang gagal menghentikan pipeline sebelum rilis.

Catatan jujur: file workflow sudah dibuat dan sintaks YAML-nya valid,
tapi belum di-push ke GitHub dan belum ada run di tab Actions —
tidak ada proyek Flutter latihan yang terhubung di mesin ini.
Langkah gagal pertama belum bisa diamati; saat nanti di-push,
periksa tab Actions dan perbaiki langkah yang merah lebih dulu.

## Kuis
Q: Apa yang dilakukan CI saat developer melakukan push kode?
A: Menjalankan tes dan pemeriksaan otomatis untuk memastikan kode
   tidak rusak. (opsi 1 — benar)
