"""480 r3: polling 5 detik vs WebSocket - tabel berangka, memo <=300 kata
rekomendasi di kalimat pertama, 3 komentar mentoring spesifik."""
import pathlib
HERE = pathlib.Path(__file__).parent
pengguna = 10_000  # asumsi eksplisit
req_polling_per_detik = pengguna / 5
latensi_polling_rata = 2.5          # detik, separuh interval
# Asumsi biaya: 1 server kecil menangani 500 req/detik polling atau 5.000 koneksi WS
server_polling = req_polling_per_detik / 500
server_ws = pengguna / 5_000
assert req_polling_per_detik == 2_000 and server_polling == 4 and server_ws == 2
tabel = [
    ("Latensi notifikasi", "~2,5 detik rata-rata (maks 5)", "<0,2 detik"),
    ("Beban server (10rb pengguna)", "2.000 req/detik terus-menerus, ~4 server kecil", "10rb koneksi idle, ~2 server kecil"),
    ("Kompleksitas", "rendah: HTTP biasa, stateless", "sedang: koneksi persisten, reconnect, heartbeat"),
    ("Risiko kegagalan", "lonjakan serempak (thundering herd)", "koneksi putus massal saat deploy, perlu backoff"),
]
for aspek, polling, ws in tabel:
    print(f"{aspek}: polling={polling} | websocket={ws}")
memo = (
    "Rekomendasi: pakai WebSocket untuk notifikasi. Konteks: 10.000 pengguna aktif "
    "membutuhkan notifikasi yang terasa seketika, dan product manager membatasi biaya "
    "server sementara engineer membatasi kompleksitas operasional. Bukti: polling tiap "
    "5 detik menghasilkan 2.000 request per detik terus-menerus (sekitar 4 server kecil) "
    "dengan latensi rata-rata 2,5 detik, sedangkan WebSocket menahan 10.000 koneksi idle "
    "di sekitar 2 server kecil dengan latensi di bawah 0,2 detik. Risiko utama pilihan "
    "ini adalah kompleksitas koneksi persisten: reconnect dengan backoff, heartbeat, dan "
    "penanganan deploy tanpa memutus semua klien sekaligus. Kriteria peninjauan ulang: "
    "evaluasi setelah 3 bulan atau bila koneksi bersamaan melewati 50.000, biaya server "
    "notifikasi melewati anggaran yang disepakati, atau tingkat error koneksi di atas 1%.")
kata = len(memo.split())
assert kata <= 300 and memo.startswith("Rekomendasi:")
komentar = [
    ("Klaim 'lebih modern' pada draf junior tidak menjawab kriteria apa pun.",
     "Pembaca pengambil keputusan tidak bisa menimbang biaya vs latensi.",
     "Ganti dengan angka: request per detik polling vs koneksi idle WebSocket pada 10rb pengguna."),
    ("Klaim 'lebih cepat' tanpa satuan dan pembanding.",
     "PM tidak tahu apakah kecepatannya sepadan dengan biaya operasional.",
     "Tulis latensi terukur/estimasi kedua pilihan dan asumsi jumlah penggunanya."),
    ("Tidak ada risiko atau kondisi peninjauan ulang.",
     "Keputusan terlihat permanen padahal skala bisa berubah.",
     "Tambahkan risiko utama WebSocket dan ambang terukur untuk meninjau ulang."),
]
dok = "# Polling vs WebSocket\n\n| Aspek | Polling 5d | WebSocket |\n|---|---|---|\n"
dok += "\n".join(f"| {a} | {p} | {w} |" for a, p, w in tabel)
dok += f"\n\nMemo ({kata} kata): {memo}\n\nKomentar mentoring:\n"
dok += "\n".join(f"{i}. {o} Dampak: {d} Saran: {s}" for i, (o, d, s) in enumerate(komentar, 1)) + "\n"
(HERE / "memo-websocket.md").write_text(dok)
print(f"memo {kata} kata (<=300), rekomendasi di kalimat pertama, 3 komentar spesifik")
print("480 r3 OK")
