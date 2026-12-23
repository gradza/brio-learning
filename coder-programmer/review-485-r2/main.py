"""485 r2: audit arsitektur reservasi klinik -> decision record."""
import pathlib
HERE = pathlib.Path(__file__).parent
# Skor 1-3 (3=kebutuhan kuat) berdasar data soal
modul = {
 "jadwal":        {"skala":3,"ubah":2,"gagal":2,"konsistensi":2,"bukti":"lonjakan 10x saat kampanye"},
 "pembayaran":    {"skala":1,"ubah":1,"gagal":3,"konsistensi":3,"bukti":"harus konsisten dgn rekam kunjungan"},
 "rekam kunjungan":{"skala":1,"ubah":1,"gagal":3,"konsistensi":3,"bukti":"harus konsisten dgn pembayaran"},
 "notifikasi":    {"skala":2,"ubah":2,"gagal":1,"konsistensi":1,"bukti":"lambat krn penyedia eksternal, boleh tertunda"},
}
for nama, s in modul.items():
    print(nama, s)
# Alur jika dipecah 7 layanan: panggilan sinkron reservasi->pembayaran
panggilan = ["gateway->jadwal","jadwal->dokter","jadwal->rekam","gateway->pembayaran",
             "pembayaran->rekam","pembayaran->notifikasi","jadwal->notifikasi"]
assert len(panggilan) == 7
dok = """# Decision Record 485 r2 — Reservasi Klinik

Keputusan: TETAP modular monolith; ekstrak HANYA notifikasi sebagai worker
asinkron (outbox + antrean). Tolak usulan tujuh microservices untuk 5 developer,
8.000 pengguna aktif/hari, deploy 2x/minggu.

Alasan: jadwal memang butuh skala mandiri saat kampanye (skor skala 3), tetapi
itu dapat ditangani cache jadwal + replika baca + rate-limit di monolith dulu.
Pembayaran dan rekam kunjungan wajib konsisten (skor 3/3): memisahkannya
menukar transaksi lokal menjadi saga/idempotency/outbox di semua jalur.
Notifikasi skor konsistensi 1 dan lambat karena pihak eksternal: kandidat
ekstraksi asinkron yang aman, kegagalannya tidak menggagalkan reservasi.

Jika dipecah penuh, alur reservasi-pembayaran = 7 panggilan sinkron
(gateway-jadwal, jadwal-dokter, jadwal-rekam, gateway-pembayaran,
pembayaran-rekam, pembayaran-notifikasi, jadwal-notifikasi). Titik gagal
parsial: pembayaran sukses tetapi rekam gagal (uang masuk, kunjungan tak
tercatat) dan jadwal terpesan tetapi pembayaran timeout ambigu. Mitigasi yang
wajib ada sebelum pemisahan: idempotency key, outbox, antrean asinkron,
rekonsiliasi, tracing terdistribusi.

Biaya yang diterima: monolith tetap di-scale sebagai satu unit; worker
notifikasi menambah satu komponen operasional. Biaya yang dihindari: 7
pipeline, 7 dashboard/alert, kontrak antarlayanan, on-call terdistribusi.

Ambang tinjau ulang (observasi 4 minggu kampanye berikutnya):
1) p95 endpoint jadwal > 800 ms selama kampanye meski cache+replika baca,
   atau CPU modul jadwal > 70% berkelanjutan -> ekstrak jadwal.
2) Lead time perubahan pembayaran/rekam > 2 minggu karena konflik rilis
   antar tim selama 2 kuartal -> gambar ulang batas modul.

Rollback pemisahan notifikasi: bila antrean menumpuk > 15 menit p95 atau
notifikasi hilang > 0,1% selama 7 hari, kembali ke pengiriman in-process
dengan retry terbatas sambil memperbaiki worker.
"""
(HERE/"decision-record.md").write_text(dok)
assert modul["pembayaran"]["konsistensi"] == 3 and modul["notifikasi"]["konsistensi"] == 1
print("keputusan: modular monolith + worker notifikasi asinkron; 7 panggilan sinkron dihindari")
print("485 r2 OK")
