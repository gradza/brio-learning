# Runbook rotasi secret (491 r3)

1. Cabut/nonaktifkan secret lama di penyedia (anggap bocor).
2. Buat secret baru, hak akses seminimal mungkin, umur pendek bila bisa.
3. Simpan di secret manager / CI secrets, jangan di repo/log/chat.
4. Deploy ulang / restart layanan agar membaca nilai baru.
5. Verifikasi: layanan sehat dengan secret baru, secret lama ditolak,
   pindai repo + riwayat bersih, log termasking ***REDACTED***.
6. Catat tanggal rotasi dan penanggung jawab, tanpa nilai secret.
