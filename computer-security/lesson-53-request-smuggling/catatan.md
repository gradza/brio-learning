# BS53 — HTTP Request Smuggling (CL.TE)

Demo parser lokal `demo_smuggling.py`: request dengan
`Content-Length: 21` + `Transfer-Encoding: chunked` dan body
`0\r\n\r\nSMUGGLED-REQUEST`.
- Front-end (CL): body = 13 byte pertama, tidak ada sisa.
- Back-end (TE): chunk 0 = body kosong, sisa `SMUGGLED-REQUEST`
  ditempel ke request berikutnya -> desync antrean.
- Deteksi di lab nyata: timing + respons request berikutnya yang
  berubah; perbaikan: tolak CL+TE ganda, normalisasi header.

Catatan: lab PortSwigger CL.TE tidak bisa diakses di sesi ini
(egress dibatasi); demo parser di atas mereplikasi desync-nya.

## Kuis
Q: Apa yang terjadi pada serangan CL.TE?
A: Front-end memakai Content-Length, back-end memakai
   Transfer-Encoding, sehingga terjadi desync antrean request.
   (opsi 1 — benar)
