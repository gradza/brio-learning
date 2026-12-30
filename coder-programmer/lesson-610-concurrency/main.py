import threading
def jalan(pakai_lock):
    total = [0]; kunci = threading.Lock()
    def tambah():
        for _ in range(10000):
            if pakai_lock:
                with kunci: total[0] += 1
            else:
                total[0] += 1
    ts = [threading.Thread(target=tambah) for _ in range(2)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return total[0]
tanpa = [jalan(False) for _ in range(5)]
dengan = [jalan(True) for _ in range(5)]
print("tanpa lock:", tanpa); print("dengan lock:", dengan)
assert dengan == [20000] * 5
print("610 PASS lock selalu 20000; tanpa lock race baca-ubah-tulis saling menyela")
