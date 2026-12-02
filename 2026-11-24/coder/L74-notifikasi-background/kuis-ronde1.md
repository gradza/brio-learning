# L74 Kuis Ronde 1 (Space)
Q: Mengapa Android/iOS membatasi background task?
A: Tugas latar terus berjalan menguras baterai dan memperlambat ponsel.
Verifikasi: ronde1-test.js memakai local notification terjadwal (bukan background task
terus-menerus) — OS membangunkan aplikasi hanya saat notifikasi tiba, hemat baterai. BENAR.
SUBSTITUSI: Expo Go tidak ada di VM; alur izin + timer 10 dtk diuji nyata di Node.
