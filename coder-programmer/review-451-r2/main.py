# 451 React State dan Hooks (review ronde 2) - MODEL Python dari logika komponen
# Pengelola Tugas Belajar (React tidak dijalankan di VM ini; dinyatakan apa adanya).
# State: daftar tugas + filter. Turunan (daftar terfilter, sisa, persen) TIDAK
# disimpan sebagai state, dihitung saat "render". Semua update immutable.
class PengelolaTugas:
    def __init__(self):
        self.tugas = []        # state: [{id, judul, selesai}]
        self.filter = "semua"  # state terpisah
        self._next = 1
    def tambah(self, judul):
        if not judul.strip(): return  # abaikan kosong
        baru = {"id": self._next, "judul": judul.strip(), "selesai": False}
        self._next += 1
        self.tugas = [*self.tugas, baru]  # functional+immutable: array baru
    def toggle(self, tid):
        self.tugas = [{**t, "selesai": not t["selesai"]} if t["id"] == tid else t
                      for t in self.tugas]  # map + spread, objek lama tak diubah
    def hapus(self, tid):
        self.tugas = [t for t in self.tugas if t["id"] != tid]  # filter
    def render(self):  # nilai turunan dihitung di sini, bukan state
        tampil = [t for t in self.tugas if self.filter == "semua"
                  or (self.filter == "selesai") == t["selesai"]]
        sisa = sum(1 for t in self.tugas if not t["selesai"])
        persen = round(100 * (len(self.tugas) - sisa) / len(self.tugas)) if self.tugas else 0
        return tampil, sisa, persen

app = PengelolaTugas()
for j in ("Belajar hooks", "Latihan routing", "Review Big-O", "   "):
    app.tambah(j)
assert len(app.tugas) == 3  # judul kosong diabaikan
lama = app.tugas
app.toggle(1); app.toggle(2)
assert lama[0]["selesai"] is False  # array/objek lama tidak termutasi
for f, harap_judul, harap_sisa, harap_persen in [
        ("semua", 3, 1, 67), ("belum", 1, 1, 67), ("selesai", 2, 1, 67)]:
    app.filter = f
    tampil, sisa, persen = app.render()
    print(f"filter={f:8} tampil={[t['judul'] for t in tampil]} sisa={sisa} persen={persen}%")
    assert len(tampil) == harap_judul and sisa == harap_sisa and persen == harap_persen
app.hapus(3); app.filter = "semua"
tampil, sisa, persen = app.render()
assert len(tampil) == 2 and sisa == 0 and persen == 100
print("setelah hapus tugas belum:", [t["judul"] for t in tampil], f"sisa={sisa} persen={persen}%")
print("451 r2 PASS: immutable update, turunan konsisten di semua filter, kosong diabaikan")
