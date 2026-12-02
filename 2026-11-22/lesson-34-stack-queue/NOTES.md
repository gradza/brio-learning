"""L34 Review 2 — "Editor Mini dengan Undo/Redo dan Antrean Cetak".
Editor: ketik 5 kata (Saya, belajar, struktur, data, hari ini), undo 2x
(ke redo stack), redo 1x -> teks akhir 'Saya belajar struktur data',
undo stack [Saya, belajar, struktur, data], redo [hari ini].
Antrean cetak: 4 dokumen, layani 2, tambah Presentasi.pptx -> menunggu
[Foto.png, Faktur.pdf, Presentasi.pptx] (FIFO, dokumen baru tidak menyalip).
Kasus kosong: pop/popleft pada struktur kosong ditangkap -> pesan ramah, tanpa crash.
Kesimpulan: stack untuk urutan terbalik (undo), queue untuk urutan kedatangan (antrean).
Kuis Review 2: stack [A,B,C] puncak C + queue [X,Y,Z] depan X; satu pop + satu
dequeue -> C dari stack dan X dari queue (jawaban benar).
"""

# L34 Review 3 — "Kafe: Antrean Pesanan + Riwayat Koreksi".
# Queue 6 pesanan, layani 2 -> berikutnya Roti, menunggu [Roti, Nasi, Jus, Kue].
# Stack 4 koreksi, undo 2 -> tersisa [tambah gula, tanpa es], terakhir 'tanpa es'.
# Kasus kosong: 'Antrean kosong' / 'Tidak ada yang bisa dibatalkan', tanpa error.
# Kuis Review 3: Back browser = Stack, antrean unduhan = Queue (jawaban benar).
