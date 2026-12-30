# Tabel kebenaran -> characterization test -> guard clause bertahap.
def status_lama(umur, aktif, premium):
    if umur is not None:
        if umur >= 18:
            if aktif:
                if premium: return "dewasa-premium"
                else: return "dewasa"
            else: return "nonaktif"
        else: return "anak"
    else: return "tidak-diketahui"

TABEL = [(None, True, True, "tidak-diketahui"), (0, True, True, "anak"),
         (17, False, False, "anak"), (18, False, True, "nonaktif"),
         (30, True, False, "dewasa"), (30, True, True, "dewasa-premium"),
         (120, True, True, "dewasa-premium")]
for umur, a, p, harap in TABEL: assert status_lama(umur, a, p) == harap

def status_baru(umur, aktif, premium):  # langkah: guard clause satu per satu
    if umur is None: return "tidak-diketahui"
    if umur < 18: return "anak"
    if not aktif: return "nonaktif"
    return "dewasa-premium" if premium else "dewasa"

for umur, a, p, harap in TABEL:
    assert status_baru(umur, a, p) == harap == status_lama(umur, a, p)
print("559-r3 PASS 3 langkah guard clause, perilaku identik")
