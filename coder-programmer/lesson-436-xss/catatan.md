# 436 Keamanan Frontend: XSS
- XSS: data pengguna diperlakukan sebagai kode. Pertahanan berlapis: textContent/escaping framework, sanitasi bila HTML memang perlu, CSP sebagai jaring pengaman.
- Base64 bukan pertahanan; localStorage bukan tempat aman untuk token sensitif.
- Kuis: cara teraman menampilkan nama sebagai teks = textContent atau escaping bawaan framework.
