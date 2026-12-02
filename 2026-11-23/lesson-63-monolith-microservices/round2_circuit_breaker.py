# Circuit breaker: setelah 3 gagal beruntun -> OPEN (fail fast), pulih setelah cooldown
class CircuitBreaker:
    def __init__(self, ambang=3, cooldown=2):
        self.ambang, self.cooldown = ambang, cooldown
        self.gagal, self.state, self.waktu_buka = 0, 'CLOSED', None
    def panggil(self, fn, t):
        if self.state == 'OPEN':
            if t - self.waktu_buka >= self.cooldown:
                self.state = 'HALF-OPEN'
            else:
                return 'DITOLAK-cepat'
        try:
            hasil = fn(); self.gagal = 0; self.state = 'CLOSED'; return hasil
        except Exception:
            self.gagal += 1
            if self.gagal >= self.ambang: self.state, self.waktu_buka = 'OPEN', t
            return 'GAGAL'
cb = CircuitBreaker()
def rusak(): raise ConnectionError('service down')
def sehat(): return 'OK'
hasil = [cb.panggil(rusak, t) for t in range(3)]           # 3 gagal -> OPEN
hasil += [cb.panggil(rusak, 3)]                            # ditolak cepat
hasil += [cb.panggil(sehat, 5)]                            # cooldown habis -> HALF-OPEN -> OK
assert hasil == ['GAGAL', 'GAGAL', 'GAGAL', 'DITOLAK-cepat', 'OK'], hasil
assert cb.state == 'CLOSED'
print('L63R2 urutan:', hasil, '| state akhir:', cb.state)
print('L63R2 PASS')
