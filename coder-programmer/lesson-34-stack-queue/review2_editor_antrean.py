"""L34 Review 2 — "Editor Mini dengan Undo/Redo dan Antrean Cetak".
1) Editor: stack undo 5 kata, undo 2x (pindah ke stack redo), redo 1x.
2) Antrean cetak: queue 4 dokumen, layani 2, tambah 1 dokumen baru.
3) Pop/dequeue pada struktur kosong -> pesan ramah, tanpa crash.
"""
from collections import deque

# --- 1) Editor mini: undo + redo ---
undo_stack = []
redo_stack = []

def ketik(kata):
    undo_stack.append(kata)
    redo_stack.clear()  # aksi baru membatalkan redo yang tertunda
    print(f"ketik {kata!r} -> teks: {' '.join(undo_stack)}")

def undo():
    if not undo_stack:
        print("Stack kosong, tidak ada yang bisa di-undo")
        return
    kata = undo_stack.pop()
    redo_stack.append(kata)
    print(f"undo {kata!r} -> teks: {' '.join(undo_stack) or '(kosong)'} | redo: {redo_stack}")

def redo():
    if not redo_stack:
        print("Stack redo kosong, tidak ada yang bisa di-redo")
        return
    kata = redo_stack.pop()
    undo_stack.append(kata)
    print(f"redo {kata!r} -> teks: {' '.join(undo_stack)} | redo: {redo_stack}")

for kata in ["Saya", "belajar", "struktur", "data", "hari ini"]:
    ketik(kata)
undo()
undo()
redo()
assert undo_stack == ["Saya", "belajar", "struktur", "data"], undo_stack
assert redo_stack == ["hari ini"], redo_stack
print("Teks akhir:", " ".join(undo_stack))

# --- 2) Antrean cetak ---
cetak = deque(["Laporan.pdf", "Tugas.docx", "Foto.png", "Faktur.pdf"])
print("\nAntrean cetak awal:", list(cetak))
for _ in range(2):
    print("Mencetak:", cetak.popleft())
cetak.append("Presentasi.pptx")
print("Setelah tambah Presentasi.pptx, masih menunggu:", list(cetak))
assert list(cetak) == ["Foto.png", "Faktur.pdf", "Presentasi.pptx"]
# Dokumen baru tidak boleh dicetak duluan karena queue FIFO: yang datang
# terakhir antre di belakang; mencetaknya duluan akan melanggar keadilan antrean.
print("Alasan: queue FIFO — dokumen baru antre di belakang, bukan menyalip.")

# --- 3) Kasus kosong: pesan ramah, tanpa crash ---
kosong_stack = []
kosong_queue = deque()
if not kosong_stack:
    print("\nStack kosong, tidak ada yang bisa di-undo")
if not kosong_queue:
    print("Queue kosong, tidak ada dokumen untuk dicetak")
try:
    kosong_stack.pop()
except IndexError:
    print("pop() pada stack kosong ditangkap -> pesan ramah, program tidak crash")
try:
    kosong_queue.popleft()
except IndexError:
    print("popleft() pada queue kosong ditangkap -> pesan ramah, program tidak crash")

print("\nL34 Review 2 OK")
print("KESIMPULAN: pilih stack saat urutan TERBALIK yang penting (undo/redo, "
      "riwayat) karena yang terakhir masuk harus keluar pertama; pilih queue saat "
      "urutan KEDATANGAN yang penting (antrean cetak/kasir) karena yang datang "
      "duluan harus dilayani duluan — keduanya terbukti dari simulasi di atas.")
