"""Fitur keranjang: UI/aksi keranjang. Hanya impor kontrak publik entities.cart.

State isi keranjang dimiliki server (API); fitur ini hanya menampilkan dan
mengirim aksi, bukan sumber kebenaran.
"""
from entities.cart import Cart


def ringkasan(cart: Cart) -> str:
    return f"{len(cart.items)} item, subtotal {cart.subtotal()}"
