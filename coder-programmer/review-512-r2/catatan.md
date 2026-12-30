# Review 512 Ronde 2 — Technical Writing dan Mentoring

ReviewId: 375.

## 1) Bedah jawaban lama
Jawaban lama: "Buat job SendEmail dengan library yang sudah ada, daftarkan ke
worker, jalankan perintah worker-nya, lalu deploy. Setelah itu setiap email
akan terkirim otomatis tanpa perlu kamu urus lagi."
Yang hilang: mengapa queue dipilih (request tidak menunggu SMTP), alternatif
yang ditolak (kirim langsung: sederhana/instan tetapi mengikat respons pada
SMTP), cara tahu berhasil/gagal (uji SMTP mati), dan batas keputusan (OTP
seketika, volume kecil). Klaim "tanpa perlu kamu urus lagi" juga menyesatkan:
antrean gagal tetap harus dipantau.

## 2) Tulisan ulang (<=250 kata, divalidasi main.py)
Teks lengkap ada sebagai `REWRITE` di main.py dengan struktur
Konteks-Masalah, Keputusan, Alternatif & Trade-off, Langkah Inti, Verifikasi
& Tanda Kegagalan, termasuk kondisi TIDAK berlaku (OTP hitungan detik /
volume sangat kecil tanpa worker terawat).

## 3) Tiga pertanyaan sebulan kemudian, dijawab dari tulisan saja
- "SMTP mati semalam, email hilang?" → Job tertahan di antrean lalu terkirim
  saat SMTP pulih; job hilang adalah tanda kegagalan.
- "Kenapa tidak langsung saja?" → Langsung memang lebih sederhana, tetapi
  mengikat respons pengguna pada SMTP yang lambat/gagal.
- "Boleh untuk OTP?" → Tidak; keputusan ini tidak berlaku untuk OTP yang
  harus tiba dalam hitungan detik.
Ketiganya terjawab tanpa revisi tambahan (di-assert lewat kata kunci di
main.py).

## Kuis
Jawaban saya: opsi ke-3 — jawaban yang menjelaskan alasan (request tidak
menunggu SMTP, bisa retry), trade-off (kompleksitas, tidak instan, OTP perlu
pertimbangan lain), dan verifikasi (matikan SMTP sesaat). Alasan: opsi lain
hanya langkah, klaim "selalu terbaik", atau ikut-ikutan tanpa alasan.
