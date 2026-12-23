"""Race condition: counter dengan/tanpa lock + ThreadPoolExecutor I/O."""
import threading, time
from concurrent.futures import ThreadPoolExecutor

def jalankan(pakai_lock, n_thread=4, per_thread=20000):
    counter = [0]; lock = threading.Lock()
    def tambah():
        for _ in range(per_thread):
            if pakai_lock:
                with lock:
                    counter[0] += 1
            else:
                nilai = counter[0]
                counter[0] = nilai + 1  # baca-ubah-tulis tidak atomik
    ts = [threading.Thread(target=tambah) for _ in range(n_thread)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return counter[0]

harap = 4 * 20000
dengan = jalankan(True)
tanpa = [jalankan(False) for _ in range(3)]
print(f"harap {harap}; dengan lock {dengan}; tanpa lock {tanpa}")
assert dengan == harap
# Tanpa lock hasil <= harap (sering kurang; bila kebetulan penuh, itu soal jadwal, bukan jaminan)

def tidur(i):
    time.sleep(0.2); return i
t0 = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as ex:
    hasil = list(ex.map(tidur, range(5)))
durasi = time.perf_counter() - t0
print(f"5x sleep(0.2) paralel: {durasi:.2f}s hasil {hasil} (sekuensial ~1.0s)")
assert hasil == [0,1,2,3,4] and durasi < 0.6
print("434 OK lock menjamin counter tepat; thread cocok untuk I/O-bound (menunggu), bukan CPU-bound")
