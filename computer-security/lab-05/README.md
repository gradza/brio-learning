# Lab-05 — API lokal sengaja rentan (localhost saja)

API milik sendiri, Python stdlib saja (`http.server`, `json`, `urllib`).
Tidak ada framework, tidak ada tool eksternal, tidak ada target luar.

```bash
python3 vulnerable_api.py   # terminal 1 — 127.0.0.1:8765
python3 exploit.py          # terminal 2 — membuktikan 3 temuan
```

Akun demo (bukan kredensial sungguhan): Alice id 1 / token `alice-token`,
Bob id 2 / token `bob-token`. Data sensitif di lab adalah data PALSU
(`FAKE-HASH-...`, nomor KTP contoh) — bukan data orang nyata.

## Ronde 2 — endpoint /api/v2/orders/<id> (port 8766)

```bash
python3 vulnerable_api_v2.py   # terminal 1 — 127.0.0.1:8766
python3 exploit_ronde2.py      # terminal 2 — BOLA (+1/-1/acak), exposure, mass assignment
```

Penguji: Citra id 101 / token `token-101`. Pesanan: 5001 milik 101;
5000 & 5002 milik 102 (Dedi); 5003 milik 103 (Eka). Hasil: 3/3 terbukti
(API1:2023 BOLA pada 3 ID tetangga; API3:2023 exposure 5 field +
mass assignment di PUT order & PATCH user). Detail + jurnal 10 baris:
`../lesson-05-api-ronde-2.md`.

## Ronde 3 — API v3: dokumentasi profil dulu, mass assignment + BFLA (port 8767/8768)

```bash
python3 vulnerable_api_v3.py   # terminal 1 — 127.0.0.1:8767 (sengaja rentan)
python3 exploit_ronde3.py      # terminal 2 — mass assignment (Citra jadi admin)
                                # + BFLA (Dedi hapus akun Eka via fungsi admin)
python3 api_v3_fixed.py        # terminal 1 — 127.0.0.1:8768 (versi diperbaiki)
python3 exploit_ronde3_fixed.py # terminal 2 — serangan sama vs server diperbaiki
```

Ronde 3 mendokumentasikan dulu API update profil (field sah: `name`,
`email`, `phone`, `address`; field sensitif: `role`, `is_admin`, `id`,
`password_hash`), lalu membuktikan eskalasi lewat PATCH dan — sebagai
kasus TERPISAH untuk kuis — penghapusan akun lewat fungsi admin.
Perbaikan dibuktikan berjalan: PATCH allowlist + DTO, DELETE cek peran
(403 untuk user biasa). Output lengkap tersimpan di
`exploit_ronde3_output.txt` dan `exploit_ronde3_fixed_output.txt`.
Detail + laporan mini 10 baris: `../lesson-05-api-ronde-3.md`.
