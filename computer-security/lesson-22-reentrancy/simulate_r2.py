# L22 R2 (FIXED): cross-function + read-only.
# Cross-function: withdraw() belum update bal; fungsi lain borrow() membaca bal basi (masih 10) dan meminjamkan.
# Read-only: price/oracle view membaca bal basi di tengah withdraw.
class Vault:
    def __init__(self): self.bal={"attacker":10,"victim":100}; self.eth=110; self.paid=0; self.borrowed=0
    def withdraw(self, who, receive=None):
        bal=self.bal[who]
        if bal<=0: return 0
        if receive: receive()  # re-enter via fungsi LAIN di receive
        self.bal[who]=0; self.eth-=bal; self.paid+=bal if who=="attacker" else 0; return bal
    def borrow(self, who, amt):
        # cek saldo TANPA lock: memakai bal yang belum diperbarui withdraw yang sedang berjalan
        if self.bal[who]>=amt:
            self.borrowed+=amt; print(f"  borrow({who},{amt}) LOLOS karena bal masih {self.bal[who]} (basi)"); return amt
        print(f"  borrow({who},{amt}) ditolak, bal={self.bal[who]}"); return 0
    def get_balance_view(self, who): return self.bal[who]  # read-only view
v=Vault(); depth=[0]
def receive():
    # read-only dulu: view masih 10 padahal withdraw sedang berjalan
    print(f"  read-only view di tengah withdraw: balances[attacker]={v.get_balance_view('attacker')} (basi, seharusnya 0 setelah selesai)")
    if depth[0]<2:
        depth[0]+=1
        v.borrow("attacker",10)   # cross-function: pinjam atas saldo basi
        v.withdraw("attacker", receive)  # re-enter withdraw (single-function juga)
v.withdraw("attacker", receive)
print(f"R2: paid={v.paid} borrowed={v.borrowed} total dampak={v.paid+v.borrowed} eth vault={v.eth}")
assert v.paid==30 and v.borrowed==20, (v.paid, v.borrowed)
print("PASS R2 cross-function (borrow atas bal basi 2x) + read-only (view basi) terbukti")
