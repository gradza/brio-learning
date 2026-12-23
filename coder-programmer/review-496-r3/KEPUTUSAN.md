# Catatan keputusan (496 r3)

Konteks: proyek unggulan menyimpan secret lewat environment variable
dan rotasi, bukan file config ter-commit.
Alternatif: secret manager kredensial berumur pendek (lebih kuat,
lebih kompleks); file config terenkripsi di repo (mudah dibagikan,
kunci dekripsi tetap harus disimpan).
Trade-off: env var sederhana dan rotasi tanpa ubah kode, tetapi
berumur panjang di server dan audit per pemakaian lemah.
Tinjau ulang bila: banyak layanan berbagi secret yang sama, audit
akses diwajibkan, atau deploy ke produksi sungguhan.
Klaim dilunakkan: bukan "siap produksi", melainkan "siap didemokan
lokal, belum di-deploy".
