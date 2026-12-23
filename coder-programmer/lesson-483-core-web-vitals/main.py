"""483 Core Web Vitals.
PENGGANTI JUJUR: tanpa browser/Lighthouse di lingkungan ini. Artefak HTML
(width/height+fetchpriority+lazy) + model simulasi Python untuk CLS/budget.
Angka CLS di sini model, BUKAN pengukuran lapangan/lab sungguhan."""
import pathlib
html = (pathlib.Path(__file__).parent / "index.html").read_text()
for token in ('width="1200"', 'height="630"', 'fetchpriority="high"', 'loading="lazy"'):
    assert token in html, token

# model CLS: geseran = fraksi viewport terdampak x jarak geser (fraksi viewport)
def cls(events):  # events: (impact_fraction, distance_fraction)
    return round(sum(i*d for i, d in events), 4)
# tanpa dimensi: gambar hero mendorong teks 0.45 viewport, dampak 0.6; iklan 0.2x0.5
cls_before = cls([(0.6, 0.45), (0.5, 0.2)])
# dengan width/height: ruang dipesan -> geseran ~0; sisa font swap kecil
cls_after = cls([(0.6, 0.0), (0.5, 0.0), (0.3, 0.01)])
assert cls_before == 0.37 and cls_after == 0.003
assert cls_before > 0.25 > 0.1 >= cls_after  # buruk -> baik (ambang CLS baik <=0.1)

# budget LCP (ms): target baik <=2500
lcp = {"ttfb": 400, "resource_load_delay": 200, "resource_load_time": 900, "render_delay": 300}
assert sum(lcp.values()) == 1800 <= 2500
# INP: tugas JS panjang 240ms dipecah chunk <=50ms agar input tidak terblokir lama
def chunk(task_ms, max_chunk=50):
    out = []
    while task_ms > 0:
        c = min(max_chunk, task_ms); out.append(c); task_ms -= c
    return out
chunks = chunk(240)
assert chunks == [50,50,50,50,40] and sum(chunks) == 240 and max(chunks) <= 50
inp_before, inp_after = 240, max(chunks)  # model: blokir terpanjang
assert inp_before > 200 >= inp_after     # ambang INP baik <=200ms
print(f"CLS model: sebelum={cls_before} (buruk>0.25) sesudah dimensi={cls_after} (baik<=0.1)")
print(f"LCP budget={sum(lcp.values())}ms (<=2500) rincian={lcp}")
print(f"INP model: tugas 240ms -> chunk {chunks}, blokir maks {inp_after}ms (<=200)")
print("OK 483 artefak HTML + model CLS/LCP/INP (pengganti jujur: bukan Lighthouse)")
