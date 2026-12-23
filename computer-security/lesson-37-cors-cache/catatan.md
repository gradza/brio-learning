# CORS & Cache (id 37)

Paling berbahaya: ACAO merefleksikan Origin apa pun + Allow-Credentials true -> situs penyerang membaca data terautentikasi. Origin null & akhiran domain longgar juga celah. Cache poisoning: header tak terkunci (X-Forwarded-Host) tersimpan untuk korban. Cache deception: /profil/x.css menyimpan halaman privat. Cegah: allowlist origin, Vary: Origin, cache key ternormalisasi, private/no-store untuk sensitif.

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
