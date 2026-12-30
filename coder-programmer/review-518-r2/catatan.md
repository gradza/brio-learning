# Review 518 ronde 2 — Load Balancing: simulasi round-robin vs least-connections

ReviewId 388. Latihan: `main.py` (stdlib), simulasi waktu diskret — tanpa
sleep. Instance A=100ms, B=500ms, C=100ms; 30 request datang tiap 50ms
(t=0..1450ms). Tiap instance melayani satu request pada satu waktu, sisanya
antre di instance itu. Aktif = request yang sudah ditugaskan dan belum
selesai (termasuk antre) pada saat request baru datang.

## Hasil simulasi

| Strategi | Distribusi A/B/C | Aktif maks A/B/C | Durasi terlama | Selesai terakhir |
|---|---|---|---|---|
| Round-robin | 10 / 10 / 10 | 1 / **8** / 1 | **3650ms** | 5050ms |
| Least-connections | 15 / 0 / 15 | 1 / 0 / 1 | **100ms** | 1550ms |
| Round-robin + health check (C mati req 9–20) | 12 / 12 / 6 | 1 / 10 / 1 | 4600ms | 6050ms |

Urutan penugasan round-robin: `ABCABC...` (bergiliran buta).
Least-connections: `ACACAC...` — seri aktif dipecah ke latensi terkecil,
sehingga B yang 5x lebih lambat tidak pernah terpilih selama A/C sanggup
mengimbangi laju datang (request tiap 50ms, A+C menyelesaikan 1 per 50ms
gabungan). Health check: saat C mati urutannya `ABABABABABAB` (tidak ada C),
setelah C sehat lagi `CABCABCAB` (C menerima lagi).

## Kesimpulan

Round-robin membagi jumlah request secara rata, tetapi "rata jumlah" bukan
"rata beban" bila instance tidak sama cepat: B menerima 10 request yang
masing-masing 500ms, antreannya menumpuk sampai 8 aktif, dan request
terakhirnya menunggu total 3650ms padahal instance lain menganggur sebagian
waktu. Least-connections melihat beban aktual, jadi ia menghindari instance
yang sedang sibuk; dalam simulasi ini A dan C cukup cepat untuk menampung
seluruh laju datang sehingga tidak ada antrean sama sekali dan durasi
terlama hanya 100ms. Harga yang dibayar: distribusi jadi timpang (B 0
request) — itu wajar dan justru efisien selama kapasitas A+C cukup, tetapi
bila laju datang naik, B akan mulai terpakai begitu A/C sama-sama aktif.
Health check adalah pasangan wajibnya: instance yang mati harus dikeluarkan
dari rotasi agar request baru tidak dikirim ke tujuan yang pasti gagal, dan
dimasukkan kembali hanya setelah terbukti sehat, seperti terlihat pada
segmen C mati lalu menerima lagi. Jadi pilihan strategi harus mengikuti
karakter beban: round-robin cukup untuk instance homogen dan request
seragam, sedangkan least-connections (atau varian berbobot latensi) lebih
aman untuk instance/request yang heterogen.

## Kuis

Soal: menaikkan instance dari 4 ke 8 tidak membantu, karena semua menjalankan
query berat yang sama ke 1 database tanpa indeks/cache — apa akar masalahnya?
**Jawaban: indeks 1 — bottleneck-nya di database; perbaiki dengan optimasi
query/indeks/cache/pooling.**
Alasan: menambah instance aplikasi hanya menambah jumlah penanya ke sumber
daya yang sudah jenuh; selama query berat tanpa indeks memindai tabel penuh
di satu DB, DB itulah batas throughput-nya, dan instance ekstra bahkan bisa
memperparah kontensi. Perbaikan harus menyasar bottleneck: indeks yang
tepat, query yang lebih ringan, cache untuk data yang sering dibaca, dan
connection pooling agar koneksi tidak jadi antrean berikutnya.
