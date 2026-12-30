# Simulasi jujur logika Flutter FutureBuilder (Dart/Flutter tidak ada di VM):
# Future dibuat sekali di initState, state loading/error/empty/data terpisah,
# pencarian lokal tidak memicu request ulang.
import asyncio
from dataclasses import dataclass
from enum import Enum

@dataclass
class Book:
    judul: str; penulis: str; tahun: int

class MockMode(Enum):
    SUCCESS = "success"; EMPTY = "empty"; ERROR = "error"

class BookService:
    def __init__(self, mode): self.mode = mode; self.calls = 0
    async def fetch_books(self):
        self.calls += 1
        await asyncio.sleep(0.01)  # latihan 1,5 dtk dipersingkat
        if self.mode is MockMode.ERROR: raise Exception("jaringan gagal")
        if self.mode is MockMode.EMPTY: return []
        return [Book(f"Buku {i}", f"Penulis {i % 3}", 2000 + i) for i in range(6)]

class KatalogPage:
    """State dibuat di initState; rebuild tidak membuat Future baru."""
    def __init__(self, service):
        self.service = service; self.future = None; self.query = ""
    def init_state(self): self.future = asyncio.ensure_future(self.service.fetch_books())
    async def render(self):
        if not self.future.done(): return "Memuat katalog..."
        try: books = self.future.result()
        except Exception: return "ERROR: pesan ramah + tombol Coba Lagi"
        if not books: return "Belum ada buku"  # tanpa tombol coba lagi
        hasil = [b for b in books if self.query.lower() in b.judul.lower()
                 or self.query.lower() in b.penulis.lower()]
        if not hasil: return "Tidak ada buku yang cocok + Reset Pencarian"
        return [b.judul for b in hasil]
    def retry(self):
        if self.future and not self.future.done(): return False  # anti dobel tekan
        self.future = asyncio.ensure_future(self.service.fetch_books()); return True

async def main():
    svc = BookService(MockMode.SUCCESS); page = KatalogPage(svc); page.init_state()
    assert await page.render() == "Memuat katalog..."
    await page.future
    assert len(await page.render()) == 6
    page.query = "penulis 1"; assert len(await page.render()) == 2
    page.query = "zzz"; assert "Tidak ada buku yang cocok" in await page.render()
    assert svc.calls == 1, "pencarian lokal tidak boleh request ulang"
    page2 = KatalogPage(BookService(MockMode.EMPTY)); page2.init_state(); await page2.future
    assert await page2.render() == "Belum ada buku"
    page3 = KatalogPage(BookService(MockMode.ERROR)); page3.init_state()
    try: await page3.future
    except Exception: pass
    assert "Coba Lagi" in await page3.render()
    print("553-r2 PASS calls=", svc.calls)

asyncio.run(main())
