"""Threat modeling: peta attack surface lab lokal + prioritas dampak (defensif)."""
ENTRY_POINTS = [
    # nama, aset, dampak(1-5), kemudahan(1-5), in_scope, ancaman STRIDE, bukti aman di lab
    ("/login", "akun", 4, 4, True, "Spoofing: brute force", "rate-limit akun lab sendiri"),
    ("/api/transfer", "saldo", 5, 3, True, "Tampering: IDOR penerima", "dua akun lab, ID milik sendiri"),
    ("/upload", "server", 5, 2, True, "Elevation: upload berbahaya", "file uji tak berbahaya di lab"),
    ("/reset-password", "akun", 4, 3, True, "Spoofing: token lemah", "token akun lab sendiri"),
    ("/api/v1/profil", "data pribadi", 3, 4, True, "Info disclosure: BOLA", "profil akun lab kedua"),
    ("/admin", "hak admin", 5, 1, True, "Elevation: authz hilang", "cek status tanpa login lab"),
    ("/webhook/pembayaran", "saldo", 5, 2, True, "Repudiation: signature tak dicek", "payload palsu ke lab lokal"),
    ("/health", "info versi", 1, 5, True, "Info disclosure", "baca respons publik lab"),
    ("db.internal:5432", "database", 5, 1, False, "Info disclosure", "TIDAK DIUJI: out-of-scope"),
]
TRUST_BOUNDARIES = ["browser->API", "API->database", "API->penyedia pembayaran"]

def priority(e):
    name, asset, impact, ease, scope, *_ = e
    return impact * 2 + ease if scope else -1  # dampak berbobot; out-of-scope tak pernah diprioritaskan

def plan(entries):
    return sorted([e for e in entries if e[4]], key=priority, reverse=True)

# Ronde 1: peta lengkap — >=8 entry point, aset, trust boundary, ancaman+bukti tiap titik
assert len(ENTRY_POINTS) >= 8 and len(TRUST_BOUNDARIES) == 3
assert all(e[5] and e[6] for e in ENTRY_POINTS)
# Ronde 2: prioritas dampak — transfer/admin/webhook di atas /health; out-of-scope tersingkir
p = plan(ENTRY_POINTS)
assert p[0][0] == "/api/transfer" and p[-1][0] == "/health"
assert all(e[4] for e in p) and "db.internal:5432" not in [e[0] for e in p]
# Ronde 3: penyerang pilih jalur termurah menuju aset berharga, bukan yang tercanggih
cheap = max((e for e in p if e[2] >= 4), key=lambda e: e[3])
assert cheap[0] == "/login"  # dampak tinggi + paling mudah diuji aman
assert priority(ENTRY_POINTS[-1]) == -1
print("41 threat-model: 9 entry point dipetakan, prioritas dampak, out-of-scope tersingkir OK")
