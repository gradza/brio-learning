# Simulasi wawancara 495 r2 (tulisan pengganti rekaman suara)

- 0-4 Klarifikasi: terurut? timestamp sama? batas W inklusif?
  keluaran himpunan userId? ukuran data?
- 4-8 Brute force O(n^2)/O(1), cukup untuk n kecil.
- 8-16 Sliding window + deque per user O(n), memori jendela.
- 16-20 Stream memori terbatas: buang kedaluwarsa, batasi user,
  korbankan user terlama (dinyatakan eksplisit).
- 20-25 Lima kasus tepi diuji di main.py + ringkasan 60 detik.
