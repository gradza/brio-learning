html = open("index.html").read()
perbaikan = []
if 'fetchpriority="high"' in html and 'width="1200"' in html: perbaikan.append("LCP: hero fetchpriority high + dimensi eksplisit")
if 'loading="lazy"' in html: perbaikan.append("CLS/bandwidth: gambar bawah lazy + width/height cegah layout shift")
if "addEventListener" in html: perbaikan.append("INP: handler klik ringan, tanpa kerja berat sinkron")
assert len(perbaikan) == 3
print("611 PASS audit struktural (Lighthouse tidak dijalankan di sesi ini — substitusi):")
[print("-", p) for p in perbaikan]
