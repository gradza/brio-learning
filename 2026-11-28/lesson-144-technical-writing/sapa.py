def sapa(nama, kota=None):
    if kota:
        return f"Halo, {nama} dari {kota}!"
    return f"Halo, {nama}!"

print(sapa("Brio"))
print(sapa("Dunia", "Jakarta"))
