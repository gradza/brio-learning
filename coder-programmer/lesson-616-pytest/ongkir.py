def ongkir(berat_kg):
    if berat_kg <= 0: return 0
    if berat_kg >= 10: return 0  # gratis ongkir >=10kg
    return 9000 + int(berat_kg) * 1000
