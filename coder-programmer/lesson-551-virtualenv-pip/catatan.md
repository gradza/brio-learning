# 551 Virtualenv dan Pip

## Konsep (kata sendiri)
venv mengisolasi interpreter+paket per proyek agar versi tidak bertabrakan. python -m pip memastikan pip milik interpreter aktif. requirements.txt memin versi; .venv di-.gitignore karena bisa dibuat ulang.

## Refleksi
with_pip=False membuat uji offline; di proyek nyata pip dipasang dan requests diinstal dari requirements.

## Kuis
Kenapa venv tidak masuk Git? Karena dapat dibuat ulang dari daftar dependensi dan ukurannya besar (opsi indeks 1).

## Catatan jujur
venv sungguhan dibuat di tempdir; requests TIDAK diinstal (tanpa jaringan/pip) — hanya contoh pin di requirements.txt. Tanpa commit GitHub.
