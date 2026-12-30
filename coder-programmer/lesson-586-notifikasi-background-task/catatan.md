# 586 — Notifikasi dan Background Task di Mobile Tanpa Mengganggu Pengguna
Track: Mobile | 26 Des 2026

## Konsep (kata sendiri)
Notifikasi lokal dijadwalkan aplikasi di perangkat (pengingat 19.00); push dikirim server lewat layanan Apple/Google saat ada kejadian. Keduanya butuh izin, dan izin diminta pada momen masuk akal setelah penjelasan manfaat — bukan langsung saat aplikasi pertama dibuka. Penolakan ditanggapi sopan dengan jalan mengaktifkan lagi di Pengaturan. Background task (sinkronisasi/unggah saat aplikasi tidak aktif) dibatasi OS demi baterai dan privasi: aplikasi tidak bisa berjalan bebas selamanya, harus menunggu jendela yang diberikan sistem.

## Latihan & uji
main.py memodelkan alur izin (tanpa konteks -> tunda; setuju -> jadwal 1 menit jatuh tepat waktu; tolak -> pesan sopan) dan gerbang background (baterai rendah/di luar jendela -> tunda). Assert lulus.

## Kuis
Q: Mengapa OS membatasi background task aplikasi mobile?
A: Untuk menghemat baterai dan menjaga privasi. Alasan: aplikasi yang bebas berjalan di latar menguras baterai dan bisa mengawasi pengguna tanpa terlihat.

## Refleksi
Desain notifikasi yang baik adalah soal waktu dan izin, bukan sekadar bisa mengirim.

## Catatan jujur
SIMULASI Python stdlib: tidak ada perangkat/emulator/notifikasi sungguhan. Lokal, tanpa commit GitHub.
