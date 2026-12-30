# 536 — File, JSON, dan API dengan requests (Python & Data, Dasar, set)

## Konsep inti (kata sendiri)
JSON adalah format teks pertukaran data; json.dumps/loads mengubah dict Python <-> teks JSON, file menyimpan teks itu. API HTTP: klien (requests.get) mengirim request, server membalas status+body; .json() mem-parse body, timeout wajib supaya tidak menggantung selamanya. Selalu cek status_code sebelum percaya isi body.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: File data.json ditulis-dibaca identik; requests GET ke server lokal sungguhan mengembalikan 200 dan JSON tepat.
- Gagal / batas jujur: API-nya server lokal buatan sendiri, bukan API publik internet; itu disengaja agar uji deterministik dan tanpa jaringan luar.
- Coba besok: Coba POST dengan body JSON dan tangani status 404/500.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "File, JSON, dan API dengan requests"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
