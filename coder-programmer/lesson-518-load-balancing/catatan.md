# Catatan 518 — Load balancing

Dua server HTTP stdlib (`ThreadingHTTPServer`) berjalan sungguhan di port
berbeda pada mesin ini; load balancer sederhana membagi request **round
robin** (A, B, A, B — dibuktikan dari field `server` di respons).

## Masalah session lokal

Login menyimpan session di dict memori server A. Request berikutnya digilir
ke server B, yang memorinya kosong → `401 session tidak dikenal`. Di mata
pengguna: baru saja login, tiba-tiba dianggap belum login — dan ini terjadi
acak tergantung giliran LB, bug yang sangat membingungkan di produksi.

## Perbaikan

- **Store bersama** (dipakai di latihan ini): session disimpan di tempat yang
  dilihat semua server — di produksi biasanya Redis atau database. Login di A,
  `whoami` di B berhasil.
- Alternatif: **sticky session** (LB selalu mengirim pengguna yang sama ke
  server yang sama) — sederhana, tapi server itu mati = session hilang, dan
  beban bisa timpang.
- Alternatif: **token stateless** (mis. JWT bertanda tangan) — server tidak
  menyimpan apa-apa, tapi pencabutan token sebelum kedaluwarsa jadi sulit.

Prinsipnya: di belakang load balancer, server harus *stateless* terhadap
request — semua state bersama tinggal di luar proses server.
