# 535 — OOP di Python (Python & Data, Dasar, set)

## Konsep inti (kata sendiri)
OOP membungkus data+perilaku dalam objek: class adalah cetakan, instance objek nyatanya. Enkapsulasi: saldo diubah hanya lewat deposit/withdraw yang memvalidasi, bukan ditimpa bebas. Pewarisan: SavingsAccount memakai ulang BankAccount lewat super() lalu menambah bunga. Polimorfisme: describe() yang sama dipanggil, hasil beda sesuai class objeknya.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Enkapsulasi, pewarisan, override describe, dan penolakan penarikan berlebih lulus assert.
- Gagal / batas jujur: Atribut _balance hanya konvensi, bukan privat sungguhan; Python percaya pada pemakai.
- Coba besok: Coba dataclass, __repr__/__eq__, dan komposisi dibanding pewarisan.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "OOP di Python"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
