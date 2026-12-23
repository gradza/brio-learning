# 484 r2 uji payload

| Payload | Hasil | Lapisan |
|---|---|---|
| ?q=<img src=x onerror=alert(1)> | tampil sebagai teks, tidak dieksekusi | textContent |
| ?q=<script>alert(1)</script> | tampil sebagai teks | textContent (+CSP script-src 'self') |
| javascript:alert(1) sebagai URL profil | ditolak | validasi protokol |
| data:text/html,... | ditolak | validasi protokol |
| https://contoh.id/profil | diterima sebagai tautan | validasi protokol lolos |
