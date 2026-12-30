# 555 Docker Compose

## Konsep (kata sendiri)
Compose mendefinisikan service app+db, jaringan internal (hostname=nama service), volume untuk data persisten, depends_on+healthcheck untuk kesiapan, retry koneksi tetap perlu.

## Refleksi
localhost di container menunjuk dirinya sendiri — kesalahan klasik.

## Kuis
Hostname db dari container app? db (opsi indeks 2), nama service di jaringan Compose.

## Catatan jujur
SIMULASI: docker tidak terpasang, compose tidak dijalankan; hanya cek struktur YAML teks + simulasi volume sqlite. Password 'secret' contoh latihan. Tanpa commit GitHub.
