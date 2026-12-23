# 427 Docker Compose
Web+db sekali perintah; `depends_on: service_healthy` menunggu healthcheck, bukan sekadar container start. Volume menjaga data db. Docker tidak terinstal di VM — validasi struktur + simulasi, dinyatakan jujur.
Kuis: depends_on biasa tidak menjamin db siap menerima koneksi.
