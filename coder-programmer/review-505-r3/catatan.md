# Review 505 Ronde 3 — CI/CD Mobile

ReviewId: 378. `workflow.yml`: job quality (analyze+test) dan build debug
paralel, cache key hash `pubspec.lock`, concurrency per nomor PR dengan
cancel-in-progress, timeout-minutes 15/20, artifact APK debug hanya saat
sukses, retensi 7 hari, tanpa signing key/secret.

Catatan jujur: tidak ada PR/push GitHub sungguhan; `main.py` mensimulasikan
dan meng-assert pembatalan run lama, paralelisme, cache dingin vs hangat,
dan isi artifact (zip lokal berisi APK latihan + build-info, tanpa secret).

Tiga baris catatan:
1. Waktu dihemat: run cache hangat 5 menit vs dingin 9 menit (hemat 4 menit
   pada model lokal ini), dan paralel membuat durasi = job terlama, bukan jumlah.
2. Jika file lock berubah, hash berubah sehingga key baru: cache miss sekali,
   dependensi versi baru terpasang, lalu cache baru tersimpan.
3. Artifact bukan pengganti cache: artifact adalah hasil build untuk diunduh
   dan diuji reviewer dengan masa simpan pendek, sedangkan cache adalah
   dependensi untuk mempercepat run berikutnya; menukar keduanya membuat
   reviewer tidak bisa mengunduh hasil atau pipeline tetap lambat.

## Kuis
Jawaban saya: opsi ke-2 — cache untuk dependencies dengan key hash file lock,
artifact untuk APK/AAB hasil build. Alasan: masing-masing alat untuk tujuan
yang benar; key statis berisiko basi dan commit dependensi/APK mengotori repo.
