"""Command injection & LFI: versi rentan (simulasi string) vs versi aman."""
import os, re

# --- versi rentan: hanya memodelkan string perintah, TIDAK mengeksekusi ---
def vuln_ping_cmd(host: str) -> str:
    return f"ping -c1 {host}"          # shell akan menafsirkan ; | && $()
def vuln_path(base: str, name: str) -> str:
    return os.path.join(base, name)    # ../ lolos keluar base

# --- versi aman ---
HOST_RE = re.compile(r"^[a-zA-Z0-9.-]+$")
def safe_ping_argv(host: str) -> list[str]:
    if not HOST_RE.match(host) or ".." in host:
        raise ValueError("host tidak valid")
    return ["ping", "-c1", host]       # argv, tanpa shell
def safe_path(base: str, name: str) -> str:
    base_abs = os.path.abspath(base)
    target = os.path.abspath(os.path.join(base_abs, name))
    if os.path.commonpath([base_abs, target]) != base_abs:
        raise ValueError("path keluar dari direktori yang diizinkan")
    return target

# Ronde 1: payload lab menunjukkan beda rentan vs aman
assert vuln_ping_cmd("127.0.0.1; id").endswith("; id")
for payload in ("127.0.0.1; id", "a|whoami", "a&&cat /etc/passwd", "$(id)", "a`id`"):
    try:
        safe_ping_argv(payload); raise AssertionError(payload)
    except ValueError:
        pass
assert safe_ping_argv("localhost") == ["ping", "-c1", "localhost"]

# Ronde 2: traversal (termasuk ....//) ditolak canonicalization
assert vuln_path("/srv/files", "../../etc/passwd") == "/srv/files/../../etc/passwd"
for p in ("../../etc/passwd", "/etc/passwd", "sub/../../x"):
    try:
        safe_path("/srv/files", p); raise AssertionError(p)
    except ValueError:
        pass
assert safe_path("/srv/files", "sub/laporan.txt") == "/srv/files/sub/laporan.txt"
# ....// adalah nama direktori literal, ter-canonicalize TETAP di dalam base -> aman
assert safe_path("/srv/files", "....//....//etc/passwd").startswith("/srv/files/")

# Ronde 3: allowlist pemetaan nilai (pola terkuat: input -> pilihan tetap)
PAGES = {"home": "home.html", "about": "about.html"}
def page(name: str) -> str:
    if name not in PAGES: raise ValueError("halaman tidak dikenal")
    return safe_path("/srv/pages", PAGES[name])
assert page("home").endswith("home.html")
try:
    page("../../etc/passwd"); raise AssertionError("harusnya ditolak")
except ValueError:
    pass
print("27 command-lfi: PASS (argv tanpa shell, canonicalization, allowlist)")
