
"""482 r3: flash sale stok 25, 60 pembeli, pool 8, Semaphore(3), Lock."""
import random, threading, time
from concurrent.futures import ThreadPoolExecutor

def jalankan(aman, stok_awal=25, pembeli=60, seed=7):
    rng = random.Random(seed)
    stok = [stok_awal]; berhasil = [0]; aktif = [0]; aktif_max = [0]
    sem = threading.Semaphore(3); lock = threading.Lock()
    def beli(_id):
        with sem:  # maks 3 akses gudang bersamaan
            with lock:
                aktif[0] += 1; aktif_max[0] = max(aktif_max[0], aktif[0])
            try:
                time.sleep(rng.uniform(0.01, 0.05) if aman else rng.uniform(0.01, 0.012))  # I/O gudang
                if aman:
                    with lock:  # cek+kurangi+catat satu kesatuan tak tersela
                        if stok[0] > 0:
                            stok[0] -= 1; berhasil[0] += 1; return True
                        return False
                # Versi rentan: cek dan kurangi terpisah; thread lain dapat
                # menyela di antaranya, keduanya lolos cek stok yang sama.
                if stok[0] > 0:
                    time.sleep(0.03)  # jendela race: cek selesai, kurangi belum
                    stok[0] -= 1; berhasil[0] += 1; return True
                return False
            finally:
                with lock: aktif[0] -= 1
    with ThreadPoolExecutor(max_workers=8) as ex:
        hasil = list(ex.map(beli, range(pembeli)))
    return sum(hasil), pembeli - sum(hasil), stok[0], aktif_max[0]

for i in range(3):
    b, d, s, am = jalankan(False, seed=i)
    print(f"rentan run{i+1}: berhasil={b} ditolak={d} stok={s} aktif_max={am} oversell={b>25 or s<0}")
for i in range(5):
    b, d, s, am = jalankan(True, seed=100+i)
    print(f"aman run{i+1}: berhasil={b} ditolak={d} stok={s} aktif_max={am}")
    assert b == 25 and d == 35 and s == 0 and b + s == 25 and am <= 3
# Kasus tepi bonus
assert jalankan(True, stok_awal=0, pembeli=1)[:3] == (0, 1, 0)
assert jalankan(True, stok_awal=1, pembeli=1)[:3] == (1, 0, 0)
print("kasus tepi stok 0/pembeli 1 dan stok 1/pembeli 1 benar")
print("482 r3 OK")
