"""Fungsi kecil satu tanggung jawab; modul = kumpulan fungsi terkait yang bisa diimpor/diuji terpisah."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Item:
    name: str; price: int; qty: int

def subtotal(items): return sum(i.price*i.qty for i in items)      # murni: input sama -> output sama
def discount(amount, pct):
    if not 0<=pct<=100: raise ValueError("pct 0..100")
    return amount*pct//100
def tax(amount, pct=11): return amount*pct//100
def total(items, discount_pct=0):
    s=subtotal(items); d=discount(s,discount_pct); return s-d+tax(s-d)
def format_rupiah(n): return "Rp"+f"{n:,}".replace(",",".")

if __name__=="__main__":
    cart=[Item("Buku",50000,2),Item("Pulpen",5000,3)]
    assert subtotal(cart)==115000
    assert discount(115000,10)==11500 and tax(100000)==11000
    assert total(cart,10)==103500+11385
    assert format_rupiah(114885)=="Rp114.885"
    assert total([])==0
    print("530 OK", format_rupiah(total(cart,10)))
