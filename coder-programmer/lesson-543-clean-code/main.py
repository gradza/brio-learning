"""Sebelum: satu fungsi buram. Sesudah: nama jelas + fungsi kecil satu tugas. Perilaku sama, dibuktikan assert."""
import ast, inspect

def f(a,b):  # SEBELUM: nama tak berarti, banyak tugas
    t=0
    for x in a: t+=x[1]*x[2]
    if b: t=t-t//10
    return t+t*11//100

def subtotal(items): return sum(price*qty for _,price,qty in items)
def apply_member_discount(amount, is_member): return amount-amount//10 if is_member else amount
def add_tax(amount, rate_percent=11): return amount+amount*rate_percent//100
def checkout_total(items, is_member):
    return add_tax(apply_member_discount(subtotal(items), is_member))

if __name__=="__main__":
    cart=[("Buku",50000,2),("Pulpen",5000,3)]
    assert checkout_total(cart,True)==f(cart,True)
    assert checkout_total(cart,False)==f(cart,False)
    # fungsi kecil: badan tiap fungsi sesudah <= 3 baris logika
    for fn in (subtotal,apply_member_discount,add_tax,checkout_total):
        body=[n for n in ast.parse(inspect.getsource(fn)).body[0].body]
        assert len(body)<=3, fn.__name__
    print("543 OK perilaku identik, total member", checkout_total(cart,True))
