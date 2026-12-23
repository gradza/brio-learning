for pengikut in [10,10_000,1_000_000]:
 tulis=pengikut  # fan-out on write: 1 postingan = N penulisan timeline
 print(pengikut,"penulisan saat posting:",tulis,"baca: 1")
# hibrida: akun besar fan-out on read
def strategi(pengikut,ambang=100_000): return "on-read" if pengikut>ambang else "on-write"
assert strategi(10)=="on-write" and strategi(1_000_000)=="on-read"
print("OK 464 selebritas on-read menghindari jutaan penulisan")
