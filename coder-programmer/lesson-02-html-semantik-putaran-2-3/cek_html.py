# Pemeriksa struktur HTML semantik + aksesibilitas (dipakai review2 & review3 L2).
# Syarat: tepat 1 <h1>, tepat 1 <main>, semua <img> punya alt tak kosong,
# semua input/textarea/select punya <label> (for=id), ada <html lang>,
# ada skip link, ada <nav aria-label>. Keluar 0 jika lulus, 1 jika gagal.
import sys
from html.parser import HTMLParser


class Pemeriksa(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.main = 0
        self.img_tanpa_alt = []
        self.input_ids = []  # list (tag, id)
        self.label_for = set()
        self.lang = None
        self.skip_link = False
        self.nav_aria = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "main":
            self.main += 1
        if tag == "html":
            self.lang = d.get("lang")
        if tag == "img" and not (d.get("alt") or "").strip():
            self.img_tanpa_alt.append(d.get("src", "?"))
        if tag in ("input", "textarea", "select"):
            self.input_ids.append((tag, d.get("id")))
        if tag == "label" and "for" in d:
            self.label_for.add(d["for"])
        if tag == "a" and (d.get("href") or "").startswith("#"):
            self.skip_link = True
        if tag == "nav" and d.get("aria-label"):
            self.nav_aria += 1


def periksa(path):
    p = Pemeriksa()
    with open(path, encoding="utf-8") as f:
        p.feed(f.read())
    tanpa_label = [(t, i) for t, i in p.input_ids if not i or i not in p.label_for]
    masalah = []
    if p.h1 != 1:
        masalah.append(f"h1 = {p.h1} (harus 1)")
    if p.main != 1:
        masalah.append(f"main = {p.main} (harus 1)")
    if not p.lang:
        masalah.append("html tanpa lang")
    if p.img_tanpa_alt:
        masalah.append(f"img tanpa alt: {p.img_tanpa_alt}")
    if tanpa_label:
        masalah.append(f"field tanpa label: {tanpa_label}")
    if not p.skip_link:
        masalah.append("tidak ada skip link")
    if p.nav_aria < 1:
        masalah.append("nav tanpa aria-label")
    print(f"File: {path}")
    print(f"  h1={p.h1}, main={p.main}, lang={p.lang}, img tanpa alt={len(p.img_tanpa_alt)}, "
          f"field={len(p.input_ids)}, tanpa label={len(tanpa_label)}, "
          f"skip link={'ya' if p.skip_link else 'tidak'}, nav aria-label={p.nav_aria}")
    if masalah:
        print("  GAGAL: " + "; ".join(masalah))
        return 1
    print("  LULUS: struktur semantik + aksesibilitas dasar terpenuhi.")
    return 0


if __name__ == "__main__":
    sys.exit(periksa(sys.argv[1]))
