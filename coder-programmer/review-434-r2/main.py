# 434 - Flash sale threading: stok terbatas, pembeli bersamaan (review ronde 2)
# Penjelasan perbandingan: versi benar menaruh sleep (simulasi kerja lambat, mis. I/O)
# DI LUAR lock, sehingga 10 worker bisa "bekerja" paralel dan lock hanya dipegang
# sesaat untuk cek+kurang stok secara atomik. Varian buruk menaruh sleep DI DALAM lock,
# sehingga seluruh antrean pembeli terserialisasi satu per satu walau pool punya
# 10 thread. Karena itu waktu varian sleep-di-dalam-lock jauh lebih besar, kira-kira
# sebesar jumlah semua sleep, sedangkan versi benar kira-kira jumlah sleep dibagi
# jumlah worker. Lock tetap wajib di kedua versi untuk mencegah race pada stok.
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor

STOK_AWAL, JUMLAH_PEMBELI, WORKER = 20, 50, 10
# Delay ditentukan di muka dengan seed agar kedua varian adil & hasil stok deterministik.
_rng = random.Random(42)
DELAY = [_rng.uniform(0.01, 0.05) for _ in range(JUMLAH_PEMBELI)]
assert all(0.01 <= d <= 0.05 for d in DELAY)

def jalankan_flash_sale(sleep_di_dalam_lock):
    stok = STOK_AWAL
    lock = threading.Lock()
    sukses, gagal = [], []

    def beli(i):
        nonlocal stok
        nama = f"Pembeli-{i + 1:02d}"
        if sleep_di_dalam_lock:
            with lock:                      # BURUK: sleep sambil memegang lock
                time.sleep(DELAY[i])
                if stok > 0:
                    stok -= 1
                    sukses.append(nama)
                else:
                    gagal.append(nama)
        else:
            time.sleep(DELAY[i])            # BENAR: kerja lambat di luar lock
            with lock:                      # cek + kurang atomik di dalam lock
                if stok > 0:
                    stok -= 1
                    sukses.append(nama)
                else:
                    gagal.append(nama)

    mulai = time.perf_counter()
    with ThreadPoolExecutor(max_workers=WORKER) as pool:
        list(pool.map(beli, range(JUMLAH_PEMBELI)))
    durasi = time.perf_counter() - mulai
    return stok, sukses, gagal, durasi

stok, sukses, gagal, t_benar = jalankan_flash_sale(sleep_di_dalam_lock=False)
print(f"Versi benar (sleep di luar lock): stok akhir={stok}, sukses={len(sukses)}, "
      f"gagal={len(gagal)}, waktu={t_benar:.3f} dtk")
assert stok == 0
assert len(sukses) == 20 and len(gagal) == 30
assert len(set(sukses)) == 20                      # nama pemenang unik, tidak ada dobel
assert not set(sukses) & set(gagal)

stok2, sukses2, gagal2, t_buruk = jalankan_flash_sale(sleep_di_dalam_lock=True)
print(f"Varian buruk (sleep di dalam lock): stok akhir={stok2}, sukses={len(sukses2)}, "
      f"gagal={len(gagal2)}, waktu={t_buruk:.3f} dtk")
assert stok2 == 0 and len(sukses2) == 20 and len(gagal2) == 30
assert len(set(sukses2)) == 20
# Assert timing longgar agar tidak flaky: sleep-di-dalam-lock jelas lebih lambat.
# Secara teori t_buruk ~= jumlah semua delay (~1,5 dtk), t_benar ~= total/10 worker.
print(f"Perbandingan: {t_buruk:.3f} dtk vs {t_benar:.3f} dtk "
      f"(rasio {t_buruk / t_benar:.1f}x lebih lambat)")
assert t_buruk > t_benar * 2
assert t_buruk > t_benar + 0.3
print("434 OK: semua assert lulus.")
