"""Ronde 2+3 id55: Foundry PoC yang bisa dijalankan ulang.
JUJUR: forge/cast/solc TIDAK terinstal di VM ini (dicek 16 Des 2026),
jadi PoC.sol/Test.t.sol di folder ini hanya divalidasi STRUKTUR-nya,
dan logika exploit-nya dibuktikan lewat simulasi Python deterministik
(setara alur fork: state awal -> exploit -> assert saldo)."""
import re, pathlib

HERE=pathlib.Path(__file__).parent

class Vault:  # meniru kontrak rentan reentrancy (withdraw sebelum update saldo)
    def __init__(self): self.balances={}; self.eth=0
    def deposit(self,who,amt): self.balances[who]=self.balances.get(who,0)+amt; self.eth+=amt
    def withdraw_vuln(self,who,hook=None):
        amt=self.balances.get(who,0)
        if amt and self.eth>=amt:
            self.eth-=amt
            if hook: hook()          # callback attacker SEBELUM saldo dinolkan
            self.balances[who]=0
            return amt
        return 0
    def withdraw_safe(self,who,hook=None):  # CEI: effects sebelum interaction
        amt=self.balances.get(who,0); self.balances[who]=0
        if amt and self.eth>=amt:
            self.eth-=amt
            if hook: hook()
            return amt
        self.balances[who]=amt; return 0

def exploit(withdraw):
    v=Vault(); v.deposit("victim",10); v.deposit("attacker",1)
    got=[0]
    def reenter():
        if v.eth>0:
            amt=withdraw(v,"attacker",reenter); got[0]+=amt
    amt=withdraw(v,"attacker",reenter); got[0]+=amt
    return got[0],v.eth

if __name__=="__main__":
    got,left=exploit(lambda v,w,h:v.withdraw_vuln(w,h))
    print(f"rentan: attacker modal 1 ETH, menarik {got} ETH, vault sisa {left}")
    assert got==11 and left==0
    got,left=exploit(lambda v,w,h:v.withdraw_safe(w,h))
    print(f"aman (CEI): attacker menarik {got} ETH, vault sisa {left}")
    assert got==1 and left==10
    # validasi struktur berkas Foundry (bukan kompilasi)
    test=(HERE/"Exploit.t.sol").read_text()
    for needle in ["pragma solidity","contract ExploitTest","function testExploit() public",
                   "vm.createSelectFork","assertEq"]:
        assert needle in test,needle
    assert re.search(r"function test\w+\(\) public",test)
    print("Exploit.t.sol: struktur Foundry valid (pragma/test/fork/assertEq) -- TIDAK dikompilasi, forge absen")
    print("OK id55: simulasi reentrancy 1->11 ETH rentan, 1 ETH aman; struktur .t.sol valid")
