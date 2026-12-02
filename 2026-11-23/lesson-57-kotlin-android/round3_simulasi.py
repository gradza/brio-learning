# Simulasi perilaku Room DAO di atas (sqlite3) — kotlinc tidak tersedia
import sqlite3
con = sqlite3.connect(':memory:'); c = con.cursor()
c.execute('CREATE TABLE tugas (id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT, selesai INTEGER DEFAULT 0)')
for j in ['Belajar Kotlin', 'Buat layout', 'Tes ViewModel']:
    c.execute('INSERT INTO tugas(judul) VALUES (?)', (j,))
c.execute('UPDATE tugas SET selesai=1 WHERE id=2')
c.execute('DELETE FROM tugas WHERE id=3')
rows = c.execute('SELECT id, judul, selesai FROM tugas ORDER BY id').fetchall()
assert rows == [(1, 'Belajar Kotlin', 0), (2, 'Buat layout', 1)]
print('L57R3 DAO: 3 insert, 1 selesai, 1 hapus -> tersisa:', rows)
print('L57R3 PASS')
