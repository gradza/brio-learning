"""Review 519 ronde 2 — FastAPI validasi: API peminjaman buku.

CATATAN JUJUR: fastapi TIDAK tersedia di lingkungan ini
(ModuleNotFoundError saat dicek 27 Des 2026), jadi uvicorn/TestClient
TIDAK dijalankan. Sebagai substitusi, validasi setara diimplementasikan
dengan stdlib (dataclass + handler manual) yang mengembalikan struktur
error 422 yang sama seperti FastAPI/Pydantic: {"detail": [{loc, msg, type}]}.
Semantik modelnya meniru:
  class PinjamanBaru(BaseModel): nama_peminjam: str = Field(min_length=3) ...
  class PinjamanPublik(BaseModel): kode_pinjaman, nama_peminjam, ...
  @app.post("/pinjaman", status_code=201, response_model=PinjamanPublik)
"""
import json
from dataclasses import asdict, dataclass


@dataclass
class PinjamanBaru:
    nama_peminjam: str          # min_length=3
    judul_buku: str             # min_length=1
    jumlah_hari: int            # 1..30
    catatan_internal: str = ""  # opsional, TIDAK pernah keluar ke publik


@dataclass
class PinjamanPublik:
    kode_pinjaman: str
    nama_peminjam: str
    judul_buku: str
    jumlah_hari: int
    status: str


def _err(loc, msg, type_):
    return {"loc": ["body", loc], "msg": msg, "type": type_}


def validasi(payload):
    """Setara validasi Pydantic untuk PinjamanBaru.
    Mengembalikan (PinjamanBaru, []) atau (None, [error, ...])."""
    if not isinstance(payload, dict):
        return None, [{"loc": ["body"], "msg": "Input should be a valid dictionary",
                       "type": "dict_type"}]
    errors = []

    nama = payload.get("nama_peminjam")
    if "nama_peminjam" not in payload:
        errors.append(_err("nama_peminjam", "Field required", "missing"))
    elif not isinstance(nama, str):
        errors.append(_err("nama_peminjam", "Input should be a valid string",
                           "string_type"))
    elif len(nama) < 3:
        errors.append(_err("nama_peminjam",
                           "String should have at least 3 characters",
                           "string_too_short"))

    judul = payload.get("judul_buku")
    if "judul_buku" not in payload:
        errors.append(_err("judul_buku", "Field required", "missing"))
    elif not isinstance(judul, str):
        errors.append(_err("judul_buku", "Input should be a valid string",
                           "string_type"))
    elif len(judul) < 1:
        errors.append(_err("judul_buku",
                           "String should have at least 1 character",
                           "string_too_short"))

    hari = payload.get("jumlah_hari")
    if "jumlah_hari" not in payload:
        errors.append(_err("jumlah_hari", "Field required", "missing"))
    elif isinstance(hari, bool) or not isinstance(hari, int):
        errors.append(_err("jumlah_hari",
                           "Input should be a valid integer, unable to parse "
                           "string as an integer", "int_parsing"))
    elif hari < 1:
        errors.append(_err("jumlah_hari",
                           "Input should be greater than or equal to 1",
                           "greater_than_equal"))
    elif hari > 30:
        errors.append(_err("jumlah_hari",
                           "Input should be less than or equal to 30",
                           "less_than_equal"))

    catatan = payload.get("catatan_internal", "")
    if not isinstance(catatan, str):
        errors.append(_err("catatan_internal", "Input should be a valid string",
                           "string_type"))

    if errors:
        return None, errors
    return PinjamanBaru(nama, judul, hari, catatan), []


def kode_dari(nama_peminjam, jumlah_hari):
    """Kode pinjaman dari inisial nama + jumlah hari, mis. 'Andi Pratama', 7
    -> 'AP-7'."""
    inisial = "".join(kata[0].upper() for kata in nama_peminjam.split()[:3])
    return f"{inisial}-{jumlah_hari}"


def post_pinjaman(payload):
    """Setara POST /pinjaman status_code=201 response_model=PinjamanPublik:
    hanya field PinjamanPublik yang dikembalikan."""
    pinjaman, errors = validasi(payload)
    if errors:
        return 422, {"detail": errors}
    publik = PinjamanPublik(
        kode_pinjaman=kode_dari(pinjaman.nama_peminjam, pinjaman.jumlah_hari),
        nama_peminjam=pinjaman.nama_peminjam,
        judul_buku=pinjaman.judul_buku,
        jumlah_hari=pinjaman.jumlah_hari,
        status="diterima",
    )
    return 201, asdict(publik)


def main():
    # Kasus 1: valid -> 201, response publik TANPA catatan_internal.
    status, body = post_pinjaman({
        "nama_peminjam": "Andi Pratama",
        "judul_buku": "Clean Code",
        "jumlah_hari": 7,
        "catatan_internal": "peminjam sering telat, awasi",
    })
    print(f"valid      -> {status} {json.dumps(body, ensure_ascii=False)}")
    assert status == 201
    assert body == {
        "kode_pinjaman": "AP-7",
        "nama_peminjam": "Andi Pratama",
        "judul_buku": "Clean Code",
        "jumlah_hari": 7,
        "status": "diterima",
    }
    assert "catatan_internal" not in body

    # Kasus 2: jumlah_hari=31 -> 422 dengan loc/msg/type.
    status, body = post_pinjaman({
        "nama_peminjam": "Andi Pratama",
        "judul_buku": "Clean Code",
        "jumlah_hari": 31,
    })
    print(f"hari=31    -> {status} {json.dumps(body, ensure_ascii=False)}")
    assert status == 422
    (e,) = body["detail"]
    assert e["loc"] == ["body", "jumlah_hari"]
    assert e["type"] == "less_than_equal"
    assert "30" in e["msg"]

    # Kasus 3: nama 2 karakter -> 422 string_too_short.
    status, body = post_pinjaman({
        "nama_peminjam": "Al",
        "judul_buku": "Clean Code",
        "jumlah_hari": 7,
    })
    print(f"nama='Al'  -> {status} {json.dumps(body, ensure_ascii=False)}")
    assert status == 422
    (e,) = body["detail"]
    assert e["loc"] == ["body", "nama_peminjam"]
    assert e["type"] == "string_too_short"
    assert "at least 3" in e["msg"]

    print("PASS review-519: valid 201 tanpa catatan_internal, "
          "hari=31 -> 422, nama 2 char -> 422 (substitusi stdlib, "
          "fastapi tidak tersedia)")


if __name__ == "__main__":
    main()
