# 137 R3 — Rilis internal terlacak
Adaptasi jujur: workflow ditulis nyata, run disimulasikan lokal (tidak push GitHub/Flutter).
Checkout+setup diulang di job build karena tiap job berjalan di runner bersih terpisah;
berkas dari job verifikasi tidak otomatis ada di job build. Artifact bernama
app-internal-<run_number>-<sha> agar terlacak ke commit persis. Langkah CD berikutnya agar
sampai ke tester: unggah ke Firebase App Distribution atau Play Console internal testing.
Kuis: CI hijau hanya membuktikan kode terverifikasi+artifact dibuat; tanpa tahap CD yang
mengunggah ke jalur distribusi, pengguna Play Store tetap versi lama.
