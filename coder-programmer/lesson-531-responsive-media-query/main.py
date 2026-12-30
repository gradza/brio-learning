"""Harness: verifikasi berkas HTML + cerminkan logika breakpoint untuk diuji tanpa browser."""
from pathlib import Path
html=(Path(__file__).parent/"index.html").read_text()
def columns(width):  # cermin aturan CSS: <=560 ->1, <=900 ->2, selain itu 3
    return 1 if width<=560 else 2 if width<=900 else 3
if __name__=="__main__":
    assert 'name="viewport"' in html and "width=device-width" in html
    assert "@media (max-width:900px)" in html and "@media (max-width:560px)" in html
    assert "grid-template-columns:repeat(3,1fr)" in html
    assert [columns(w) for w in (1200,900,700,560,380)]==[3,2,2,1,1]
    print("531 OK breakpoint 1200/900/700/560/380 ->",[columns(w) for w in (1200,900,700,560,380)])
