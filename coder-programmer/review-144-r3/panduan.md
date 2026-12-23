# Troubleshooting: skrip berhenti dengan KeyError
Prasyarat: Python 3 terpasang, berkas data.json ada di folder yang sama.
Gejala: `KeyError: 'nama'` saat membaca data.json.
1. Periksa kunci yang ada: jalankan `python3 -c "import json; print(json.load(open('data.json')).keys())"`.
   Verifikasi: daftar kunci tercetak. Jika 'nama' tidak ada -> data memakai kunci lain,
   sesuaikan kode/data; jangan menebak.
2. Periksa ejaan+kkapitalisasi kunci di kode vs data. Verifikasi: keduanya identik persis.
   Jika beda -> perbaiki salah satu, uji lagi.
3. Gunakan .get('nama', '-') hanya bila nilai kosong memang boleh. Verifikasi: skrip
   selesai dan output masuk akal, bukan sekadar tidak error.
Berhasil jika: skrip mencetak nama dari data tanpa KeyError.
Jika masih gagal: cetak seluruh isi data.json dan cocokkan struktur bersarangnya.
