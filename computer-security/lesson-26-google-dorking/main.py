"""Google dorking pasif: pembangun dork + penjaga scope (tanpa fetch apa pun)."""
ALLOWED = {"example.com", "lab.local", "portswigger.net"}  # domain kendali/contoh/dokumentasi
SENSITIVE = {"env", "sql", "bak", "log", "key", "pem", "config"}

def dork(domain: str, filetype: str = "", inurl: str = "", intext: str = "") -> str:
    if domain not in ALLOWED:
        raise ValueError(f"di luar scope pasif yang diizinkan latihan: {domain}")
    parts = [f"site:{domain}"]
    if filetype: parts.append(f"filetype:{filetype}")
    if inurl: parts.append(f"inurl:{inurl}")
    if intext: parts.append(f"intext:{intext}")
    return " ".join(parts)

def classify(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return "SENSITIF-terindeks" if ext in SENSITIVE else "umum"

# Ronde 1: 10 dork untuk domain contoh, semua pasif (hanya string kueri)
dorks = [dork("example.com", ft) for ft in ("env", "sql", "bak", "log", "pdf")]
dorks += [dork("example.com", inurl=u) for u in ("admin", "backup", "config")]
dorks += [dork("lab.local", "env", intext="DB_PASSWORD"),
          dork("example.com", intext='"index of"')]
assert len(dorks) == 10
assert dorks[0] == "site:example.com filetype:env"

# Ronde 2: scope guard — domain pihak ketiga ditolak sebelum kueri dibuat
try:
    dork("target-orang-lain.com", "env"); raise AssertionError("harusnya ditolak")
except ValueError:
    pass

# Ronde 3: klasifikasi hasil indeks + aturan bukti etis (catat, jangan unduh/login)
assert classify(".env") == "SENSITIF-terindeks"
assert classify("dump.sql") == "SENSITIF-terindeks"
assert classify("brosur.pdf") == "umum"
bukti = {"kueri": dorks[0], "akses_file": False, "coba_login": False, "unduh": False}
assert not any(bukti[k] for k in ("akses_file", "coba_login", "unduh"))
print("26 google-dorking: PASS (10 dork pasif, scope guard, klasifikasi)")
