# L144 — Tutorial: Menulis Fungsi Python Pertamamu (300+ kata)

## Tujuan
Setelah mengikuti tutorial ini, kamu bisa menulis dan menjalankan
fungsi Python sederhana yang menerima input dan mengembalikan hasil.

## 5 langkah
1. **Buka editor dan buat file `sapa.py`.** Satu file kosong cukup.
2. **Tulis fungsi `sapa(nama)`.** Fungsi menerima satu parameter dan
   mengembalikan teks sapaan. Contoh kode:
   ```python
   def sapa(nama):
       return f"Halo, {nama}!"
   print(sapa("Brio"))
   ```
3. **Jalankan dengan `python3 sapa.py`.** Kamu harus melihat
   `Halo, Brio!` di terminal.
4. **Ubah argumennya.** Coba `sapa("Dunia")` dan perhatikan output
   berubah tanpa mengubah isi fungsi.
5. **Tambahkan parameter kedua.** Misalnya `sapa(nama, kota)` yang
   mengembalikan `Halo, {nama} dari {kota}!` — lalu jalankan lagi.

## 2 kesalahan umum
1. **Lupa tanda kurung saat memanggil fungsi** — menulis `sapa`
   tanpa `()` hanya menampilkan alamat fungsi, bukan hasilnya.
2. **Salah indentasi** — isi fungsi harus menjorok satu level;
   kalau rata kiri, Python menganggapnya kode di luar fungsi.

## Catatan
Langkah "minta teman pemula mengikuti tanpa bantuan" belum dilakukan
di sesi ini — belum ada teman pemula yang tersedia; revisi berdasarkan
umpan balik itu dicatat sebagai tindak lanjut, tutorialnya sendiri
lengkap dan contoh kodenya sudah diuji jalan.

## Kuis
Q: Apa ciri tulisan teknis yang baik untuk pemula?
A: Tujuan jelas, langkah berurutan, contoh bisa dicoba, dan kesalahan
   umum dijelaskan. (opsi 1 — benar)
