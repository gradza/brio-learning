# L79 Kuis Ronde 3 (baru)
Q1: Mengapa kode acak berisiko bentrok?
A1: Paradoks ulang tahun: dalam ruang terbatas, bentrok muncul jauh sebelum ruang penuh.
Q2: Apa itu URL custom (vanity URL)?
A2: Kode yang dipilih pengguna sendiri (mis. /promo) — butuh cek ketersediaan karena bisa bentrok.
Q3: Mengapa redirect perlu cache?
A3: Redirect adalah baca yang sangat sering; cache (Redis) membuat latensi < 50ms.
