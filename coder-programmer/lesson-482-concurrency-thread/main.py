"""482 Concurrency: ThreadPoolExecutor maks 4 pekerja + race condition."""
import threading, time
from concurrent.futures import ThreadPoolExecutor

URLS = [f"https://contoh.invalid/file-{i}.bin" for i in range(10)]
DELAY = 0.05  # sleep simulasi unduhan (bukan jaringan nyata)

def download(url):
    time.sleep(DELAY); return url, len(url)

t0 = time.perf_counter(); seq = [download(u) for u in URLS]; t_seq = time.perf_counter()-t0
t0 = time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as ex:
    par = list(ex.map(download, URLS))
t_par = time.perf_counter()-t0
assert seq == par and len(par) == 10
assert t_par < t_seq * 0.7, (t_seq, t_par)  # 10 tugas/4 pekerja ~3 gelombang
print(f"10 URL simulasi: berurutan={t_seq:.3f}s paralel(4 pekerja)={t_par:.3f}s speedup={t_seq/t_par:.2f}x")

# race condition: counter tanpa lock vs dengan lock
N_THREADS, N_INC = 8, 20000
expected = N_THREADS * N_INC
def run_counter(use_lock):
    box = {"n": 0}; lock = threading.Lock()
    def work():
        for _ in range(N_INC):
            if use_lock:
                with lock: box["n"] += 1
            else:
                box["n"] += 1  # read-modify-write tidak atomik
    ts = [threading.Thread(target=work) for _ in range(N_THREADS)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return box["n"]

unsafe = run_counter(False); safe = run_counter(True)
assert safe == expected
# jujur: GIL membuat race tidak selalu muncul; laporkan apa adanya, jangan dipaksa
print(f"counter {N_THREADS}x{N_INC}={expected}: tanpa lock={unsafe} "
      f"({'race TERLIHAT, hilang '+str(expected-unsafe) if unsafe<expected else 'race tidak muncul run ini (GIL)'}), "
      f"dengan lock={safe} (selalu tepat)")
print("OK 482 ThreadPoolExecutor 4 pekerja lebih cepat; lock menjamin counter tepat")
