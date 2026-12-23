"""482 r2: penjualan tiket, Semaphore(4), versi tanpa Lock vs Lock."""
import random, threading, time

def jalankan(pakai_lock, seed):
    rng = random.Random(seed)
    stok = [50]; terjual = [0]; aktif = [0]; aktif_max = [0]
    sem = threading.Semaphore(4)
    lock = threading.Lock(); lock_aktif = threading.Lock()
    def beli():
        for _ in range(10):
            time.sleep(rng.uniform(0.001, 0.01))  # jeda DI LUAR lock/semaphore transaksi
            with sem:
                with lock_aktif:
                    aktif[0] += 1; aktif_max[0] = max(aktif_max[0], aktif[0])
                try:
                    time.sleep(0.002)  # kerja transaksi di dalam semaphore, DI LUAR lock
                    if pakai_lock:
                        with lock:  # critical section sekecil mungkin: cek+kurangi saja
                            if stok[0] > 0:
                                stok[0] -= 1; terjual[0] += 1
                    else:
                        if stok[0] > 0:
                            # jeda kecil memperlebar jendela race agar teramati;
                            # ini simulasi penjadwalan, bukan bagian transaksi nyata
                            time.sleep(0.01)
                            stok[0] -= 1; terjual[0] += 1
                finally:
                    with lock_aktif:
                        aktif[0] -= 1
    threads = [threading.Thread(target=beli) for _ in range(12)]
    for t in threads: t.start()
    for t in threads: t.join()
    return stok[0], terjual[0], aktif_max[0]

stok, terjual, amax = jalankan(False, 1)
print(f"tanpa Lock: stok_akhir={stok} terjual={terjual} aktif_max={amax} "
      f"oversell={terjual>50 or stok<0}")
for i in range(5):
    stok, terjual, amax = jalankan(True, 100+i)
    print(f"Lock run{i+1}: stok_akhir={stok} terjual={terjual} aktif_max={amax}")
    assert stok >= 0 and terjual + stok == 50 and terjual <= 50 and amax <= 4
# Kesimpulan: GIL hanya menjamin satu bytecode berjalan pada satu waktu,
# bukan rangkaian baca-cek-tulis sebagai satu operasi atomik; thread dapat
# berganti di antara cek dan kurangi. Critical section harus sekecil mungkin
# agar thread lain tidak menunggu pekerjaan lambat (sleep/jaringan) di dalam Lock.
print("482 r2 OK")
