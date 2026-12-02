# BS52 — SSRF

Demo lokal `demo_ssrf.py`: endpoint metadata cloud
`http://169.254.169.254/latest/meta-data/` dan layanan internal
`http://localhost:3000/admin` bocor pada versi rentan, keduanya
ditolak 403 oleh versi ber-allowlist.

Perbaikan yang tepat: allowlist host yang diizinkan, tolak IP privat
dan link-local (169.254.0.0/16, 10/8, 172.16/12, 192.168/16,
::1, localhost), validasi skema http/https, dan jangan mengikuti
redirect ke host di luar allowlist.

## Kuis
Q: URL mana yang paling menunjukkan upaya SSRF ke metadata cloud?
A: `http://169.254.169.254/latest/meta-data/`. (opsi 4 — benar)
