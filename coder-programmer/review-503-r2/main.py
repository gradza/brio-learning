"""Review 503 ronde 2 - Model bersarang ala FastAPI/Pydantic.

CATATAN JUJUR: FastAPI/pydantic TIDAK tersedia di lingkungan ini
(ModuleNotFoundError saat dicek), jadi berkas ini memakai PENGGANTI stdlib
yang meniru persis perilaku yang diuji:
  - validasi model bersarang dengan batas field (min_length, Literal,
    rentang angka, daftar min 1) dan error ber-`loc` seperti pydantic,
  - handler POST /pinjam -> 201 dengan response_model PinjamOut
    (id, nama_peminjam, total_alat, status="diterima") yang MENYARING
    field internal catatan_admin agar tidak bocor,
  - GET /pinjam/{id} -> 404 bila tidak ada.
Struktur modelnya sama dengan versi FastAPI-nya:

    class Anggota(BaseModel):
        nama: str = Field(min_length=3)
        jurusan: Literal["informatika", "elektro", "mesin"]
    class Alat(BaseModel):
        nama_alat: str
        jumlah: int = Field(ge=1, le=5)
        durasi_hari: int = Field(ge=1, le=14)
    class PermintaanPinjam(BaseModel):
        anggota: Anggota
        daftar_alat: list[Alat] = Field(min_length=1)
    class PinjamOut(BaseModel):
        id: int; nama_peminjam: str; total_alat: int; status: str

Stdlib-only.
"""
from dataclasses import dataclass, field

JURUSAN_VALID = ("informatika", "elektro", "mesin")


class ValidationError(Exception):
    """Meniru pydantic ValidationError: daftar error ber-loc."""

    def __init__(self, errors):
        self.errors = errors  # [{"loc": (...), "msg": ...}, ...]
        super().__init__(str(errors))


@dataclass
class Anggota:
    nama: str
    jurusan: str


@dataclass
class Alat:
    nama_alat: str
    jumlah: int
    durasi_hari: int


@dataclass
class PermintaanPinjam:
    anggota: Anggota
    daftar_alat: list


@dataclass
class PinjamRecord:  # record internal server (punya field rahasia)
    id: int
    permintaan: PermintaanPinjam
    status: str = "diterima"
    catatan_admin: str = "cek riwayat keterlambatan peminjam ini"


def _cek_int(errors, loc, nilai, lo, hi):
    if not isinstance(nilai, int) or isinstance(nilai, bool):
        errors.append({"loc": loc, "msg": "Input should be a valid integer"})
    elif not lo <= nilai <= hi:
        errors.append({"loc": loc, "msg": f"Input should be between {lo} and {hi}"})


def validasi_permintaan(payload):
    """Pengganti parsing PermintaanPinjam(**payload) pydantic."""
    errors = []
    if not isinstance(payload, dict):
        raise ValidationError([{"loc": (), "msg": "Input should be a dictionary"}])

    anggota_raw = payload.get("anggota") or {}
    nama = anggota_raw.get("nama")
    if not isinstance(nama, str) or len(nama) < 3:
        errors.append({"loc": ("anggota", "nama"),
                       "msg": "String should have at least 3 characters"})
    jurusan = anggota_raw.get("jurusan")
    if jurusan not in JURUSAN_VALID:
        errors.append({"loc": ("anggota", "jurusan"),
                       "msg": f"Input should be one of {JURUSAN_VALID}"})

    daftar_raw = payload.get("daftar_alat")
    if not isinstance(daftar_raw, list) or len(daftar_raw) < 1:
        errors.append({"loc": ("daftar_alat",),
                       "msg": "List should have at least 1 item"})
        daftar_raw = daftar_raw if isinstance(daftar_raw, list) else []
    for i, alat in enumerate(daftar_raw):
        alat = alat or {}
        if not isinstance(alat.get("nama_alat"), str) or not alat["nama_alat"]:
            errors.append({"loc": ("daftar_alat", i, "nama_alat"),
                           "msg": "Field required"})
        _cek_int(errors, ("daftar_alat", i, "jumlah"), alat.get("jumlah"), 1, 5)
        _cek_int(errors, ("daftar_alat", i, "durasi_hari"), alat.get("durasi_hari"), 1, 14)

    if errors:
        raise ValidationError(errors)
    return PermintaanPinjam(
        anggota=Anggota(nama=nama, jurusan=jurusan),
        daftar_alat=[Alat(a["nama_alat"], a["jumlah"], a["durasi_hari"])
                     for a in daftar_raw],
    )


def pinjam_out(record):
    """Pengganti response_model=PinjamOut: HANYA field ini yang keluar."""
    return {
        "id": record.id,
        "nama_peminjam": record.permintaan.anggota.nama,
        "total_alat": sum(a.jumlah for a in record.permintaan.daftar_alat),
        "status": record.status,
    }


class App:
    """Pengganti FastAPI app + TestClient seperlunya."""

    def __init__(self):
        self.db = {}
        self._next_id = 1

    def post_pinjam(self, payload):
        try:
            permintaan = validasi_permintaan(payload)
        except ValidationError as e:
            return 422, {"detail": e.errors}  # FastAPI: 422 untuk validasi
        record = PinjamRecord(id=self._next_id, permintaan=permintaan)
        self.db[record.id] = record
        self._next_id += 1
        return 201, pinjam_out(record)

    def get_pinjam(self, pinjam_id):
        record = self.db.get(pinjam_id)
        if record is None:
            return 404, {"detail": "permintaan pinjam tidak ditemukan"}
        return 200, pinjam_out(record)


def main():
    app = App()

    # 1. Valid: 2 alat -> 201, total_alat = 2+1 = 3, tanpa catatan_admin.
    status, body = app.post_pinjam({
        "anggota": {"nama": "Sari", "jurusan": "informatika"},
        "daftar_alat": [
            {"nama_alat": "osiloskop", "jumlah": 2, "durasi_hari": 7},
            {"nama_alat": "multimeter", "jumlah": 1, "durasi_hari": 3},
        ],
    })
    assert status == 201, body
    assert body == {"id": 1, "nama_peminjam": "Sari", "total_alat": 3,
                    "status": "diterima"}, body
    assert "catatan_admin" not in body
    print(f"PASS  POST /pinjam valid 2 alat -> 201 {body} (catatan_admin tidak bocor)")

    # 2. GET yang ada -> 200, tetap tersaring.
    status, body = app.get_pinjam(1)
    assert status == 200 and "catatan_admin" not in body
    print(f"PASS  GET /pinjam/1 -> 200 {body}")

    # 3. Daftar alat kosong -> 422, loc menunjuk daftar_alat.
    status, body = app.post_pinjam({
        "anggota": {"nama": "Sari", "jurusan": "informatika"},
        "daftar_alat": [],
    })
    assert status == 422
    locs = [e["loc"] for e in body["detail"]]
    assert ("daftar_alat",) in locs, locs
    print(f"PASS  daftar_alat kosong -> 422 loc={locs}")

    # 4. jumlah=6 (di atas maks 5) -> 422, loc menunjuk alat ke-0 jumlah.
    status, body = app.post_pinjam({
        "anggota": {"nama": "Sari", "jurusan": "informatika"},
        "daftar_alat": [{"nama_alat": "osiloskop", "jumlah": 6, "durasi_hari": 7}],
    })
    assert status == 422
    locs = [e["loc"] for e in body["detail"]]
    assert ("daftar_alat", 0, "jumlah") in locs, locs
    print(f"PASS  jumlah=6 -> 422 loc={locs}")

    # 5. nama terlalu pendek + jurusan di luar Literal -> 422 dua loc sekaligus.
    status, body = app.post_pinjam({
        "anggota": {"nama": "Sa", "jurusan": "hukum"},
        "daftar_alat": [{"nama_alat": "kabel", "jumlah": 1, "durasi_hari": 1}],
    })
    assert status == 422
    locs = [e["loc"] for e in body["detail"]]
    assert ("anggota", "nama") in locs and ("anggota", "jurusan") in locs, locs
    print(f"PASS  nama<3 + jurusan invalid -> 422 loc={locs}")

    # 6. GET id tidak ada -> 404.
    status, body = app.get_pinjam(999)
    assert status == 404
    print(f"PASS  GET /pinjam/999 -> 404 {body}")

    print(
        "\nPenjelasan: error VALIDASI (422) ditangani framework/model sebelum "
        "handler jalan - bentuk data salah (tipe, rentang, Literal, daftar "
        "kosong) dan loc menunjukkan persis field mana yang salah, jadi "
        "handler tidak perlu menulis cek-cek itu sendiri. Error LOGIKA "
        "sendiri (mis. 404 id tidak ada, atau nanti 409 alat sedang habis) "
        "adalah keputusan bisnis di dalam handler setelah data terbukti "
        "berbentuk benar. Memisahkan keduanya membuat handler bersih dan "
        "klien bisa membedakan 'permintaanmu malformed' dari 'permintaanmu "
        "valid tapi tidak bisa dipenuhi'."
    )
    print("\n503 OK (pengganti stdlib, FastAPI tidak tersedia): semua assert lulus.")


if __name__ == "__main__":
    main()
