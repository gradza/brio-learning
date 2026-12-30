"""Lesson 597 — GraphQL perpustakaan: schema + 2 query + resolver simulasi.

Schema lengkap ada di schema.graphql (Anggota, Buku, Peminjaman).
Di sini resolver Python stdlib mengeksekusi dua query contoh terhadap
data contoh: resolver = fungsi yang mengambil/menghitung data per field.
"""
from pathlib import Path

# --- Data contoh (pengganti database) ---
ANGGOTA = {
    "A1": {"id": "A1", "nama": "Sari"},
    "A2": {"id": "A2", "nama": "Bimo"},
}
BUKU = {
    "B1": {"id": "B1", "judul": "Laskar Pelangi", "penulis": "Andrea Hirata", "tahun": 2005},
    "B2": {"id": "B2", "judul": "Bumi Manusia", "penulis": "Pramoedya Ananta Toer", "tahun": 1980},
    "B3": {"id": "B3", "judul": "Sapiens", "penulis": "Yuval Noah Harari", "tahun": 2011},
}
PEMINJAMAN = [
    {"id": "P1", "anggotaId": "A1", "bukuId": "B1",
     "tanggalPinjam": "2026-12-20", "tanggalKembali": None},
    {"id": "P2", "anggotaId": "A1", "bukuId": "B3",
     "tanggalPinjam": "2026-12-22", "tanggalKembali": None},
    {"id": "P3", "anggotaId": "A2", "bukuId": "B2",
     "tanggalPinjam": "2026-12-10", "tanggalKembali": "2026-12-24"},
]

QUERY_1 = """
query BukuDipinjam($id: ID!) {
  anggota(id: $id) {
    nama
    peminjamanAktif { buku { judul penulis } tanggalPinjam }
  }
}
"""
QUERY_2 = """
query DetailBuku($id: ID!) {
  buku(id: $id) { judul penulis tahun }
}
"""


# --- Resolver: satu fungsi per field yang perlu diambil/dihitung ---
def resolve_peminjaman_aktif(anggota_id):
    """Field Anggota.peminjamanAktif: pinjam yang belum kembali."""
    return [p for p in PEMINJAMAN
            if p["anggotaId"] == anggota_id and p["tanggalKembali"] is None]


def query_buku_dipinjam_anggota(anggota_id):
    anggota = ANGGOTA[anggota_id]
    return {
        "nama": anggota["nama"],
        "peminjamanAktif": [
            {"buku": {"judul": BUKU[p["bukuId"]]["judul"],
                      "penulis": BUKU[p["bukuId"]]["penulis"]},
             "tanggalPinjam": p["tanggalPinjam"]}
            for p in resolve_peminjaman_aktif(anggota_id)
        ],
    }


def query_detail_buku(buku_id):
    b = BUKU[buku_id]
    return {"judul": b["judul"], "penulis": b["penulis"], "tahun": b["tahun"]}


if __name__ == "__main__":
    schema = Path(__file__).with_name("schema.graphql").read_text(encoding="utf-8")
    for tipe in ("type Anggota", "type Buku", "type Peminjaman", "type Query"):
        assert tipe in schema, f"schema.graphql kehilangan {tipe}"

    print("Query 1 — buku yang sedang dipinjam anggota A1:")
    print(QUERY_1.strip())
    hasil1 = query_buku_dipinjam_anggota("A1")
    print("Hasil:", hasil1)
    assert hasil1["nama"] == "Sari"
    judul_dipinjam = [p["buku"]["judul"] for p in hasil1["peminjamanAktif"]]
    assert judul_dipinjam == ["Laskar Pelangi", "Sapiens"]
    # Peminjaman P3 milik A2 yang sudah kembali tidak ikut.
    assert query_buku_dipinjam_anggota("A2")["peminjamanAktif"] == []

    print("\nQuery 2 — detail buku B2 beserta penulisnya:")
    print(QUERY_2.strip())
    hasil2 = query_detail_buku("B2")
    print("Hasil:", hasil2)
    assert hasil2 == {"judul": "Bumi Manusia",
                      "penulis": "Pramoedya Ananta Toer", "tahun": 1980}
    print("PASS lesson 597: schema lengkap, 2 query terjawab resolver dengan benar.")
