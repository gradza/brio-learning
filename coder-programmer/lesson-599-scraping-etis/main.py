"""Lesson 599 — Web scraping etis (simulasi lokal, tanpa situs nyata).

Substitusi jujur: latihan aslinya membuka robots.txt situs publik lalu
mengambil satu halaman yang diizinkan. Agar tidak membebani/melanggar
situs siapa pun, di sini dipakai halaman contoh lokal + robots.txt
contoh; alur etikanya sama persis: baca robots dulu, lewati path
terlarang, parse dengan html.parser, jeda antar-request disimulasikan
(dicatat 1 detik, tidak benar-benar tidur).
"""
from html.parser import HTMLParser
from urllib.parse import urlparse

ROBOTS_TXT = """\
User-agent: *
Disallow: /admin/
Disallow: /pribadi/
Allow: /artikel/
"""

HALAMAN_CONTOH = """\
<html><head><title>Beranda Contoh — Berita Hari Ini</title></head>
<body>
  <a href="/artikel/1">Artikel pertama</a>
  <a href="/artikel/2">Artikel kedua</a>
  <a href="/admin/rahasia">Panel admin</a>
  <a href="/tentang">Tentang kami</a>
  <a href="https://situs-lain.contoh/berita">Berita luar</a>
</body></html>
"""
BASE = "https://contoh.id/"


def path_terlarang(robots_txt):
    return [baris.split(":", 1)[1].strip()
            for baris in robots_txt.splitlines()
            if baris.lower().startswith("disallow:")]


def diizinkan(url, terlarang):
    path = urlparse(url).path
    return not any(path.startswith(p) for p in terlarang)


class PengambilJudulTautan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.judul = None
        self.tautan = []
        self._di_judul = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._di_judul = True
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.tautan.append(href)

    def handle_endtag(self, tag):
        if tag == "title":
            self._di_judul = False

    def handle_data(self, data):
        if self._di_judul:
            self.judul = data.strip()


if __name__ == "__main__":
    # 1) Etika dulu: baca robots.txt sebelum mengambil apa pun.
    terlarang = path_terlarang(ROBOTS_TXT)
    print("Path terlarang menurut robots.txt contoh:", terlarang)

    # 2) Ambil halaman yang diizinkan (lokal), parse judul + tautan.
    parser = PengambilJudulTautan()
    parser.feed(HALAMAN_CONTOH)
    print("Judul halaman:", parser.judul)
    print("Semua tautan :", parser.tautan)

    # 3) Saring: hanya tautan se-domain yang diizinkan robots.txt,
    #    dengan jeda 1 detik antar-request (disimulasikan/dicatat).
    jeda_tercatat = []
    akan_diambil = []
    for href in parser.tautan:
        url = href if href.startswith("http") else BASE.rstrip("/") + href
        if urlparse(url).netloc != urlparse(BASE).netloc:
            print(f"lewati (domain lain): {url}")
            continue
        if not diizinkan(url, terlarang):
            print(f"lewati (dilarang robots.txt): {url}")
            continue
        jeda_tercatat.append(1.0)  # jeda 1 detik sebelum request berikutnya
        akan_diambil.append(url)
    print("Akan diambil (dengan jeda 1 dtk):", akan_diambil)

    assert parser.judul == "Beranda Contoh — Berita Hari Ini"
    assert "/artikel/1" in parser.tautan and "/admin/rahasia" in parser.tautan
    assert akan_diambil == ["https://contoh.id/artikel/1",
                            "https://contoh.id/artikel/2",
                            "https://contoh.id/tentang"]
    assert all("/admin/" not in u and "/pribadi/" not in u for u in akan_diambil)
    assert jeda_tercatat == [1.0, 1.0, 1.0]
    print("PASS lesson 599: judul+tautan terekstrak, path terlarang dilewati.")
