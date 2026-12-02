# L22 R3: FIXED (CEI + guard) -> serangan gagal, dan varian guard saja
class VaultFixed:
    def __init__(self): self.bal={"attacker":10,"victim":100}; self.eth=110; self.locked=False
    def withdraw(self, who, cb=None):
        if self.locked: raise RuntimeError("ReentrancyGuard: reentrant call")
        bal=self.bal[who]
        self.bal[who]=0; self.locked=True  # effects dulu + lock
        try:
            if cb: cb()
        finally: self.locked=False
        self.eth-=bal; return bal
v=VaultFixed(); n=[0]; got=[0]
def cb():
    n[0]+=1
    try: got[0]+=v.withdraw("attacker", cb)
    except RuntimeError as e: print("  re-enter DITOLAK:", e)
got[0]+=v.withdraw("attacker", cb)
print("fixed: attacker hanya dapat", got[0], "(= deposit 10), eth vault:", v.eth, "re-enter attempts:", n[0])
assert got[0]==10 and v.eth==100
print("PASS R3 fixed membuktikan serangan gagal")
