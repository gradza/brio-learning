# Review 505 Ronde 2 — CI/CD Mobile: Build dan Test Otomatis Setiap Pull Request

ReviewId: 371. Baseline run sukses terakhir dicatat 612 detik (angka latihan
lokal). Workflow ditingkatkan, bukan ditulis dari nol: `workflow.yml` memisah
analyze/test paralel, build-debug `needs: [analyze, test]`, cache key
OS + versi toolchain + hash `pubspec.lock`, concurrency per ref dengan
cancel-in-progress hanya untuk pull_request, artifact debug + laporan test
hanya saat sukses, nama memuat SHA, retention-days 7.

Catatan jujur: tidak ada push dua commit ke PR GitHub sungguhan dalam sesi ini;
perilaku pembatalan/cache-hit/artifact dibuktikan lewat simulasi lokal
`main.py` yang memodelkan aturan yang sama, bukan log GitHub Actions.

Refleksi tiga baris:
1. Risiko cache basi: key tanpa hash lockfile membuat dependensi lama dipakai
   diam-diam sehingga bug versi baru lolos; hash lockfile memaksa cache baru
   tepat saat dependensi berubah.
2. Build menunggu analyze dan test karena artifact dari kode yang gagal
   analisis/test tidak layak diuji manusia dan membuang waktu distribusi;
   `needs` menjadikan kedua gate syarat mutlak.
3. Pembatalan otomatis tidak untuk rilis karena run rilis harus tuntas dan
   teraudit; membatalkannya di tengah jalan bisa meninggalkan artifact
   setengah jadi dan jejak yang tidak jelas.

## Kuis
Pertanyaan: key cache agar cepat sekaligus benar setelah lockfile berubah?
Jawaban saya: opsi ke-3 — menggabungkan sistem operasi, versi toolchain, dan
hash lockfile. Alasan: OS/toolchain mencegah cache lintas platform yang tidak
kompatibel, hash lockfile memastikan perubahan dependensi menghasilkan key
baru (tidak basi), sedangkan key tetap/nama branch membuat cache basi dan
nomor run membuat cache tidak pernah hit.
