# 451 React State dan Hooks (review ronde 3) - MODEL Python PapanTugasMini
# (React tidak dijalankan di VM ini; dinyatakan apa adanya). State hanya daftar
# tugas + filter; turunan dihitung saat render, urutan dari salinan array.
class PapanTugasMini:
    def __init__(self):
        self.tugas = [
            {"id": 1, "judul": "Belajar hooks", "selesai": True, "prioritas": 3},
            {"id": 2, "judul": "Latihan routing", "selesai": False, "prioritas": 2},
            {"id": 3, "judul": "Review Big-O", "selesai": False, "prioritas": 3},
            {"id": 4, "judul": "Baca docs", "selesai": True, "prioritas": 1},
        ]
        self.filter = "semua"; self._next = 5
    # functional update dimodelkan: fungsi menerima prev, mengembalikan array baru
    def _update(self, fn): self.tugas = fn(self.tugas)
    def tambah(self, judul):
        if not judul.strip(): return
        baru = {"id": self._next, "judul": judul.strip(), "selesai": False, "prioritas": 2}
        self._next += 1
        self._update(lambda prev: [*prev, baru])
    def toggle(self, tid):
        self._update(lambda prev: [{**t, "selesai": not t["selesai"]} if t["id"] == tid else t for t in prev])
    def hapus(self, tid):
        self._update(lambda prev: [t for t in prev if t["id"] != tid])
    def naik_prioritas(self, tid):
        self._update(lambda prev: [{**t, "prioritas": min(3, t["prioritas"] + 1)} if t["id"] == tid else t for t in prev])
    def render(self):
        tampil = [t for t in self.tugas if self.filter == "semua"
                  or (self.filter == "selesai") == t["selesai"]]
        tampil = sorted(tampil, key=lambda t: -t["prioritas"])  # salinan, state tak termutasi
        selesai = sum(1 for t in self.tugas if t["selesai"])
        persen = round(100 * selesai / len(self.tugas)) if self.tugas else 0
        pesan = f"{selesai}/{len(self.tugas)} selesai ({persen}%)"
        return tampil, selesai, persen, pesan

app = PapanTugasMini()
urutan_asli = [t["id"] for t in app.tugas]
tampil, s, p, pesan = app.render()
print("semua urut prioritas:", [(t["judul"], t["prioritas"]) for t in tampil], pesan)
assert [t["prioritas"] for t in tampil] == sorted([t["prioritas"] for t in tampil], reverse=True)
assert [t["id"] for t in app.tugas] == urutan_asli  # sort tidak memutasi state

app.filter = "selesai"; app.tambah("Tugas baru saat filter Selesai"); app.tambah("  ")
tampil, s, p, pesan = app.render()
print("filter selesai setelah tambah:", [t["judul"] for t in tampil], pesan)
assert all(t["selesai"] for t in tampil) and len(app.tugas) == 5  # baru belum selesai, tak tampil
app.toggle(2); app.toggle(1)  # bergantian
for _ in range(5): app.naik_prioritas(4)  # berulang, mentok 3
assert next(t for t in app.tugas if t["id"] == 4)["prioritas"] == 3
app.hapus(3); app.filter = "semua"
tampil, s, p, pesan = app.render()
print("akhir:", [(t["judul"], t["selesai"], t["prioritas"]) for t in tampil], pesan)
assert s == sum(1 for t in app.tugas if t["selesai"]) and p == round(100 * s / len(app.tugas))
print("451 r3 PASS: functional+immutable, turunan konsisten, prioritas mentok 3, sort salinan")
