"""Peta modul e-commerce: skor kebutuhan pisah vs biaya distribusi."""

MODUL = {
    # nama: (skala_beda, tim_mandiri, deploy_sering, data_terpisah, kopling_transaksi)
    "katalog":    (5, 3, 4, 4, 1),  # baca-heavy, bisa cache/CDN
    "pesanan":    (3, 2, 3, 2, 5),  # inti transaksi, kopling tinggi
    "pembayaran": (2, 3, 2, 4, 4),  # kepatuhan/audit, isolasi berguna
    "pengiriman": (3, 2, 3, 3, 2),  # integrasi kurir eksternal
}

def skor(v):
    skala, tim, deploy, data, kopling = v
    manfaat = skala + tim + deploy + data
    biaya = kopling * 2  # transaksi terdistribusi mahal: konsistensi, retry, observability
    return manfaat - biaya

for nama, v in MODUL.items():
    s = skor(v)
    print(f"{nama:12s} skor {s:+d} -> {'kandidat pisah' if s >= 8 else 'tetap monolith/modular'}")
assert skor(MODUL["katalog"]) >= 8
assert skor(MODUL["pesanan"]) < 8
print("Keputusan: pisahkan katalog dulu (skala baca beda, kopling rendah);")
print("pesanan tetap di monolith modular (transaksi inti, tim kecil, domain berubah).")
print("437 OK keputusan berbasis bottleneck nyata, bukan tren")
