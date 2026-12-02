import sqlite3, random
random.seed(11)
con = sqlite3.connect(':memory:'); c = con.cursor()
c.execute('CREATE TABLE pesanan (id INTEGER PRIMARY KEY, pelanggan_id INTEGER, status TEXT, total INTEGER, tanggal TEXT)')
rows = [(random.randint(1,500), random.choice(['selesai','batal','proses']), random.randint(10000,500000), f'2026-11-{random.randint(1,28):02d}') for _ in range(20000)]
c.executemany('INSERT INTO pesanan VALUES (?,?,?,?,?)', [(i+1, *r) for i,r in enumerate(rows)]); con.commit()
q = 'SELECT COUNT(*) FROM pesanan WHERE pelanggan_id=? AND status=?'
def plan(sql, p): return [x[3] for x in c.execute('EXPLAIN QUERY PLAN '+sql, p).fetchall()]
print('L54R2 tanpa index:', plan(q, (42,'selesai')))
c.execute('CREATE INDEX idx_pel_status ON pesanan(pelanggan_id, status)')
print('L54R2 composite   :', plan(q, (42,'selesai')))
c.execute('CREATE INDEX idx_aktif ON pesanan(pelanggan_id) WHERE status != \'batal\'')
print('L54R2 partial     :', plan('SELECT COUNT(*) FROM pesanan WHERE pelanggan_id=? AND status != \'batal\'', (42,)))
n = c.execute(q, (42,'selesai')).fetchone()[0]
print(f'L54R2 pelanggan 42 selesai = {n} pesanan')
print('L54R2 PASS')
