# Desain Offline-First — Catatan + Outbox

- **Sumber kebenaran lokal:** catatan ditulis ke penyimpanan lokal dulu
  (status `queued`), UI tidak pernah menunggu jaringan.
- **Outbox:** antrean FIFO berisi operasi yang belum terkonfirmasi server.
  Sinkronisasi mengirim **satu per satu**; status berubah `synced` hanya
  setelah server mengonfirmasi, jadi kegagalan di tengah tidak menghilangkan
  sisa antrean dan urutan terjaga.
- **Idempotency key:** tiap catatan membawa UUID; kirim ulang setelah
  timeout aman karena server mengabaikan key yang sudah diterima.
- **Konflik (di luar simulasi ini):** untuk edit bersamaan, strategi awal
  last-write-wins per catatan + cap waktu; merge teks penuh ditunda sampai
  ada kebutuhan nyata.
- **Pemicu sync:** konektivitas kembali, aplikasi ke foreground, dan tombol
  manual; backoff eksponensial bila server menolak.
