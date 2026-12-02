# Lab 04 — IDOR/BOLA (localhost, API milik sendiri)

## File

- `app_vulnerable.py` — API yang SENGAJA rentan (tanpa cek otorisasi)
- `app_fixed.py` — API yang sama + cek ownership (hanya boleh baca id sendiri)
- `exploit.py` — pembuktian: login sebagai alice (id=1), coba baca bob (id=2)

## Ronde 2 (22 Nov 2026) — kebocoran data di body respons redirect

- `app_redirect_vuln.py` — API yang SENGAJA rentan, endpoint `GET /my-account?id=<id>`,
  menjawab 302 (Location: akun sesi sendiri) TAPI body tetap berisi data pemilik id
  yang diminta; port `127.0.0.1:8004`
- `exploit_redirect.py` — pembuktian dengan `http.client` TANPA mengikuti redirect
  (membaca RAW response): id sendiri, id orang lain (carlos), id tidak ada,
  plus kontrol "ikuti redirect seperti browser"

```bash
# RUN Ronde 2 — redirect leak (harus: [2] 302 + body data carlos bocor)
python3 app_redirect_vuln.py &
python3 exploit_redirect.py
kill %1
```

## Ronde 3 (22 Nov 2026) — IDOR dengan UUID yang tidak bisa ditebak

- `app_uuid_vuln.py` — API yang SENGAJA rentan, ID user = UUID (tidak bisa
  ditebak), endpoint `GET /my-account?id=<uuid>` + halaman publik
  `GET /blog` yang membocorkan UUID carlos lewat tautan penulis postingan;
  port `127.0.0.1:8005`. Tanpa sesi -> 401; dengan sesi apa pun -> 200 +
  data pemilik UUID yang diminta (tanpa cek kepemilikan).
- `app_uuid_fixed.py` — API yang sama + cek ownership berbasis sesi
  (id yang diminta != id sesi -> 403, dicek sebelum memeriksa keberadaan).
- `exploit_uuid.py` — pembuktian: ekstrak UUID carlos dari /blog, lalu tiga
  kontrol (a) wiener -> UUID carlos, (b) tanpa sesi -> UUID carlos,
  (c) wiener -> UUID acak yang tidak ada. Output tersimpan di
  `exploit-uuid-output.txt` (vuln) dan `exploit-uuid-fixed-output.txt` (fixed).

```bash
# RUN Ronde 3 — vulnerable (harus: [a] 200 + data carlos bocor, [b] 401, [c] 404)
python3 app_uuid_vuln.py &
python3 exploit_uuid.py
kill %1

# RUN Ronde 3 — fixed (harus: [a] 403, [1] tetap 200; [c] ikut 403 karena
# cek ownership mendahului cek keberadaan -- sengaja, anti-oracle)
python3 app_uuid_fixed.py &
python3 exploit_uuid.py
kill %1
```

## Cara menjalankan ulang

```bash
# RUN 1 — vulnerable (harus 200 + data bob bocor)
python3 app_vulnerable.py &
python3 exploit.py
kill %1

# RUN 2 — fixed (harus 403)
python3 app_fixed.py &
python3 exploit.py
kill %1
```

Server hanya bind `127.0.0.1:8001`. Data fiktif (`example.local`, API key demo).
Jangan jalankan file-file ini menghadap internet / terhadap target lain.
