# Simulasi 4 mode + timeout (Flutter absen): keadaan tidak tertukar.
import asyncio
from dataclasses import dataclass
@dataclass
class Buku:
    judul: str; penulis: str; rating: float | None
    @classmethod
    def from_json(cls, m): return cls(m["judul"], m["penulis"], m.get("rating"))

async def service(mode):
    if mode == "lambat": await asyncio.sleep(0.6)
    elif mode == "normal": await asyncio.sleep(0.05)
    if mode == "error": raise Exception("Server bermasalah")
    if mode == "kosong": return []
    return [Buku.from_json({"judul": f"B{i}", "penulis": "P", "rating": None if i == 1 else 4.5})
            for i in range(3)]

async def tampil(mode):
    try:
        buku = await asyncio.wait_for(service(mode), timeout=0.3)
    except asyncio.TimeoutError:
        return "Koneksi terlalu lama, periksa jaringanmu"
    except Exception as e:
        return f"ERROR {e} + Coba Lagi"
    if not buku: return "Belum ada buku tersedia + Muat Ulang"
    return [(b.judul, b.penulis, b.rating if b.rating is not None else "-") for b in buku]

async def main():
    assert len(await tampil("normal")) == 3
    assert (await tampil("normal"))[1][2] == "-"
    assert "Belum ada" in await tampil("kosong")
    assert "Server bermasalah" in await tampil("error")
    assert "Koneksi terlalu lama" in await tampil("lambat")
    print("553-r3 PASS 4 mode + timeout terpisah")
asyncio.run(main())
