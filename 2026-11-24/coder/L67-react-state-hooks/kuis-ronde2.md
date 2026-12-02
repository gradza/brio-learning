# L67 Kuis Ronde 2 (baru)
Q1: Mengapa setItems memakai array baru ([...items] / map) bukan items.push?
A1: React membandingkan referensi state; mutasi langsung tidak memicu render ulang.
   Terverifikasi di ronde2-test.js (semua update membuat array baru via map/filter).
Q2: Apa fungsi useMemo pada filter di ronde2.jsx?
A2: Menghitung daftar tampil hanya saat items/filter berubah, bukan tiap render.
Q3: Kapan useEffect jalan?
A3: Setelah render, dan ulang bila dependensi di array berubah (di ronde 1: [items]).
