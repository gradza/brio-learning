# L68 Kuis Ronde 2 (baru)
Q1: Apa yang terjadi bila pengguna membuka /pengguna/999 di jsonplaceholder?
A1: API mengembalikan {} (bukan 404) — UI harus menangani objek kosong. Terverifikasi ronde2.
Q2: Mengapa useEffect fetch detail memakai [id] sebagai dependensi?
A2: Agar fetch ulang saat berpindah dari /pengguna/3 ke /pengguna/4 tanpa remount.
Q3: Apa beda Link dan <a href> di React Router?
A3: Link navigasi tanpa reload halaman penuh (client-side routing).
