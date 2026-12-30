import sqlite3
sql = open("perpustakaan.sql").read()
con = sqlite3.connect(":memory:")
setup, _, queries = sql.partition("-- (a)")
con.executescript(setup)
qs = [q.strip() for q in queries.split(";") if "SELECT" in q]
# buang baris komentar di depan tiap query
qs = [q[q.index("SELECT"):] for q in qs]
a, b, c = [con.execute(q).fetchall() for q in qs]
assert a == [("Ani", "Basis Data"), ("Budi", "Algoritma")], a
assert b == [("Jaringan",), ("Sejarah",)], b
assert c == [("Ani", 3), ("Budi", 2)], c
print("534 r2 PASS", a, b, c)
