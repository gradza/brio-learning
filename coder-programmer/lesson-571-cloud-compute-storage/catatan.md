# 571 Cloud Compute & Storage
## Konsep
Compute: VM kendali penuh tapi rawat sendiri; container kemas app+dependensi konsisten, pengelolaan menengah; serverless jalan saat event, biaya ~nol saat idle. Storage: object (S3) file/backup/statis via HTTP murah+tahan lama; block disk virtual satu VM untuk database; file folder bersama banyak mesin. Region = latensi+aturan data; sumber daya menyala terus tetap ditagih -> label + alarm tagihan + hapus latihan.
## Tabel keputusan (latihan)
| Kebutuhan | Pilihan | Alasan biaya | Alasan teknis |
|---|---|---|---|
| Foto profil | Object storage | murah/GB | statis via HTTP, skala besar |
| Database | Block storage (+VM/container) | IOPS sesuai kebutuhan | disk blok persisten |
| Tugas tiap malam | Serverless terjadwal | bayar per jalan | singkat berkala, tanpa rawat server |
## Latihan & uji
`main.py` mengkodekan tabel keputusan + assert pilihan kunci.
## Refleksi
Salah jenis storage = sumber biaya/kerumitan umum; idle bukan gratis kecuali serverless.
## Kuis
"Storage backup & file statis besar?" Jawaban: **object storage seperti S3** (indeks 3).
## Catatan jujur
Tidak ada akun cloud dipakai/dibuat; keputusan di atas kertas + kode, perintah aws di contoh pelajaran tidak dijalankan.
