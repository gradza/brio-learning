def bagi(pembagi):
    if pembagi == 0:
        raise ValueError("pembagi tidak boleh 0")
    return 100 / pembagi

for p in (4, 0, -2):
    try:
        print(bagi(p))
    except ValueError as e:
        print(f"ditolak: {e}")
