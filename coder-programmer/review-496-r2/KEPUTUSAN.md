# Keputusan & Trade-off — proyek unggulan

Dipilih: secret dari environment variable + rotasi, bukan file config
ter-commit. Keuntungan: rotasi tanpa ubah kode, tidak ada secret di
riwayat. Kekurangan: env var berumur panjang di server tetap bisa
bocor dari proses; secret manager dengan kredensial berumur pendek
lebih kuat. Ubah keputusan bila: banyak layanan/manusia berbagi
secret yang sama, atau audit akses per pemakaian diwajibkan.
Alternatif nyata yang dibandingkan: file config terenkripsi di repo —
lebih mudah dibagikan, tetapi kunci dekripsinya tetap harus disimpan
di suatu tempat dan rotasinya menyentuh semua salinan repo.
