# 484 r3 uji payload

| Payload | Konteks | Pertahanan | Hasil |
|---|---|---|---|
| <img src=x onerror=alert(1)> | nama (teks) | textContent | tampil apa adanya, tidak dieksekusi |
| <svg onload=alert(1)> | bio (teks) | textContent | tampil apa adanya |
| javascript:alert(1) | URL | validasi https saja | ditolak, bukan tautan |
| http://contoh.id | URL | validasi https saja | ditolak |
| https://contoh.id | URL | lolos + rel noopener noreferrer | tautan berfungsi |
| app.js sendiri | script | CSP script-src 'self' | tidak diblokir (file eksternal se-origin) |
