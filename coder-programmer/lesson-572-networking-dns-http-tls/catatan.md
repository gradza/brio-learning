# 572 Networking DNS, HTTP, TLS
## Konsep
DNS menerjemahkan domain->IP (A=IPv4, AAAA=IPv6, CNAME=nama lain), cache sesuai TTL sehingga perubahan tak seketika. Lalu handshake TLS: sertifikat membuktikan identitas domain dari otoritas tepercaya, kunci enkripsi disepakati. Baru HTTP di dalam koneksi terenkripsi, status 200/301/404/500. Debug berurutan: dig (DNS) -> openssl s_client (TLS) -> curl -I (HTTP).
## Latihan & uji
`main.py` menjalankan dig + curl -I sungguhan untuk example.com & iana.org, mencatat IP/status/server header, assert keduanya resolve+berstatus.
## Penjelasan 3 kalimat
DNS mengubah nama jadi alamat IP yang bisa dihubungi. TLS membuktikan server benar pemilik domain dan mengenkripsi lalu lintas. HTTP adalah bahasa request/response di dalamnya, statusnya memberi tahu hasil akhir.
## Refleksi
" situs tak bisa dibuka" selalu pecah per lapisan sebelum menebak.
## Kuis
"Tugas utama DNS?" Jawaban: **menerjemahkan nama domain menjadi alamat IP** (indeks 0).
## Catatan jujur
Jaringan nyata dipakai (dig/curl terpasang); hasil IP/header sesuai saat run, bisa berubah.
