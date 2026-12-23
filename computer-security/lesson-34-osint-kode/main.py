"""OSINT kode: deteksi secret di repo lokal (gitleaks mini) + dork pasif, tanpa memakai kredensial."""
import re

PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "generic_secret": re.compile(r"(?i)(api[_-]?key|client[_-]?secret|password)\s*[:=]\s*['\"]([^'\"]{8,})['\"]"),
}
PLACEHOLDER = ("example", "placeholder", "your-", "xxxx", "changeme", "dummy", "fake", "test")

def scan(files: dict[str, str]) -> list[dict]:
    hits = []
    for path, text in files.items():
        for i, line in enumerate(text.splitlines(), 1):
            for kind, rx in PATTERNS.items():
                m = rx.search(line)
                if m and not any(p in line.lower() for p in PLACEHOLDER):
                    hits.append({"file": path, "line": i, "kind": kind,
                                 "redacted": line.strip().split("=")[0].split(":")[0] + "=[REDACTED]"})
    return hits

def dorks(org: str) -> list[str]:
    assert re.fullmatch(r"[A-Za-z0-9-]{1,39}", org), "org harus nama akun, bukan URL/query bebas"
    return [f'org:{org} filename:.env "AWS_SECRET_ACCESS_KEY"',
            f'org:{org} extension:pem "BEGIN PRIVATE KEY"',
            f'org:{org} "api_key" extension:js',
            f'org:{org} filename:config.json "AKIA"',
            f'org:{org} path:.github/workflows "secrets."']

# Ronde 1: repo lokal contoh — secret palsu-format terdeteksi, placeholder tidak
repo = {".env": "AWS_ACCESS_KEY_ID=[SECRET-REDACTED]\nDEBUG=true",
        "deploy/key.pem": "-----BEGIN PRIVATE KEY-----\nMIIB...",
        "app.js": "const api_key = 'sk-live-9f8e7d6c5b4a';",
        "README.md": "api_key = 'your-api-key-here'  # contoh"}
hits = scan(repo)
kinds = {x["kind"] for x in hits}
assert kinds == {"private_key", "generic_secret"}, hits   # AKIA...EXAMPLE = placeholder, disaring
assert all("sk-live" not in x["redacted"] for x in hits)

# Ronde 2: riwayat lama tetap temuan (file dihapus di HEAD bukan berarti aman)
history = {"commit-lama:.env": "password = 'S3cretNyata123!'"}
assert scan(history)[0]["kind"] == "generic_secret"

# Ronde 3: 5 dork pasif ter-scope org; etika: catat konteks + lapor + rotasi, JANGAN login/uji kunci
qs = dorks("contoh-org")
assert len(qs) == 5 and all(q.startswith("org:contoh-org") for q in qs)
try:
    dorks("https://github.com/x"); raise AssertionError
except AssertionError as e:
    assert "org harus" in str(e)
print("34 OSINT kode: scan secret lokal + redaksi + 5 dork ter-scope, tanpa memakai kredensial OK")
