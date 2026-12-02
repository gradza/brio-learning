# L22 R1 (FIXED): single-function reentrancy — vault membayar SEBELUM update state.
# total_paid dilacak vault, bukan dari return berantai (bug draf pertama: return menimpa hitungan).
class VaultVuln:
    def __init__(self):
        self.bal={"victim":100,"attacker":10}; self.eth=110; self.total_paid_to_attacker=0; self.calls=0
    def withdraw(self, who, receive=None):
        self.calls+=1
        bal=self.bal[who]
        if bal<=0: return 0
        # panggilan eksternal DULU (receive attacker), state belakangan
        if receive: receive()
        self.bal[who]=0; self.eth-=bal
        if who=="attacker": self.total_paid_to_attacker+=bal
        return bal
class Attacker:
    def __init__(self,v): self.v=v; self.depth=0
    def receive(self):
        # receive() dipanggil vault saat membayar; re-enter selama depth<5
        if self.depth<5:
            self.depth+=1; self.v.withdraw("attacker", self.receive)
v=VaultVuln(); a=Attacker(v)
v.withdraw("attacker", a.receive)
print(f"R1 vuln: deposit attacker=10, total dibayar vault ke attacker={v.total_paid_to_attacker}, calls={v.calls}, eth vault={v.eth}, bal attacker={v.bal['attacker']}")
assert v.total_paid_to_attacker==60 and v.eth==50 and v.calls==6
print("PASS R1 single-function: 6x10=60 dicuri dari deposit 10 (vault victim 100 ikut terkuras 50)")
