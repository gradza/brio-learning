"""L34 Review 3 — "Kafe: Antrean Pesanan + Riwayat Koreksi" (stack + queue).
Queue 6 pesanan, layani 2 -> berikutnya Roti, menunggu [Roti, Nasi, Jus, Kue].
Stack 4 koreksi, undo 2 -> tersisa [tambah gula, tanpa es], terakhir berlaku 'tanpa es'.
Kasus kosong: layani setelah queue dikosongkan -> 'Antrean kosong'; undo saat
stack kosong -> 'Tidak ada yang bisa dibatalkan'. Semua tanpa error.
Kuis Review 3: Back browser = Stack (halaman terakhir dikunjungi keluar dulu),
antrean unduhan = Queue (file pertama masuk diproses dulu) (jawaban benar).
"""
from collections import deque

# --- (1) Queue pesanan ---
antrean = deque(["Kopi", "Teh", "Roti", "Nasi", "Jus", "Kue"])
print("Antrean awal:", list(antrean))
dilayani = [antrean.popleft(), antrean.popleft()]
print("Dilayani:", dilayani)
print("Pesanan berikutnya:", antrean[0])
print("Masih menunggu:", list(antrean))
assert dilayani == ["Kopi", "Teh"]
assert antrean[0] == "Roti"
assert list(antrean) == ["Roti", "Nasi", "Jus", "Kue"]

# --- (2) Stack koreksi ---
koreksi = []
for k in ["tambah gula", "tanpa es", "porsi besar", "bungkus"]:
    koreksi.append(k)
print("\nKoreksi dicatat:", koreksi)
dibatalkan = [koreksi.pop(), koreksi.pop()]
print("Dibatalkan (undo):", dibatalkan)
print("Koreksi tersisa:", koreksi)
print("Koreksi terakhir yang masih berlaku:", koreksi[-1])
assert dibatalkan == ["bungkus", "porsi besar"]
assert koreksi == ["tambah gula", "tanpa es"]
assert koreksi[-1] == "tanpa es"

# --- (3) Kasus kosong: pesan ramah, tanpa error ---
print("\nMengosongkan antrean...")
while antrean:
    print("Dilayani:", antrean.popleft())
if not antrean:
    print("Antrean kosong")
while koreksi:
    koreksi.pop()
if not koreksi:
    print("Tidak ada yang bisa dibatalkan")
# Bukti: pop/popleft pada struktur kosong ditangkap, bukan crash
try:
    antrean.popleft()
except IndexError:
    print("popleft() pada queue kosong -> 'Antrean kosong' (ditangkap, tanpa error)")
try:
    koreksi.pop()
except IndexError:
    print("pop() pada stack kosong -> 'Tidak ada yang bisa dibatalkan' (ditangkap, tanpa error)")

print("\nL34 Review 3 OK")
