# 437 - Rencana eksperimen 2 minggu: pisahkan layanan laporan saja (pilihan B)

Konteks: SaaS absensi/payroll, 200 perusahaan, tim 4 dev. Lalu lintas laporan 12x
lalu lintas biasa dan memakan CPU DB 90%. Payroll menuntut konsistensi kuat.
Keputusan scorecard (dihitung di main.py): **B - pisah laporan saja**.

## Batas layanan (boundary)
- Layanan laporan terpisah membaca dari read replica / proyeksi data (event
  absensi & payroll yang sudah final), tidak pernah menulis data transaksional.
- Absensi + payroll tetap satu modular monolith dengan batas modul yang tegas,
  satu transaksi DB untuk perhitungan gaji.
- Layanan laporan boleh diskalakan horizontal dan dibatasi rate-limit per perusahaan
  tanpa mengganggu jalur absensi/payroll.

## Kontrak
- API laporan berversi (mis. /v1/reports/...), skema respons terdokumentasi dan
  diuji contract test terhadap konsumen dashboard.
- Event proyeksi berversi dengan idempotency key; perubahan skema bersifat aditif.
- Batas kesegaran data dinyatakan eksplisit (mis. laporan boleh telat <= 60 detik),
  ditampilkan ke pengguna sebagai "data per HH:MM".

## Monitoring / tracing
- Metrik RED per layanan (rate, error, durasi) + dashboard CPU DB primer vs replica.
- Distributed tracing dengan correlation id dari gateway sampai layanan laporan.
- Alert: error rate laporan, lag replikasi, CPU DB primer, antrean proyeksi.

## Metrik sukses / gagal (dievaluasi akhir minggu ke-2)
- Sukses: p95 laporan turun >= 40% dari baseline; CPU DB primer < 60% pada jam sibuk;
  error rate laporan < 0,5%; p95 absensi/payroll tidak memburuk > 5%;
  lead time perubahan laporan tidak lebih buruk dari baseline;
  biaya infrastruktur tambahan terukur dan <= anggaran yang disepakati.
- Gagal: salah satu ambang di atas dilanggar 3 hari berturut-turut, atau lag
  replikasi sering > 60 detik, atau biaya ops tim (insiden/on-call) naik nyata.

## Jadwal 2 minggu
- Hari 1-2: baseline p95/error/CPU, siapkan read replica + proyeksi.
- Hari 3-5: layanan laporan bayangan (shadow) membandingkan hasil dengan monolith.
- Hari 6-8: alihkan 10% -> 50% lalu lintas laporan lewat feature flag.
- Hari 9-10: 100% laporan, pantau metrik sukses/gagal, putuskan lanjut atau rollback.

## Rollback
- Feature flag mengembalikan lalu lintas laporan ke monolith dalam hitungan menit;
  jalur laporan lama tidak dihapus selama eksperimen.
- Proyeksi/replica boleh ditinggalkan tanpa migrasi balik karena tidak ada data
  transaksional yang hanya hidup di layanan laporan.

## Sengaja TIDAK dipisah
- Payroll tidak dipisah dari absensi: konsistensi kuat (satu transaksi) lebih penting
  daripada skalabilitasnya, dan tim 4 dev tidak sanggup membayar biaya ops
  (deploy, observability, konsistensi terdistribusi) tiga layanan sekaligus.
- Autentikasi/otorisasi dan data perusahaan tetap terpusat di monolith.

## Pemicu tinjau ulang 3 bulan
- Tinjau lagi keputusan ini dalam 3 bulan, atau lebih awal bila: jumlah perusahaan
  tumbuh > 2x, tim bertambah menjadi >= 8 dev, frekuensi ubah payroll/absensi
  saling memblokir deploy, insiden isolasi gagal berulang, atau biaya laporan
  terpisah melebihi manfaatnya. Pemicu yang terpenuhi membuka penilaian ulang
  pilihan C dengan scorecard yang sama.
