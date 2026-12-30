# 553 API di Flutter

## Konsep (kata sendiri)
Future async + timeout + cek statusCode; JSON -> model fromJson agar tipe jelas; UI loading/error/kosong/sukses; cek mounted sebelum setState setelah await.

## Refleksi
Model memisahkan bentuk API dari UI; mounted guard mencegah setState pada widget mati.

## Kuis
Kenapa cek mounted? Karena widget mungkin sudah tidak ada di layar (opsi indeks 1).

## Catatan jujur
SIMULASI Python: dart/Flutter tidak terpasang, main.dart hanya sketsa tidak dikompilasi, transport palsu. Tanpa commit GitHub.
