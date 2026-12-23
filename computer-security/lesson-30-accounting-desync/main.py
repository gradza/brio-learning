"""Accounting desync vault: serangan donasi deposit-pertama vs virtual shares.
Simulasi lokal murni (bukan kontrak/mainnet)."""

class VulnVault:
    """totalAssets = saldo aktual -> donasi langsung menggelembungkan harga share."""
    def __init__(self): self.balance = 0; self.total_shares = 0; self.shares = {}
    def donate(self, amt): self.balance += amt                 # transfer langsung, tanpa shares
    def deposit(self, who, amt):
        s = amt if self.total_shares == 0 else amt * self.total_shares // self.balance
        self.shares[who] = self.shares.get(who, 0) + s
        self.total_shares += s; self.balance += amt
        return s
    def redeem(self, who):
        amt = self.shares[who] * self.balance // self.total_shares
        self.balance -= amt; self.total_shares -= self.shares[who]; self.shares[who] = 0
        return amt

class SafeVault:
    """Akuntansi internal + virtual shares/assets (pola ERC4626 offset)."""
    VIRTUAL = 10**6
    def __init__(self): self.assets = 0; self.total_shares = 0; self.shares = {}
    def donate(self, amt): pass                               # donasi diabaikan akuntansi
    def deposit(self, who, amt):
        s = amt * (self.total_shares + self.VIRTUAL) // (self.assets + self.VIRTUAL)
        self.shares[who] = self.shares.get(who, 0) + s
        self.total_shares += s; self.assets += amt
        return s
    def redeem(self, who):
        amt = self.shares[who] * (self.assets + self.VIRTUAL) // (self.total_shares + self.VIRTUAL)
        amt = min(amt, self.assets)
        self.assets -= amt; self.total_shares -= self.shares[who]; self.shares[who] = 0
        return amt

# Ronde 1: serangan klasik — attacker deposit 1, donasi besar, korban deposit -> 0 shares
v = VulnVault()
v.deposit("attacker", 1); v.donate(10_000)
korban_shares = v.deposit("korban", 9_999)     # 9999*1//10001 = 0
assert korban_shares == 0
assert v.redeem("attacker") == 20_000          # attacker mengambil dana korban juga

# Ronde 2: vault aman — donasi tidak mengubah harga, korban dapat shares adil
s = SafeVault()
s.deposit("attacker", 1); s.donate(10_000)
assert s.deposit("korban", 9_999) > 0
assert s.redeem("attacker") <= 1               # tidak untung dari donasi
assert s.redeem("korban") >= 9_998             # korban utuh (toleransi pembulatan)

# Ronde 3: invariant — total redeem semua pihak <= total deposit resmi
s2 = SafeVault(); total_in = 0
for who, amt in (("a", 100), ("b", 250), ("c", 37)):
    s2.deposit(who, amt); total_in += amt
s2.donate(999_999)
total_out = sum(s2.redeem(w) for w in ("a", "b", "c"))
assert total_out <= total_in, (total_out, total_in)
print("30 accounting-desync: PASS (donasi-inflasi terbukti rentan, virtual shares aman, invariant)")
