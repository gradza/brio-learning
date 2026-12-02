# Simulasi primary + 2 read replica dengan lag replikasi; baca setelah tulis bisa basi
import time
class Replika:
    def __init__(self, lag_detik): self.lag = lag_detik; self.data = {}; self.antre = []
    def terima_tulis(self, k, v, t): self.antre.append((t + self.lag, k, v))
    def baca(self, k, t):
        for ts, kk, vv in list(self.antre):
            if ts <= t: self.data[kk] = vv; self.antre.remove((ts, kk, vv))
        return self.data.get(k)
primary = {}
r1, r2 = Replika(0.1), Replika(2.0)  # r2 lag 2 detik
primary['saldo'] = 100; r1.terima_tulis('saldo', 100, -10); r2.terima_tulis('saldo', 100, -10)  # sinkron awal jauh sebelum t=1.0
# Tulis baru di t=1.0
primary['saldo'] = 150; r1.terima_tulis('saldo', 150, 1.0); r2.terima_tulis('saldo', 150, 1.0)
baca_r1_t11 = r1.baca('saldo', 1.1)   # lag 0.1 -> sudah 150
baca_r2_t11 = r2.baca('saldo', 1.1)   # lag 2.0 -> masih 100 (basi)
baca_r2_t31 = r2.baca('saldo', 3.1)   # setelah lag -> 150
assert (baca_r1_t11, baca_r2_t11, baca_r2_t31) == (150, 100, 150)
print('L64R3 tulis saldo 100->150 di t=1.0; baca t=1.1: replika cepat=150, replika lambat=100 (BASI); t=3.1: lambat=150')
print('L64R3 pelajaran: baca-setelah-tulis harus ke primary atau tunggu lag')
print('L64R3 PASS')
