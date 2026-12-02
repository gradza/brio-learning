import sqlite3, random
random.seed(3)
con = sqlite3.connect(':memory:'); c = con.cursor()
c.execute('CREATE TABLE akun (id INTEGER PRIMARY KEY, email TEXT)')
doms = ['gmail.com','yahoo.com','proton.me','outlook.com']
rows = [(f'user{i}@{random.choice(doms)}',) for i in range(20000)]
c.executemany('INSERT INTO akun(email) VALUES (?)', rows); con.commit()
def plan(sql, p=()): return [x[3] for x in c.execute('EXPLAIN QUERY PLAN '+sql, p).fetchall()]
q1 = 'SELECT * FROM akun WHERE LOWER(email)=?'
print('L54R3 tanpa expr-index:', plan(q1, ('[EMAIL-REDACTED]',)))
c.execute('CREATE INDEX idx_email_lower ON akun(LOWER(email))')
print('L54R3 dengan expr-index:', plan(q1, ('[EMAIL-REDACTED]',)))
q2 = "SELECT COUNT(*) FROM akun WHERE email LIKE 'user1%'"
print('L54R3 LIKE prefix plan :', plan(q2))
print('L54R3 user1% =', c.execute(q2).fetchone()[0], 'akun; cari user123 =', c.execute(q1, ('[EMAIL-REDACTED]',)).fetchone())
print('L54R3 PASS')
