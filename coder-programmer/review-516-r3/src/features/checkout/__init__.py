"""Fitur checkout: hanya impor kontrak publik entities.cart + entities.session.

Tidak mengimpor features.keranjang / features.auth (dulu sumber circular);
kebutuhan bersama lewat entity, orkestrasi lewat app.
"""
from entities.cart import Cart
from entities.session import Session

LANGKAH = ("alamat", "pengiriman", "bayar")  # langkah aktif dimiliki URL (?step=)


def bisa_checkout(cart: Cart, session: Session, persen_diskon: int = 0) -> dict:
    return {
        "boleh": session.sudah_login and bool(cart.items),
        "total": cart.total(persen_diskon),
    }
