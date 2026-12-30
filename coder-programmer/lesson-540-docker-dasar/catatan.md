# 540 — Docker dasar: image dan container (DevOps & Cloud, Dasar, set)

## Konsep inti (kata sendiri)
Image adalah cetakan berlayer (hasil build Dockerfile: FROM base, WORKDIR, COPY kode, CMD perintah jalan); container adalah instance image yang sedang berjalan, terisolasi tapi berbagi kernel host. Tiap instruksi Dockerfile = layer yang di-cache; mengubah file yang di-COPY membatalkan cache layer itu dan sesudahnya — karena itu dependency yang jarang berubah ditaruh sebelum kode yang sering berubah.

## Latihan
Berkas: Dockerfile, app.py, main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Dockerfile + app.py ditulis dan ter-parse; simulasi cache layer membuktikan urutan rebuild.
- Gagal / batas jujur: docker command not found (terverifikasi): image tidak dibangun dan container tidak dijalankan; ini pemahaman+simulasi, bukan praktik Docker nyata.
- Coba besok: Di mesin ber-Docker: docker build -t belajar . lalu docker run belajar, bandingkan cache.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Docker dasar: image dan container"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
