# Simulasi wawancara 495 r3 (tulisan pengganti rekaman)

- 0-4 Klarifikasi: terurut? timestamp sama? kosong/duplikat?
  keluaran ID + pasangan. Asumsi ditulis di main.py.
- 4-8 Brute semua pasangan O(n^2)/O(1), cukup n kecil.
- 8-18 Hash map transaksi terakhir cukup karena pasangan terdekat
  selalu dengan transaksi sebelumnya yang terakhir; O(n)/O(m).
- 18-22 Lima kasus tepi + timestamp sama diuji; 300 acak vs brute.
- 22-25 Stream: bottleneck state per user; buang kedaluwarsa,
  batasi entri, risiko user terbuang terlewat dinyatakan.
Penilaian diri: asumsi, kompleksitas, trade-off, pengujian semua
dinyatakan sebelum kode final di main.py.
