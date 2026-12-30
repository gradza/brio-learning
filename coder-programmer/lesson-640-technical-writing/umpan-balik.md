# Umpan balik mentoring yang dapat ditindaklanjuti
Observasi: fungsi proses() menangani validasi, hitung, dan simpan sekaligus.
Dampak: sulit diuji; kasus kosong tidak ter-cover.
Saran konkret: pisahkan validasi ke fungsi sendiri, lalu tambah test kasus kosong.
Contoh hasil yang diharapkan: test_validasi_kosong lulus, perilaku lama tak berubah.
