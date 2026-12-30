# Characterization test dulu, lalu refactoring guard clause + predikat bernama.
# Perilaku termasuk bug lama (diskon member+promo dobel) dikunci, tidak diubah.
def harga_lama(total, member, promo):
    if total > 0:
        if member:
            if promo:
                return total * 0.8 * 0.9
            else:
                return total * 0.8
        else:
            if promo:
                return total * 0.9
            else:
                return total
    else:
        return 0

KASUS = [(0, True, True, 0), (-5, False, False, 0), (100, False, False, 100),
         (100, True, False, 80), (100, False, True, 90), (100, True, True, 72)]
for total, m, p, harap in KASUS:
    assert abs(harga_lama(total, m, p) - harap) < 1e-9

def faktor_diskon(member, promo):
    faktor = 1.0
    if member: faktor *= 0.8
    if promo: faktor *= 0.9
    return faktor

def harga_baru(total, member, promo):
    if total <= 0: return 0
    return total * faktor_diskon(member, promo)

for total, m, p, harap in KASUS:
    assert abs(harga_baru(total, m, p) - harap) < 1e-9
    assert abs(harga_baru(total, m, p) - harga_lama(total, m, p)) < 1e-9
print("559-r2 PASS perilaku identik, bug dobel-dikon dicatat terpisah")
