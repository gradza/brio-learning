"""512: ADR ~300 kata + daftar periksa tinjauan mengapa/bagaimana/verifikasi."""
import pathlib
HERE = pathlib.Path(__file__).parent
adr = """# ADR: Antrean Asinkron untuk Notifikasi

Konteks. Checkout kami mengirim email dan pesan secara langsung di dalam
request pengguna. Saat penyedia notifikasi lambat, checkout ikut lambat dan
sebagian pengguna mengulang pembayaran karena mengira transaksi gagal.
Data empat minggu terakhir menunjukkan p95 checkout naik dari 400 milidetik
menjadi 2,5 detik pada jam sibuk, dan mayoritas kelambatan berasal dari
panggilan notifikasi, bukan dari pembayaran itu sendiri. Kami membutuhkan
checkout yang tetap cepat dan dapat diandalkan meskipun penyedia eksternal
sedang bermasalah, tanpa kehilangan notifikasi yang wajib terkirim.

Keputusan. Kami memindahkan notifikasi ke antrean asinkron. Transaksi
checkout menulis event notifikasi ke tabel outbox dalam transaksi database
yang sama, lalu worker terpisah membaca event tersebut dan mengirimkannya
dengan idempotency key serta retry ber-backoff. Pengguna menerima respons
setelah pembayaran tercatat, bukan setelah email terkirim.

Trade-off. Notifikasi bisa terlambat beberapa detik sampai menit, dan tim
menambah satu komponen operasional berupa worker dan antrean yang harus
dipantau. Sebagai gantinya, kegagalan penyedia tidak lagi menggagalkan
checkout, lonjakan trafik terserap antrean, dan pengiriman ulang tidak
menghasilkan email ganda karena idempotency key. Alternatif menambah server
checkout ditolak karena tidak menyelesaikan akar masalah, yaitu ketergantungan
sinkron pada pihak eksternal. Alternatif mengirim notifikasi tanpa antrean
tetapi dengan timeout pendek ditolak karena notifikasi penting bisa hilang
tanpa jejak yang dapat diaudit.

Verifikasi. Keberhasilan diukur selama empat minggu: p95 checkout di bawah
600 milidetik, keterlambatan notifikasi p95 di bawah lima menit, kegagalan
kirim di bawah 0,5 persen, dan tidak ada notifikasi ganda. Dashboard antrean
dan alert keterlambatan dipasang sebelum rilis. Jika ambang dilanggar tujuh
hari berturut-turut, kami meninjau ulang keputusan ini dan mempertimbangkan
rollback ke pengiriman langsung dengan timeout serta pencatatan kegagalan.
"""
(HERE/"ADR-notifikasi.md").write_text(adr)
kata = len(adr.split())
print("jumlah kata ADR:", kata)
assert 250 <= kata <= 380
cek = ["mengapa (konteks+data)", "bagaimana (keputusan+trade-off)",
       "verifikasi (metrik+ambang+rollback)"]
for c in cek: print("tinjauan pembaca:", c, "-> terjawab di ADR")
(HERE/"cek-tinjauan.md").write_text(
 "# 512 cek tinjauan\n\nJUJUR: belum diminta ke teman/komunitas; cek mandiri:\n"
 + "\n".join(f"- {c}: terjawab" for c in cek) + "\n")
print("512 OK (cek mandiri; tinjauan teman/komunitas belum dilakukan)")
