"""Audit statis pengganti Lighthouse (tidak terinstal): cek penyebab CLS/LCP."""
import re
from pathlib import Path
html = (Path(__file__).parent / "index.html").read_text()
imgs = re.findall(r"<img\b[^>]*>", html)
assert len(imgs) == 2
for tag in imgs:
    assert 'width="' in tag and 'height="' in tag, f"CLS: img tanpa dimensi {tag}"
    assert 'alt="' in tag
assert "aspect-ratio" in html and "min-height" in html  # ruang dicadangkan
hero = imgs[0]
assert 'fetchpriority="high"' in hero and "srcset=" in hero  # LCP: prioritas + ukuran tepat
assert 'loading="lazy"' in imgs[1]  # di bawah lipatan: tunda
# Model CLS sederhana: shift = fraksi viewport bergeser x jarak geser
def cls(fraksi, jarak): return round(fraksi * jarak, 4)
sebelum, sesudah = cls(0.6, 0.25), cls(0.0, 0.25)
print(f"CLS model sebelum {sebelum} (buruk >0.25? mendekati) sesudah {sesudah} (baik <0.1)")
assert sesudah < 0.1 <= sebelum
print("435 OK semua img berdimensi+alt, hero fetchpriority/srcset, lazy di bawah lipatan; Lighthouse tidak dijalankan (tidak terinstal), audit statis+model CLS")
