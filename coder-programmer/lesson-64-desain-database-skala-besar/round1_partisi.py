import sqlite3, time
con = sqlite3.connect(':memory:'); c = con.cursor()
# Simulasi partisi range per tahun: 3 tabel partisi, query 1 tahun hanya baca 1 partisi
for th in (2024, 2025, 2026):
    c.execute(f'CREATE TABLE pesanan_{th} (id INTEGER PRIMARY KEY, total INTEGER)')
    c.executemany(f'INSERT INTO pesanan_{th}(total) VALUES (?)', [(i,) for i in range(20000)])
con.commit()
def hitung(sql):
    t = time.perf_counter(); n = c.execute(sql).fetchone()[0]; return n, (time.perf_counter() - t) * 1000
n1, t1 = hitung('SELECT COUNT(*) FROM pesanan_2026 WHERE total > 15000')
# Tanpa partisi: union semua tahun (3x baris dibaca)
n2, t2 = hitung('SELECT COUNT(*) FROM (SELECT total FROM pesanan_2024 UNION ALL SELECT total FROM pesanan_2025 UNION ALL SELECT total FROM pesanan_2026) WHERE total > 15000')
assert n1 == 4999 and n2 == 14997
print(f'L64R1 1 partisi (2026): {n1} baris, {t1:.2f}ms | semua partisi: {n2} baris, {t2:.2f}ms — pruning menghemat ~2/3 pemindaian')
print('L64R1 PASS')
