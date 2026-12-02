# Pelajaran 1 — Langkah Komputer Menjalankan `a = 5, b = 3, hasil = a + b, print(hasil)`

Kode:
```python
a = 5
b = 3
hasil = a + b
print(hasil)
```

## Langkah demi langkah

1. **Memuat program ke RAM**
   - Interpreter Python membaca file sumber dari SSD/disk ke RAM.
   - Instruksi program (bytecode Python) disimpan di RAM sebagai tempat kerja sementara.
   - Peran RAM: menampung instruksi dan data agar CPU bisa mengaksesnya cepat. Isi RAM hilang saat komputer mati.

2. **`a = 5`**
   - CPU mengeksekusi instruksi: buat objek bilangan 5 di memori, simpan alamatnya di nama `a`.
   - Peran CPU: menjalankan instruksi penugasan (store). Peran RAM: menyimpan nilai 5 dan pemetaan nama `a` -> nilai itu.

3. **`b = 3`**
   - Sama seperti di atas: CPU mengeksekusi instruksi store, RAM menyimpan nilai 3 untuk nama `b`.

4. **`hasil = a + b`**
   - CPU mengambil (load) nilai `a` (5) dan `b` (3) dari RAM ke register CPU.
   - CPU menjalankan instruksi tambah (ADD) di ALU: 5 + 3 = 8, dalam satu operasi sederhana.
   - CPU menyimpan (store) hasil 8 ke RAM dengan nama `hasil`.

5. **`print(hasil)`**
   - CPU mengambil nilai `hasil` (8) dari RAM.
   - CPU mengeksekusi instruksi pemanggilan fungsi `print`, yang menerjemahkan 8 menjadi teks "8" dan mengirimkannya ke output (terminal/layar).
   - Hasil yang terlihat: `8`.

## Analogi
CPU = koki, RAM = meja kerja, program = resep. Koki membaca resep langkah demi langkah, mengambil bahan dari meja, mengolahnya, meletakkan hasil kembali di meja.

## Verifikasi
Dijalankan dengan `python3 program.py` — output pertama `8`, lalu variasi 17, 123, dan 4. Semua benar.

## Kuis
Pertanyaan: Apa peran utama CPU dalam menjalankan sebuah program?
Jawaban benar: **Membaca dan menjalankan instruksi program satu per satu** (opsi 2).
