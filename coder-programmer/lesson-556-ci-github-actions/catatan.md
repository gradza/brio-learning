# 556 CI/CD GitHub Actions

## Konsep (kata sendiri)
CI menguji tiap push/PR di runner bersih; job/step berurutan, gagal satu = pipeline merah; cache mempercepat bukan mengganti instalasi; secrets di GitHub Secrets. CD setelah CI andal.

## Refleksi
Test sengaja gagal membuktikan pipeline benar-benar menjaga, bukan hiasan.

## Kuis
Manfaat CI di PR? Mendeteksi test gagal sebelum kode digabungkan (opsi indeks 1).

## Catatan jujur
Workflow ditulis lokal, TIDAK dijalankan di GitHub (tanpa commit/push); pipeline disimulasi Python. Tanpa commit GitHub.
