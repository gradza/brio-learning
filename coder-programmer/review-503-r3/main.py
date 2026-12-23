"""Review 503 ronde 3 — API Reservasi Ruang Belajar (pengganti stdlib).

CATATAN JUJUR: FastAPI tidak tersedia di lingkungan ini (terverifikasi run
ini: `import fastapi` gagal), jadi berkas ini MENIRU perilaku FastAPI +
Pydantic dengan stdlib saja: validasi model masuk (422), response_model
yang menyaring field keluar, dan routing. Struktur FastAPI aslinya ada di
app.py di folder yang sama (tidak dijalankan di sini).

Spesifikasi:
  ReservasiMasuk : nama_pemesan (min 3), ruangan (min 1),
                   jumlah_orang (1..20), catatan_internal (opsional)
  ReservasiKeluar: id, nama_pemesan, ruangan, jumlah_orang
                   (catatan_internal TIDAK PERNAH keluar)
  POST /reservasi                 -> 201
  GET  /reservasi/ringkasan       -> didaftarkan SEBELUM /reservasi/{id}
  GET  /reservasi/{id}            -> 404 bila tidak ada
  GET  /reservasi?limit&offset    -> limit default 10, 1..50; offset >= 0
"""

# ------------------------------------------- metadata Field (description/example)
# Di FastAPI asli ini ditulis sebagai Field(..., description=..., examples=[...]);
# lihat app.py. Di sini disimpan sebagai data agar tetap terdokumentasi.

FIELD_META = {
    "nama_pemesan": {"description": "Nama pemesan ruang belajar", "example": "Ani"},
    "ruangan": {"description": "Nama/kode ruangan", "example": "Ruang A1"},
    "jumlah_orang": {"description": "Jumlah orang, 1 sampai 20", "example": 4},
    "catatan_internal": {"description": "Catatan internal petugas, tidak ditampilkan",
                         "example": "minta proyektor"},
    "limit": {"description": "Maksimum item per halaman (1-50)", "example": 10},
    "offset": {"description": "Jumlah item yang dilewati", "example": 0},
}


class GalatValidasi(Exception):
    """Meniru respons 422 FastAPI/Pydantic."""

    def __init__(self, detail):
        self.detail = detail


# --------------------------------------------------------------- model masuk

def validasi_reservasi_masuk(body):
    """Meniru ReservasiMasuk (Pydantic). Mengembalikan dict bersih."""
    if not isinstance(body, dict):
        raise GalatValidasi("body harus objek JSON")
    galat = []

    nama = body.get("nama_pemesan")
    if not isinstance(nama, str) or len(nama.strip()) < 3:
        galat.append("nama_pemesan: minimal 3 karakter")

    ruangan = body.get("ruangan")
    if not isinstance(ruangan, str) or len(ruangan.strip()) < 1:
        galat.append("ruangan: minimal 1 karakter")

    jumlah = body.get("jumlah_orang")
    if isinstance(jumlah, bool) or not isinstance(jumlah, int) or not 1 <= jumlah <= 20:
        galat.append("jumlah_orang: harus bilangan bulat 1..20")

    catatan = body.get("catatan_internal")
    if catatan is not None and not isinstance(catatan, str):
        galat.append("catatan_internal: harus teks atau kosong")

    if galat:
        raise GalatValidasi(galat)
    return {"nama_pemesan": nama.strip(), "ruangan": ruangan.strip(),
            "jumlah_orang": jumlah, "catatan_internal": catatan}


def ke_reservasi_keluar(record):
    """Meniru response_model=ReservasiKeluar: hanya field ini yang keluar."""
    return {k: record[k] for k in ("id", "nama_pemesan", "ruangan", "jumlah_orang")}


# ------------------------------------------------------------------- aplikasi

class AplikasiReservasi:
    def __init__(self):
        self._data = []
        self._id_berikutnya = 1

    # Urutan route penting: /reservasi/ringkasan harus dicocokkan SEBELUM
    # /reservasi/{id}, kalau tidak kata "ringkasan" tertangkap sebagai id
    # (di FastAPI asli urutan pendaftaran route menentukan hal yang sama).
    def tangani(self, method, path, query=None, body=None):
        query = query or {}
        try:
            if method == "POST" and path == "/reservasi":
                return self._buat(body)
            if method == "GET" and path == "/reservasi/ringkasan":   # sebelum {id}
                return 200, self._ringkasan()
            if method == "GET" and path.startswith("/reservasi/"):
                return self._ambil_satu(path.rsplit("/", 1)[1])
            if method == "GET" and path == "/reservasi":
                return self._daftar(query)
            return 404, {"detail": "route tidak ditemukan"}
        except GalatValidasi as e:
            return 422, {"detail": e.detail}

    def _buat(self, body):
        bersih = validasi_reservasi_masuk(body)
        record = {"id": self._id_berikutnya, **bersih}
        self._id_berikutnya += 1
        self._data.append(record)
        return 201, ke_reservasi_keluar(record)

    def _ringkasan(self):
        per_ruangan = {}
        for r in self._data:
            per_ruangan[r["ruangan"]] = per_ruangan.get(r["ruangan"], 0) + 1
        return {"total_reservasi": len(self._data),
                "total_orang": sum(r["jumlah_orang"] for r in self._data),
                "per_ruangan": per_ruangan}

    def _ambil_satu(self, id_teks):
        if not id_teks.isdigit():
            raise GalatValidasi("id: harus bilangan bulat")
        for r in self._data:
            if r["id"] == int(id_teks):
                return 200, ke_reservasi_keluar(r)
        return 404, {"detail": "reservasi tidak ditemukan"}

    def _daftar(self, query):
        limit = query.get("limit", 10)
        offset = query.get("offset", 0)
        galat = []
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
            galat.append("limit: harus 1..50")
        if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
            galat.append("offset: harus >= 0")
        if galat:
            raise GalatValidasi(galat)
        halaman = self._data[offset:offset + limit]
        return 200, [ke_reservasi_keluar(r) for r in halaman]


# ---------------------------------------------------------------------- uji

def main():
    app = AplikasiReservasi()
    print("Prediksi vs aktual:")
    hasil = []

    def catat(label, prediksi, aktual):
        cocok = prediksi == aktual
        hasil.append(cocok)
        print(f"  {label:<58} prediksi={prediksi}  aktual={aktual}  "
              f"{'COCOK' if cocok else 'MELESET'}")

    # 1) POST valid dengan catatan_internal -> 201, catatan tidak muncul
    status, payload = app.tangani("POST", "/reservasi", body={
        "nama_pemesan": "Ani", "ruangan": "Ruang A1", "jumlah_orang": 4,
        "catatan_internal": "minta proyektor"})
    catat("POST valid -> 201", 201, status)
    catat("catatan_internal tidak muncul di respons", False,
          "catatan_internal" in payload)
    assert payload == {"id": 1, "nama_pemesan": "Ani",
                       "ruangan": "Ruang A1", "jumlah_orang": 4}

    # 2) jumlah_orang 25 -> 422
    status, _ = app.tangani("POST", "/reservasi", body={
        "nama_pemesan": "Budi", "ruangan": "Ruang B2", "jumlah_orang": 25})
    catat("POST jumlah_orang=25 -> 422", 422, status)

    # validasi lain: nama terlalu pendek, ruangan kosong, jumlah 0
    for body in ({"nama_pemesan": "Al", "ruangan": "R1", "jumlah_orang": 2},
                 {"nama_pemesan": "Budi", "ruangan": "", "jumlah_orang": 2},
                 {"nama_pemesan": "Budi", "ruangan": "R1", "jumlah_orang": 0}):
        status, _ = app.tangani("POST", "/reservasi", body=body)
        assert status == 422, body

    # isi data untuk paginasi: total jadi 12 reservasi
    for i in range(2, 13):
        status, _ = app.tangani("POST", "/reservasi", body={
            "nama_pemesan": f"Pemesan {i}", "ruangan": f"Ruang {i % 3}",
            "jumlah_orang": 2})
        assert status == 201

    # 3) limit=100 -> 422; limit default 10; paginasi offset
    status, _ = app.tangani("GET", "/reservasi", query={"limit": 100})
    catat("GET /reservasi?limit=100 -> 422", 422, status)
    status, halaman1 = app.tangani("GET", "/reservasi")
    catat("GET /reservasi (default) -> 10 item", 10, len(halaman1))
    status, halaman2 = app.tangani("GET", "/reservasi",
                                   query={"limit": 10, "offset": 10})
    catat("GET offset=10 -> sisa 2 item", 2, len(halaman2))
    assert halaman1[0]["id"] == 1 and halaman2[0]["id"] == 11
    status, _ = app.tangani("GET", "/reservasi", query={"offset": -1})
    assert status == 422

    # 4) id tidak ada -> 404; ringkasan tidak tertangkap sebagai id
    status, _ = app.tangani("GET", "/reservasi/999")
    catat("GET /reservasi/999 -> 404", 404, status)
    status, ringkasan = app.tangani("GET", "/reservasi/ringkasan")
    catat("GET /reservasi/ringkasan -> 200 (bukan id)", 200, status)
    assert ringkasan["total_reservasi"] == 12
    status, satu = app.tangani("GET", "/reservasi/1")
    assert status == 200 and "catatan_internal" not in satu

    assert all(hasil), "ada prediksi yang meleset"
    print("\nBeda 422 vs 404: 422 berarti permintaan klien tidak lolos validasi "
          "(bentuk/nilai salah), sedangkan 404 berarti permintaan sah tetapi "
          "sumber daya yang diminta tidak ada.")
    print("SEMUA ASSERT LULUS.")


if __name__ == "__main__":
    main()
