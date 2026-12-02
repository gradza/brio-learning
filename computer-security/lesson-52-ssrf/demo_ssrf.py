"""Demo SSRF lokal (BS52): server tiruan yang fetch URL dari parameter.
TIDAK ada request ke internet; target 'internal' disimulasikan.
Jalankan: python3 demo_ssrf.py"""
import re

ALLOWLIST = re.compile(r"^https://api\.contoh\.com/")

def fetch_rentan(url):
    """Rentan: URL apa pun diikuti."""
    if url.startswith("http://169.254.169.254/"):
        return '200: {"instance-id": "i-123", "role": "admin"}  <- METADATA CLOUD BOCOR'
    if url.startswith("http://localhost:3000/admin"):
        return "200: panel admin internal  <- LAYANAN INTERNAL BOCOR"
    return "200: konten publik"

def fetch_aman(url):
    """Perbaikan: allowlist host + tolak IP privat/metadata."""
    if not ALLOWLIST.match(url):
        return "403: URL tidak diizinkan (allowlist)"
    return "200: konten publik dari api.contoh.com"

if __name__ == "__main__":
    for u in ["https://api.contoh.com/produk/123",
              "http://169.254.169.254/latest/meta-data/",
              "http://localhost:3000/admin"]:
        print("RENTAN " + u + " -> " + fetch_rentan(u))
    for u in ["https://api.contoh.com/produk/123",
              "http://169.254.169.254/latest/meta-data/",
              "http://localhost:3000/admin"]:
        print("AMAN   " + u + " -> " + fetch_aman(u))
    assert "BOCOR" in fetch_rentan("http://169.254.169.254/latest/meta-data/")
    assert fetch_aman("http://169.254.169.254/latest/meta-data/").startswith("403")
    print("KESIMPULAN: SSRF terjadi karena URL parameter diikuti mentah-mentah;")
    print("perbaikan = allowlist host + blokir IP privat/link-local + validasi skema.")
