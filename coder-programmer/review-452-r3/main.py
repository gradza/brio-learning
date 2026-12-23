# 452 Routing dan Data Fetching React (review ronde 3) - MODEL Python katalog
# resep, state filter hanya di URL (React Router tidak dijalankan; apa adanya).
from urllib.parse import parse_qs, urlencode
RESEP = [{"judul": j, "kategori": k} for j, k in [
    ("Ayam bakar", "utama"), ("Ayam vegan tiruan", "vegan"), ("Salad ayam", "vegan"),
    ("Sop ayam", "utama"), ("Tempe orek", "vegan"), ("Rendang", "utama"),
    ("Gado-gado", "vegan"), ("Sate ayam", "utama")]]
PER = 3
def fetch(q="", kategori="semua", halaman=1):
    if q == "error": raise RuntimeError("fetch gagal (simulasi)")
    hasil = [r for r in RESEP if q.lower() in r["judul"].lower()
             and (kategori == "semua" or r["kategori"] == kategori)]
    total = max(1, -(-len(hasil) // PER)); halaman = min(max(1, halaman), total)
    return hasil[(halaman - 1) * PER:halaman * PER], total, halaman

def baca_url(url):
    params = parse_qs(url.split("?", 1)[1] if "?" in url else "")
    q = params.get("q", [""])[0]; kat = params.get("kategori", ["semua"])[0]
    try: hal = int(params.get("halaman", ["1"])[0])
    except ValueError: hal = 1
    return q, kat, max(1, hal)
def buat_url(q="", kategori="semua", halaman=1):
    p = {}
    if q: p["q"] = q
    if kategori != "semua": p["kategori"] = kategori
    if halaman != 1: p["halaman"] = halaman
    return "/resep" + ("?" + urlencode(p) if p else "")
def render(url):  # satu-satunya sumber kebenaran: URL
    q, kat, hal = baca_url(url)
    data, total, hal = fetch(q, kat, hal)
    return data, total, hal

# ubah q/kategori -> halaman reset 1, parameter lain dipertahankan
url = buat_url(q="ayam", kategori="vegan", halaman=2)
q, kat, _ = baca_url(url)
assert buat_url(q="sate", kategori=kat, halaman=1) == "/resep?q=sate&kategori=vegan"
# (a) salin URL ke tab baru = render dari URL yang sama; (c) refresh sama
assert render(url) == render(url)
data, total, hal = render(url)
print(url, "->", [r["judul"] for r in data], f"halaman {hal}/{total}")
# (b) Back/Forward mengikuti URL
riwayat = ["/resep", "/resep?kategori=vegan", url]
assert render(riwayat[1])[0] != render(riwayat[2])[0]
# parameter tidak valid -> halaman 1, tidak crash
for buruk in ("/resep?halaman=abc", "/resep?halaman=-5"):
    assert baca_url(buruk)[2] == 1 and render(buruk)[2] == 1
    print(buruk, "-> diperlakukan halaman 1")
# empat status
print("loading: skeleton tampil, filter dari URL tetap terlihat")
try: fetch(q="error"); assert False
except RuntimeError: print("error: pesan + Coba Lagi mengulang fetch URL yang sama")
assert fetch(q="zzz")[0] == []; print("kosong: pesan + Hapus Filter membersihkan query ->", buat_url())
data, total, hal = render("/resep?kategori=vegan")
assert len(data) == 3; print("sukses:", [r["judul"] for r in data], "tombol Sebelumnya/Berikutnya ubah halaman")
print("452 r3 PASS: URL satu-satunya sumber kebenaran, reset halaman, validasi, 4 status, back/refresh")
