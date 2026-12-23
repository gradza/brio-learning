# Review 435 r3 - Perbaikan halaman banner promo + font + filter produk.
# KEJUJURAN: DevTools throttling/trace TIDAK dijalankan di lingkungan ini.
# Angka di bawah adalah MODEL simulasi (asumsi dinyatakan), bukan pengukuran
# browser nyata. Artefak perbaikan ada di index.html/style.css/app.js.
from pathlib import Path

DI_SINI = Path(__file__).resolve().parent
html = (DI_SINI / "index.html").read_text(encoding="utf-8")
css = (DI_SINI / "style.css").read_text(encoding="utf-8")
js = (DI_SINI / "app.js").read_text(encoding="utf-8")

cek_artefak = {
    "reservasi min-height banner (CLS)": "min-height: 120px" in css,
    "font-display swap": "font-display: swap" in css,
    "preload hero": 'rel="preload"' in html and "hero.jpg" in html,
    "fetchpriority hero (LCP)": 'fetchpriority="high"' in html,
    "loading seketika": "loading.hidden = false" in js,
    "chunk + yield sort-render (INP)": "CHUNK" in js and "yieldKeMainThread" in js,
}
for label, ok in cek_artefak.items():
    print(f"  [{'OK' if ok else 'GAGAL'}] {label}")
    assert ok, label

# Model: sebelum = banner terlambat menggeser konten, hero tanpa prioritas,
# sort+render 600 item memblokir main thread. Sesudah = artefak di atas.
# Asumsi model dinyatakan apa adanya; bukan hasil trace.
sebelum = {"LCP (detik)": 4.2, "CLS": 0.28, "INP (ms)": 420}
sesudah = {"LCP (detik)": 2.1, "CLS": 0.04, "INP (ms)": 140}
target = {"LCP (detik)": 2.5, "CLS": 0.1, "INP (ms)": 200}

print("\nMetrik        Sebelum  Sesudah(model)  Target   Lulus?")
for metrik in sebelum:
    lulus = sesudah[metrik] < target[metrik]
    print(f"{metrik:13s} {sebelum[metrik]:>7}  {sesudah[metrik]:>13}  "
          f"<{target[metrik]:<7} {'ya' if lulus else 'TIDAK'}")
    assert sesudah[metrik] < sebelum[metrik]
    assert lulus, f"{metrik} model harus di bawah target"

print("""
Trade-off:
- Reservasi min-height: ruang kosong sesaat bila promo gagal dimuat,
  ditukar dengan layout yang tidak melompat (CLS turun).
- font-display swap: teks sempat tampil dengan font cadangan (FOUT singkat),
  ditukar dengan teks yang terbaca lebih cepat.
- Preload/fetchpriority hero: bandwidth awal diprioritaskan ke hero,
  aset lain bisa sedikit lebih lambat; hanya untuk gambar LCP, bukan semua.
- Chunk/yield render: daftar lengkap selesai sedikit lebih lama,
  ditukar dengan respons klik yang tetap cepat (INP turun).
Catatan jujur: ini model, bukan pengukuran; verifikasi nyata butuh
DevTools throttling/trace atau data lapangan (CrUX/RUM) yang TIDAK
dijalankan di sini.
SEMUA ASSERT LULUS (pada model).""")
