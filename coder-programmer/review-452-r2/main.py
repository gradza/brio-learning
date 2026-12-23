# 452 Routing dan Data Fetching React (review ronde 2) - MODEL Python logika
# /lowongan? q,tipe,halaman di URL (React Router tidak dijalankan; apa adanya).
from urllib.parse import parse_qs, urlencode
LOWONGAN = [{"judul": f"Lowongan {i}", "perusahaan": f"PT {i}",
             "tipe": "remote" if i % 2 else "onsite"} for i in range(1, 13)]
PER_HALAMAN = 3

def fetch(q="", tipe="semua", halaman=1):
    """Simulasi fetch 600ms (jeda tidak benar-benar ditunggu di model)."""
    if q == "error": raise RuntimeError("fetch gagal (simulasi)")
    hasil = [x for x in LOWONGAN if q.lower() in x["judul"].lower()
             and (tipe == "semua" or x["tipe"] == tipe)]
    total_hal = max(1, -(-len(hasil) // PER_HALAMAN))
    halaman = min(max(1, halaman), total_hal)  # normalisasi, tidak crash
    awal = (halaman - 1) * PER_HALAMAN
    return hasil[awal:awal + PER_HALAMAN], total_hal, halaman

def normalisasi(params):
    q = params.get("q", [""])[0]; tipe = params.get("tipe", ["semua"])[0]
    try: halaman = int(params.get("halaman", ["1"])[0])
    except ValueError: halaman = 1
    if halaman < 1: halaman = 1
    bersih = {}
    if q: bersih["q"] = q
    if tipe != "semua": bersih["tipe"] = tipe
    if halaman != 1: bersih["halaman"] = str(halaman)
    return q, tipe, halaman, "/lowongan" + ("?" + urlencode(bersih) if bersih else "")

class Riwayat:  # model history browser: push vs replace (debounce q -> replace)
    def __init__(self): self.entri = ["/lowongan"]; self.pos = 0
    def push(self, url): self.entri = self.entri[:self.pos + 1] + [url]; self.pos += 1
    def replace(self, url): self.entri[self.pos] = url
    def back(self): self.pos = max(0, self.pos - 1); return self.entri[self.pos]
    def forward(self): self.pos = min(len(self.entri) - 1, self.pos + 1); return self.entri[self.pos]

h = Riwayat()
for ketik in ("l", "lo", "low"):  # debounce: tiap ketikan replace, bukan push
    _, _, _, url = normalisasi({"q": [ketik]}); h.replace(url)
assert h.entri == ["/lowongan?q=low"]  # riwayat tidak dipenuhi ketikan
_, _, _, url = normalisasi({"q": ["low"], "tipe": ["remote"]})  # ganti tipe -> halaman reset 1
h.push(url); assert "halaman" not in url
_, _, _, url2 = normalisasi({"q": ["low"], "tipe": ["remote"], "halaman": ["2"]})
h.push(url2)
assert h.back() == url and h.forward() == url2  # Back/Forward memulihkan filter

for mentah in ("halaman=abc", "halaman=0", "halaman=99", "q=&tipe=semua&halaman=1"):
    q, tipe, hal, url = normalisasi(parse_qs(mentah))
    data, total, hal_valid = fetch(q, tipe, hal)
    print(f"?{mentah:28} -> {url:32} halaman valid {hal_valid}/{total}, {len(data)} item")
    assert 1 <= hal_valid <= total
assert normalisasi(parse_qs("q=&tipe=semua&halaman=1"))[3] == "/lowongan"  # URL bersih

# Empat status
try: fetch(q="error"); assert False
except RuntimeError: print("status error: tombol Coba Lagi fetch ulang tanpa ubah URL")
data, _, _ = fetch(q="tidak-ada-yang-cocok")
assert data == []; print("status kosong: tombol Reset Filter membersihkan parameter")
data, total, _ = fetch(tipe="remote", halaman=1)
assert len(data) == 3 and total == 2; print(f"status sukses: remote halaman 1/{total}, {len(data)} item; loading ditampilkan saat fetch berjalan")
# URL berfilter dibuka langsung / reload -> hasil sama
q, tipe, hal, _ = normalisasi(parse_qs("tipe=remote&halaman=2"))
assert fetch(q, tipe, hal)[0] == fetch("", "remote", 2)[0]
print("452 r2 PASS: URL sumber kebenaran, replace debounce, normalisasi, 4 status, back/forward")
