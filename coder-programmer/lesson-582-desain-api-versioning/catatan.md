# 582 — Desain API dan Versioning yang Tidak Menyiksa Pengguna
Track: Backend & API | 26 Des 2026

## Konsep (kata sendiri)
API yang baik mudah ditebak: kata benda jamak /api/v1/produk, metode sesuai makna (GET baca, POST buat, PATCH ubah sebagian, DELETE hapus), status jujur (201 dibuat, 404 tidak ada, 422 validasi), format error konsisten {kode,pesan}. Daftar wajib pagination (?page&limit + meta total, limit dibatasi maksimum); cursor lebih stabil untuk data yang terus bertambah. Versi di URL melindungi klien lama: menambah field opsional/endpoint itu aman, mengganti nama/menghapus field yang dipakai klien adalah breaking change.

## Latihan & uji
main.py + API.md: API perpustakaan lima endpoint dirancang di API.md; handler in-memory menguji pagination halaman 2, pembatasan limit 9999->50, page 0->1, POST 201/422, GET 404, dan pengklasifikasi breaking vs aman. Assert lulus.

## Kuis
Q: Manakah perubahan API yang umumnya breaking change?
A: Mengganti nama field yang sudah dipakai klien. Alasan: klien lama membaca nama lama dan langsung rusak; tambahan opsional tidak merusak apa pun.

## Refleksi
Aturan praktisnya: perubahan yang hanya menambah biasanya aman; yang mengubah/menghilangkan kontrak lama memaksa versi baru.

## Catatan jujur
Handler Python stdlib in-memory, bukan server HTTP sungguhan; desain endpoint lengkap ada di API.md. Lokal, tanpa commit GitHub.
