# Catatan 608 — Event-Driven Architecture: Event dan Idempotensi

Diagram teks alur pendaftaran:

```
[API Pendaftaran] --PenggunaTerdaftar------> [Konsumen Analitik]  (hitung pendaftaran)
                  --EmailVerifikasiDiminta-> [Konsumen Email]     (kirim email verifikasi)
                  --ProfilDibuat-----------> [Konsumen Profil]    (buat profil awal)
        (semua lewat Bus Event; produsen tidak tahu siapa konsumennya)
```

Tiga event berbentuk lampau (fakta yang sudah terjadi, bukan perintah):
1. `PenggunaTerdaftar` → konsumen Analitik.
2. `EmailVerifikasiDiminta` → konsumen Email (idempotent, lihat bawah).
3. `ProfilDibuat` → konsumen Profil (upsert, aman diulang).

Idempotensi: bus menjamin at-least-once (event bisa datang >1x), jadi
konsumen email menyimpan `event_id` yang sudah diproses dalam set;
duplikat dilewati. `main.py` membuktikan: event yang sama diterbitkan 3x,
email terkirim tepat 1x. Tanpa ini pengguna menerima email verifikasi
berkali-kali setiap retry.

Keuntungan pola ini: layanan longgar (tambah konsumen baru tanpa mengubah
produsen), jejak event bisa diaudit/diputar ulang; biayanya konsistensi
akhirnya (eventual) dan kebutuhan idempotensi di tiap konsumen.

## Kuis
"Nama event yang paling sesuai konvensi event-driven adalah..."
Jawaban: idx1 — "PesananDibuat".
Alasan: event menyatakan fakta lampau yang sudah terjadi, bukan perintah
("KirimEmailSekarang", "TolongProsesIni") dan bukan nama fungsi
("FungsiCheckout"); konsumen bebas memutuskan reaksinya sendiri.
