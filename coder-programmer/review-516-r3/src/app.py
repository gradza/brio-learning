"""Lapisan app: satu-satunya tempat orkestrasi antar-fitur.

App boleh mengimpor kontrak publik semua fitur; fitur tidak saling mengimpor.
"""
from entities.cart import Cart
from features import auth, checkout, keranjang


def alur_belanja() -> dict:
    session = auth.login("melatix")
    cart = Cart()
    cart.tambah("Susu", 20_000)
    cart.tambah("Roti", 15_000)
    return {
        "ringkasan": keranjang.ringkasan(cart),
        "checkout": checkout.bisa_checkout(cart, session, persen_diskon=10),
    }
