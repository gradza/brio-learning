"""L33/L34 — Stack dan Queue (Fondasi & Algoritma).
Latihan Space L34: (1) fitur undo sederhana dengan stack untuk 3 aksi mengetik;
(2) antrean kasir dengan queue untuk 5 pelanggan.
Stack = LIFO (push/pop), contoh: undo, riwayat browser, call stack.
Queue = FIFO (enqueue/dequeue), contoh: antrean kasir, antrean print, job server.
Di Python: list cocok untuk stack; collections.deque efisien untuk queue.
"""
from collections import deque

# --- 1) Undo dengan stack ---
riwayat = []  # stack aksi mengetik

def ketik(teks):
    riwayat.append(teks)
    print(f"ketik: {teks!r}  -> dokumen: {' '.join(riwayat)}")

def undo():
    aksi = riwayat.pop()
    print(f"undo: {aksi!r} dibatalkan -> dokumen: {' '.join(riwayat) or '(kosong)'}")
    return aksi

ketik("Halo")
ketik("dunia")
ketik("!")
undo()
undo()
undo()
assert riwayat == [], f"stack harus kosong, isi: {riwayat}"

# --- 2) Antrean kasir dengan queue ---
antrean = deque(["Ani", "Budi", "Citra", "Dedi", "Eka"])
print("\nAntrean awal:", list(antrean))
dilayani = []
while antrean:
    orang = antrean.popleft()
    dilayani.append(orang)
    print(f"Melayani {orang}; masih menunggu: {list(antrean) or 'tidak ada'}")

assert dilayani[0] == "Ani" and dilayani[-1] == "Eka"
assert list(antrean) == []
print("\nUrutan dilayani:", dilayani)
print("L34 OK: undo stack 3 aksi + antrean 5 pelanggan selesai")
