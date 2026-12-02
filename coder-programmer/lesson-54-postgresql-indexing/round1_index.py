import sqlite3, time, random
random.seed(7)
con = sqlite3.connect(':memory:')
c = con.cursor()
c.execute('CREATE TABLE pelanggan (id INTEGER PRIMARY KEY, nama TEXT, kota TEXT, umur INTEGER)')
rows = [(f'Pelanggan-{i}', random.choice(['Jakarta','Bandung','Surabaya','Medan','Makassar']), random.randint(18,70)) for i in range(10000)]
c.executemany('INSERT INTO pelanggan VALUES (?,?,?,?)', [(i+1, n, k, u) for i,(n,k,u) in enumerate(rows)])
con.commit()
def timed(sql, params=()):
    t=time.perf_counter(); c.execute(sql, params); r=c.fetchall(); return (time.perf_counter()-t)*1000, len(r)
q = 'SELECT * FROM pelanggan WHERE kota=?'
plan_no = c.execute('EXPLAIN QUERY PLAN '+q, ('Jakarta',)).fetchall()
t1, n1 = timed(q, ('Jakarta',))
c.execute('CREATE INDEX idx_kota ON pelanggan(kota)')
plan_idx = c.execute('EXPLAIN QUERY PLAN '+q, ('Jakarta',)).fetchall()
t2, n2 = timed(q, ('Jakarta',))
assert n1 == n2 and n1 > 1500
print(f'L54R1 tanpa index: {t1:.2f}ms, plan={[p[3] for p in plan_no]}')
print(f'L54R1 dengan index: {t2:.2f}ms, plan={[p[3] for p in plan_idx]}, baris={n2}')
print('L54R1 PASS')
