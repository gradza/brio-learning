# L48 — Testing: Unit, Integrasi, dan End-to-End (System Design & Karier)
# Ringkasan materi: piramida testing — banyak unit test (cepat, murah, terisolasi),
# beberapa integration test (kerja sama antar bagian), sedikit end-to-end test
# (alur lengkap dari sudut pengguna, lambat dan mahal). Jangan kejar coverage semata;
# fokus pada perilaku penting (logika bisnis, login, pembayaran).
# Latihan: fitur hitung total belanja.
# - 3 unit test (test/r1_unit.test.js): satu item, beberapa item, keranjang kosong.
# - 1 integration test (test/r1_integration.test.js): POST /total -> 110000; body
#   salah -> 400.
# - 1 skenario end-to-end manual (r1_skenario_e2e.md + r1_e2e.log): server port 3000,
#   kirim keranjang via curl, total benar, input salah ditolak.
# Hasil: node --test test/r1_unit.test.js test/r1_integration.test.js -> 5/5 lolos.
# Kuis Space: menurut piramida testing, test paling cepat dan jumlahnya paling banyak
# = unit test (jawaban benar).
