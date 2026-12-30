"""Lesson 595 — Reducer keranjang (simulasi Python dari reducer JS/React).

Substitusi jujur: latihan aslinya useReducer+Context di React; di sini
logika reducer yang sama (state, action) -> state baru ditulis sebagai
fungsi murni Python agar bisa diverifikasi tanpa toolchain JS. Di React,
fungsi ini persis yang diberikan ke useReducer dan hasilnya disebar
lewat Context ke komponen yang membutuhkan.
"""
import copy


def reducer(state, action):
    """State: {'items': {id: {'nama','harga','qty'}}}. Tidak memutasi state lama."""
    baru = copy.deepcopy(state)
    tipe = action["type"]
    if tipe == "tambah":
        item = baru["items"].setdefault(
            action["id"],
            {"nama": action["nama"], "harga": action["harga"], "qty": 0},
        )
        item["qty"] += 1
    elif tipe == "kurangi":
        item = baru["items"].get(action["id"])
        if item is not None:
            item["qty"] -= 1
            if item["qty"] <= 0:
                del baru["items"][action["id"]]
    elif tipe == "kosongkan":
        baru["items"] = {}
    else:
        raise ValueError(f"aksi tidak dikenal: {tipe}")
    return baru


def total(state):
    return sum(i["harga"] * i["qty"] for i in state["items"].values())


if __name__ == "__main__":
    s0 = {"items": {}}
    # Aksi tambah
    s1 = reducer(s0, {"type": "tambah", "id": "kopi", "nama": "Kopi", "harga": 15000})
    s2 = reducer(s1, {"type": "tambah", "id": "kopi", "nama": "Kopi", "harga": 15000})
    s3 = reducer(s2, {"type": "tambah", "id": "roti", "nama": "Roti", "harga": 10000})
    assert s1["items"]["kopi"]["qty"] == 1
    assert s2["items"]["kopi"]["qty"] == 2
    assert total(s3) == 2 * 15000 + 10000
    assert s0 == {"items": {}} and s1["items"]["kopi"]["qty"] == 1  # lama utuh

    # Aksi kurangi
    s4 = reducer(s3, {"type": "kurangi", "id": "kopi"})
    s5 = reducer(s4, {"type": "kurangi", "id": "kopi"})
    s6 = reducer(s5, {"type": "kurangi", "id": "tidak-ada"})
    assert s4["items"]["kopi"]["qty"] == 1
    assert "kopi" not in s5["items"]  # qty 0 -> item hilang
    assert s6 == s5  # kurangi id tak dikenal: state tak berubah
    assert s3["items"]["kopi"]["qty"] == 2  # state lama tak termutasi

    # Aksi kosongkan
    s7 = reducer(s3, {"type": "kosongkan"})
    assert s7 == {"items": {}}
    assert total(s7) == 0
    assert len(s3["items"]) == 2  # state sebelum kosongkan tetap utuh

    print("Setelah tambah x3 :", s3, "total", total(s3))
    print("Setelah kurangi  :", s5, "total", total(s5))
    print("Setelah kosongkan:", s7, "total", total(s7))
    print("PASS lesson 595: tambah/kurangi/kosongkan benar, state lama tak termutasi.")
