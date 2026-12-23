"""Signature replay + ERC4626 inflation + off-by-one: simulasi aritmetika lokal, tanpa chain."""

class Permit:
    """Permit aman: signature mengikat nonce+chainId+kontrak+deadline (EIP-712-style)."""
    def __init__(self, chain_id=31337, contract="vault-lab"):
        self.chain_id, self.contract, self.used = chain_id, contract, set()
    def redeem(self, sig: dict, now: int) -> bool:
        key = (sig["owner"], sig["nonce"])
        if key in self.used: return False                       # replay nonce sama
        if sig["chain_id"] != self.chain_id: return False       # replay lintas chain
        if sig["contract"] != self.contract: return False       # replay lintas kontrak
        if now > sig["deadline"]: return False                 # kedaluwarsa
        self.used.add(key); return True

def shares_naive(assets, total_assets, total_shares):
    return assets if total_shares == 0 else assets * total_shares // total_assets

def shares_virtual(assets, total_assets, total_shares, v_shares=1000, v_assets=1):
    # virtual shares/assets (mitigasi inflation ala OpenZeppelin ERC4626)
    return assets * (total_shares + v_shares) // (total_assets + v_assets)

sig = {"owner": "alice-lab", "nonce": 0, "chain_id": 31337, "contract": "vault-lab", "deadline": 100}
p = Permit()
# Ronde 1: pakai sekali jalan, replay persis ditolak
assert p.redeem(sig, now=50) is True and p.redeem(sig, now=51) is False
# Ronde 2: nonce baru tapi chain/kontrak lain atau lewat deadline -> ditolak
assert p.redeem({**sig, "nonce": 1, "chain_id": 1}, now=50) is False
assert p.redeem({**sig, "nonce": 2, "contract": "vault-lain"}, now=50) is False
assert p.redeem({**sig, "nonce": 3}, now=101) is False
assert p.redeem({**sig, "nonce": 4}, now=100) is True   # batas deadline inklusif (off-by-one dicek)
# Ronde 3: inflation attack — deposit 1 wei + donasi besar membuat korban 0 share (naif),
#          virtual shares membuat korban tetap dapat share > 0
ta, ts = 1 + 10**18, 1                       # penyerang: 1 wei -> 1 share, lalu donasi 1 ether
assert shares_naive(10**17, ta, ts) == 0     # korban deposit 0,1 ether -> 0 share: dana hilang
assert shares_virtual(10**17, ta, ts) > 0
assert shares_virtual(0, ta, ts) == 0 and shares_naive(1, 0, 0) == 1  # batas nol
print("46 replay-erc4626: nonce/chain/kontrak/deadline + virtual shares anti-inflation OK")
