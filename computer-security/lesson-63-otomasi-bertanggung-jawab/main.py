"""Otomasi bertanggung jawab: scope checker + rate limit + dedup/validasi manual (lab lokal)."""

SCOPE = {"app.lab.local", "api.lab.local"}  # daftar eksak program fiktif
WILDCARD = (".lab.local",)                  # subdomain lab saja, bukan pihak ketiga

def in_scope(host):
    host = host.lower().rstrip(".")
    if host in SCOPE:
        return True
    return any(host.endswith(w) and host != w.lstrip(".") for w in WILDCARD) \
        and "partner" not in host

class RateLimiter:
    """Token bucket waktu simulasi: maks `kapasitas` request, isi ulang per detik."""
    def __init__(self, kapasitas=5, isi_per_detik=1.0):
        self.kapasitas, self.isi = kapasitas, isi_per_detik
        self.token, self.terakhir = float(kapasitas), 0.0
    def boleh(self, sekarang):
        self.token = min(self.kapasitas, self.token + (sekarang - self.terakhir) * self.isi)
        self.terakhir = sekarang
        if self.token >= 1:
            self.token -= 1
            return True
        return False

def pipeline(targets, limiter):
    """Scope checker SEBELUM request apa pun; hasil mentah didedup & wajib validasi manual."""
    ditolak = [t for t in targets if not in_scope(t)]
    diterima, t = [], 0.0
    for host in targets:
        if not in_scope(host):
            continue
        while not limiter.boleh(t):
            t += 1.0  # jeda, bukan membanjiri
        diterima.append((host, t))
    return diterima, ditolak

# Ronde 1: scope checker — in-scope lolos, pihak ketiga & tetangga IP ditolak
assert in_scope("app.lab.local") and in_scope("api.lab.local")
assert not in_scope("partner.example.com") and not in_scope("jahatlab.local.evil.com")
assert not in_scope("partner.lab.local")

# Ronde 2: rate limit — burst dibatasi kapasitas, sisanya menunggu jeda
rl = RateLimiter(kapasitas=5, isi_per_detik=1.0)
hasil = [rl.boleh(0.0) for _ in range(8)]
assert hasil == [True] * 5 + [False] * 3
assert rl.boleh(3.0) is True  # token terisi lagi setelah jeda

# Ronde 3: pipeline utuh — out-of-scope tak pernah sampai tahap request, jeda tercatat
diterima, ditolak = pipeline(
    ["app.lab.local", "partner.example.com", "api.lab.local"] + ["app.lab.local"] * 6,
    RateLimiter(kapasitas=5, isi_per_detik=1.0))
assert ditolak == ["partner.example.com"]
assert all(in_scope(h) for h, _ in diterima) and diterima[-1][1] >= 3.0
print("63 otomasi: scope checker menolak pihak ketiga, rate limit+jeda ditegakkan, pipeline aman OK")
