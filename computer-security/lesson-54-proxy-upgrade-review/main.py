"""Ronde 2+3 id54: Proxy & Upgrade (simulasi storage EVM lokal, defensif).
Ronde2: storage collision proxy naif vs slot EIP-1967.
Ronde3: initializer tanpa guard bisa diambil alih vs guard sekali-jalan."""
# Slot EIP-1967: keccak256("eip1967.proxy.implementation") - 1 (konstanta baku)
EIP1967_IMPL=[PRIVATE-KEY-REDACTED]
EIP1967_ADMIN=[PRIVATE-KEY-REDACTED]

class Storage:
    def __init__(self): self.slots={}
    def get(self,s): return self.slots.get(s,0)
    def set(self,s,v): self.slots[s]=v

class NaiveProxy:
    """implementation di slot 0 -> bertabrakan dgn variabel pertama logic."""
    def __init__(self,impl): self.st=Storage(); self.st.set(0,impl)
    def delegate_set_owner(self,owner): self.st.set(0,owner)  # logic: owner = slot 0

class EIP1967Proxy:
    def __init__(self,impl,admin):
        self.st=Storage(); self.st.set(EIP1967_IMPL,impl); self.st.set(EIP1967_ADMIN,admin)
    def delegate_set_owner(self,owner): self.st.set(0,owner)
    @property
    def impl(self): return self.st.get(EIP1967_IMPL)

class Logic:
    def __init__(self,guarded):
        self.owner=None; self.initialized=False; self.guarded=guarded
    def initialize(self,caller):
        if self.guarded and self.initialized:
            raise RuntimeError("AlreadyInitialized")
        self.owner=caller; self.initialized=True

if __name__=="__main__":
    IMPL,OWNER=0x1111,0xBEEF
    naive=NaiveProxy(IMPL); naive.delegate_set_owner(OWNER)
    assert naive.st.get(0)==OWNER and naive.st.get(0)!=IMPL
    print("naif: slot0 sekarang owner -> implementation tertimpa (collision!)")
    safe=EIP1967Proxy(IMPL,admin=0xAD)
    safe.delegate_set_owner(OWNER)
    assert safe.impl==IMPL and safe.st.get(0)==OWNER
    print("EIP-1967: owner di slot0, implementation tetap utuh di slot acak-besar")
    # initializer
    vuln=Logic(guarded=False); vuln.initialize("deployer"); vuln.initialize("attacker")
    assert vuln.owner=="attacker"; print("tanpa guard: attacker re-initialize, owner diambil alih")
    fixed=Logic(guarded=True); fixed.initialize("deployer")
    try:
        fixed.initialize("attacker"); raise AssertionError("harusnya revert")
    except RuntimeError as e:
        assert str(e)=="AlreadyInitialized" and fixed.owner=="deployer"
    print("dengan guard: re-initialize revert, owner tetap deployer")
    print("OK id54: collision vs EIP-1967; initializer guard")
