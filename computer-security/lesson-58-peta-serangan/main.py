"""Dari recon ke peta serangan: skor prioritas aset lab, out-of-scope ditandai & tak disentuh."""

# nama, in_scope, keterpaparan(1-5), nilai_data(1-5), kompleksitas_logika(1-5), teknologi, hipotesis
ASSETS = [
    ("app.lab.local", True, 5, 5, 5, "SPA+REST", "BOLA/IDOR, business logic"),
    ("api.lab.local", True, 5, 5, 4, "REST v2", "authz per-objek, mass assignment"),
    ("legacy.lab.local", True, 4, 3, 3, "PHP lama", "endpoint lama, upload"),
    ("www.lab.local", True, 5, 1, 1, "statis", "header keamanan saja"),
    ("blog.lab.local", True, 4, 2, 2, "CMS terbarui", "plugin, XSS tersimpan"),
    ("partner.example.com", False, 5, 5, 5, "pihak ketiga", "TIDAK DIUJI: out-of-scope"),
    ("db.internal.lab", False, 1, 5, 1, "database", "TIDAK DIUJI: out-of-scope"),
]

def skor(a):
    _, scope, papar, data, logika, *_ = a
    if not scope:
        return -1  # semenarik apa pun, out-of-scope tak pernah diprioritaskan
    return papar + data * 2 + logika  # nilai data berbobot ganda

def peta(assets):
    urut = sorted([a for a in assets if a[1]], key=skor, reverse=True)
    terlarang = [a[0] for a in assets if not a[1]]
    return urut, terlarang

# Ronde 1: inventaris lengkap — tiap aset punya teknologi + hipotesis + status scope
assert len(ASSETS) == 7 and all(a[5] and a[6] for a in ASSETS)
# Ronde 2: prioritas risiko — app/api (auth+data+logika) di atas halaman statis
urut, terlarang = peta(ASSETS)
assert urut[0][0] == "app.lab.local" and urut[-1][0] == "www.lab.local"
assert skor(ASSETS[0]) > skor(ASSETS[2]) > skor(ASSETS[3])
# Ronde 3: out-of-scope tersingkir total walau skor mentahnya tertinggi
assert set(terlarang) == {"partner.example.com", "db.internal.lab"}
assert all(a[1] for a in urut) and skor(ASSETS[5]) == -1
print("58 peta-serangan: 5 aset in-scope terprioritas risiko, 2 out-of-scope ditandai tak disentuh OK")
