# 548 Fetch API dan Async/Await

## Konsep (kata sendiri)
fetch mengembalikan Promise; await tidak membekukan UI. 404/500 tidak reject — wajib cek response.ok. UI empat keadaan: loading/sukses/kosong/error+retry.

## Refleksi
Memisahkan transport dari logika keadaan membuat error bisa diuji tanpa jaringan.

## Kuis
Fetch reject kapan? Saat kegagalan jaringan (opsi indeks 2); status HTTP tetap resolve.

## Catatan jujur
Transport palsu lokal, bukan panggilan JSONPlaceholder sungguhan; index.html hanya sketsa UI. Tanpa commit GitHub.
