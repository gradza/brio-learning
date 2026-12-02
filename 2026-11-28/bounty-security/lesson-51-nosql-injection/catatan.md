# BS51 — NoSQL & LDAP Injection (lab lokal)

Dijalankan `lab_nosql.py` (tiruan query MongoDB, data fiktif):
- Login valid berhasil; login salah gagal.
- Payload `{"password": {"$ne": ""}}` bypass login admin (role admin).
- Payload `$regex` `^adm` / `^s3c` juga bypass.
- Perbaikan (query berparameter + paksa tipe string) menolak kedua
  payload, login valid tetap jalan.
- LDAP: pola yang sama — filter `(uid=admin)` yang digabung dari string
  rawan injeksi `*)(uid=*`; perbaikan = escape / filter berparameter.

Catatan: lab PortSwigger Academy tidak bisa diakses di sesi ini
(egress dibatasi); lab lokal di atas mereplikasi perilaku $ne/$regex
yang sama.

## Kuis
Q: Manakah contoh payload NoSQL injection untuk bypass login?
A: `{"username": "admin", "password": {"$ne": ""}}`. (opsi 2 — benar)
