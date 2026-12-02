# L79 Kuis Ronde 2 (baru)
Q1: Mengapa redirect memakai 302, bukan 301?
A1: 302 (sementara) agar browser tidak meng-cache permanen; pemilik bisa mengubah tujuan.
Q2: Mengapa kode disimpan di DB, bukan dihitung ulang tiap request?
A2: Agar lookup cepat via index dan klik/statistik bisa dicatat per kode.
Q3: Berapa kode berbeda untuk 6 karakter base62?
A3: 62^6 = ~56,8 miliar — cukup untuk skala besar sebelum perlu 7 karakter.
