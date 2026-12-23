"""Oracle & flash loan: harga spot AMM digeser 1 transaksi vs TWAP/median (simulasi lokal, bukan mainnet)."""

class AMM:  # constant product x*y=k, harga spot = reserve1/reserve0
    def __init__(self, r0, r1): self.r0, self.r1 = r0, r1
    def spot(self): return self.r1 / self.r0
    def swap0_for1(self, amount0):
        out = self.r1 - (self.r0 * self.r1) / (self.r0 + amount0)
        self.r0 += amount0; self.r1 -= out
        return out

def max_borrow(collateral_value, ltv=0.75): return collateral_value * ltv

# Ronde 1: pool tipis — swap besar (dana flash loan) menggeser harga spot drastis
pool = AMM(100_000, 100_000)                    # harga awal 1.0
assert pool.spot() == 1.0
pool.swap0_for1(900_000)                        # pinjam besar, tukar, harga runtuh
assert pool.spot() < 0.02, pool.spot()          # ~0.01: agunan dinilai 100x lebih murah/mahal arah sebaliknya

# Ronde 2: protokol yang percaya spot memberi pinjaman tak layak; invariant kerugian
pool = AMM(100_000, 100_000)
fair = max_borrow(10_000 * 1.0)                 # 10k token @ harga wajar 1.0 -> 7.500
pool.swap0_for1(900_000)
# arah sebaliknya (jual token1) menaikkan harga; simulasikan harga palsu 10x:
fake_price = 10.0
assert max_borrow(10_000 * fake_price) == 10 * fair   # pinjaman 75.000 atas agunan riil 10.000

# Ronde 3: pertahanan — TWAP & median & circuit breaker menolak lonjakan sesaat
history = [1.0] * 29 + [10.0]                   # 29 blok wajar, 1 blok manipulasi
twap = sum(history) / len(history)
median = sorted(history)[len(history) // 2]
assert twap < 1.31 and median == 1.0
def oracle_aman(spot, twap, max_dev=0.10):
    if abs(spot - twap) / twap > max_dev: raise ValueError("circuit breaker: deviasi harga >10%")
    return spot
try:
    oracle_aman(10.0, twap); raise AssertionError
except ValueError:
    pass
assert oracle_aman(1.05, 1.0) == 1.05
print("38 Oracle/flash loan: spot digeser <0.02, pinjaman palsu 10x, TWAP/median/breaker menahan OK")
