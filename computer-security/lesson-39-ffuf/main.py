"""ffuf & wordlist: fuzzing bertanggung jawab atas fixture lokal (tanpa target eksternal)."""

# Fixture aplikasi lab lokal: path -> (status, ukuran body)
LAB = {"/": (200, 5120), "/login": (200, 2048), "/admin": (403, 300),
       "/api": (301, 180), "/backup.zip": (200, 99999), "/.git/config": (403, 300)}
NOT_FOUND = (404, 1234)          # halaman 404 kustom: ukuran sama untuk semua path tak ada

def fuzz(wordlist, lab=LAB, match=(200, 301, 403), filter_size=(), rate=20, threads=5):
    assert rate <= 20 and threads <= 10, "rate/thread wajib dibatasi (anti-DoS, aturan program)"
    assert len(wordlist) <= 1000, "mulai wordlist kecil dulu"
    hits, requests = [], 0
    for word in wordlist:
        requests += 1
        status, size = lab.get("/" + word.strip("/"), NOT_FOUND)
        if status in match and size not in filter_size:
            hits.append(("/" + word.strip("/"), status, size))
    return hits, requests

# Ronde 1: wordlist kecil common -> kandidat nyata, 404 kustom tersaring status
words = ["login", "admin", "api", "backup.zip", "tidak-ada", "xyz123"]
hits, n = fuzz(words)
assert n == 6 and [h[0] for h in hits] == ["/login", "/admin", "/api", "/backup.zip"]

# Ronde 2: filter ukuran (-fs) membuang false positive berukuran sama; validasi manual tetap wajib
hits2, _ = fuzz(words + [".git/config"], filter_size=(300,))
assert [h[0] for h in hits2] == ["/login", "/api", "/backup.zip"]  # /admin ikut tersaring: catat risikonya

# Ronde 3: rem etika — konfigurasi membanjiri ditolak sebelum request pertama
for kw in ({"rate": 1000}, {"threads": 200}):
    try:
        fuzz(words, **kw); raise AssertionError(kw)
    except AssertionError as e:
        assert "dibatasi" in str(e)
try:
    fuzz(["w"] * 5000); raise AssertionError
except AssertionError as e:
    assert "wordlist kecil" in str(e)
print("39 ffuf: wordlist kecil + filter status/ukuran + rem rate/thread OK (fixture lokal)")
