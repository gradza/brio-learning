# 537 — State management di Flutter (Mobile, Dasar, set)

## Konsep inti (kata sendiri)
Di Flutter tampilan adalah fungsi dari state: widget Stateless tidak berubah, StatefulWidget menyimpan state di objek State. Mengubah variabel saja tidak cukup — setState memberi tahu framework untuk rebuild; lupa setState adalah bug klasik 'data berubah tapi layar diam'. State lokal cukup untuk satu layar; state bersama antarlayar butuh pengangkatan state (lifting) atau solusi seperti Provider/Riverpod.

## Latihan
Berkas: main.dart, main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: main.dart StatefulWidget counter ditulis; simulasi Python membuktikan pola setState->notifikasi/rebuild dan bahwa mutasi tanpa setState tidak memberi tahu pendengar.
- Gagal / batas jujur: flutter tidak terpasang (terverifikasi: command not found), jadi Dart tidak dikompilasi/dijalankan; ini simulasi pola, bukan bukti aplikasi Flutter jalan.
- Coba besok: Di mesin ber-Flutter: flutter create, pasang counter ini, lalu coba Provider.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "State management di Flutter"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
