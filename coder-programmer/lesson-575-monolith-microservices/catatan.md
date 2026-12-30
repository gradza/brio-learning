# 575 Monolith vs Microservices
## Konsep
Monolith satu deployable; microservices layanan kecil via jaringan. Pisah menambah biaya nyata: panggilan jaringan bisa gagal, data tersebar, deploy/monitoring berlipat, debug lintas layanan. Monolith modular (batas modul jelas, tak akses tabel sembarangan) membuat tim kecil cepat: satu deploy, satu DB, transaksi sederhana, refactor mudah. Microservices masuk akal bila bukti: tim besar, beban timpang, teknologi/ritme rilis beda — itu pun bertahap keluarkan satu modul.
## Keputusan latihan (aplikasi toko)
Mulai **monolith modular**. Alasan: tim kecil (3), beban merata, rilis satu ritme. Pemicu tinjau ulang konkret: tim >15 atau modul pembayaran butuh skala 10x modul lain / rilis harian terpisah.
## Latihan & uji
`main.py` penilai skor kebutuhan pisah; toko kecil -> monolith, platform besar timpang -> microservices bertahap.
## Refleksi
Mulai sederhana, pisah bila terbukti perlu — bukan karena terlihat modern.
## Kuis
"Alasan tim kecil jangan langsung microservices?" Jawaban: **kompleksitas operasional & jaringan bertambah sebelum ada kebutuhan nyata** (indeks 3).
## Catatan jujur
Keputusan di atas kertas + model skor sederhana; tidak ada sistem nyata di-deploy.
