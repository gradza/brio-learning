# Review 434 r3 - Proses 30 pesanan paralel dengan lock sesingkat mungkin.
# Prinsip lock: pekerjaan lambat (sleep = simulasi I/O) dilakukan DI LUAR lock;
# lock hanya melindungi mutasi state bersama (dict total + counter) yang
# berlangsung mikrodetik. Memegang lock selama sleep akan menserialkan semua
# thread dan menghapus manfaat paralelisme.
import threading
import time
from concurrent.futures import ThreadPoolExecutor

KATEGORI = ["elektronik", "buku", "pakaian"]
PESANAN = [(i, KATEGORI[(i - 1) % 3], i * 10000) for i in range(1, 31)]
ESTIMASI_SERIAL = sum(0.05 + (i % 3) * 0.05 for i in range(1, 31))


def hitungan_serial():
    total = {k: 0 for k in KATEGORI}
    for _, kategori, nominal in PESANAN:
        total[kategori] += nominal
    return total


def jalankan_sekali():
    total_per_kategori = {k: 0 for k in KATEGORI}
    counter = {"selesai": 0}
    lock = threading.Lock()

    def proses(pesanan):
        pid, kategori, nominal = pesanan
        time.sleep(0.05 + (pid % 3) * 0.05)   # di luar lock: simulasi I/O
        with lock:                             # hanya update state bersama
            total_per_kategori[kategori] += nominal
            counter["selesai"] += 1

    mulai = time.perf_counter()
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(proses, PESANAN))
    return total_per_kategori, counter["selesai"], time.perf_counter() - mulai


diharapkan = hitungan_serial()
print(f"Estimasi serial (jumlah semua sleep): {ESTIMASI_SERIAL:.2f} detik")
hasil_tiga_kali = []
for run in range(1, 4):
    total, selesai, durasi = jalankan_sekali()
    hasil_tiga_kali.append((total, selesai))
    print(f"Run {run}: selesai={selesai}/30 waktu={durasi:.3f} detik "
          f"total={total} speedup~{ESTIMASI_SERIAL / durasi:.1f}x")
    assert selesai == 30
    assert total == diharapkan, f"{total} != serial {diharapkan}"
    assert durasi < ESTIMASI_SERIAL * 0.6, "paralel harus jauh lebih cepat"

assert hasil_tiga_kali[0] == hasil_tiga_kali[1] == hasil_tiga_kali[2]
print("Hasil 3 kali jalan identik dan sama dengan hitungan serial.")
print("SEMUA ASSERT LULUS.")
