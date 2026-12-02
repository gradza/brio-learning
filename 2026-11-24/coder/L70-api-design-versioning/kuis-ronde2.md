# L70 Kuis Ronde 2 (baru)
Q1: Kapan API naik versi mayor (v1 -> v2)?
A1: Hanya saat breaking change (hapus/ubah arti field atau endpoint). Didokumentasi ronde2.md.
Q2: Mengapa versioning di URL lebih populer dari header?
A2: Jelas, mudah dicoba di browser/curl, dan mudah di-cache per versi.
Q3: Status code untuk validasi gagal?
A3: 400 (umum) atau 422 (validasi semantik) — dipakai 422 di desain ronde 2.
