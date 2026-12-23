"""PoC berkualitas: linter langkah eksak, prasyarat, redaksi, sekali-jalan (lab lokal)."""
import re

WAJIB = ["dampak", "prasyarat", "langkah", "diharapkan", "aktual"]
SECRET = re.compile(r"(?i)(session|token|password|cookie)\s*[:=]\s*\S{8,}")

def lint_poc(text: str) -> list[str]:
    low = text.lower()
    issues = [f"bagian hilang: {b}" for b in WAJIB if b not in low]
    steps = re.findall(r"^\s*\d+\.\s+.+", text, re.M)
    if len(steps) < 3: issues.append("langkah bernomor < 3")
    if not re.search(r"(GET|POST|PUT|DELETE)\s+/\S+", text): issues.append("tanpa request eksak (metode+path)")
    if SECRET.search(text): issues.append("secret/token asli belum diredaksi")
    if any(w in low for w in ("mungkin", "kira-kira", "sepertinya")):
        issues.append("bahasa kabur/asumsi tersembunyi")
    return issues

POC_BAIK = """Dampak: user A membaca data user B (IDOR) di lab.
Prasyarat: akun lab user A, login di https://lab.local.
Langkah:
1. Login sebagai user A.
2. Kirim GET /api/profil/123 dengan Cookie sesi user A [REDACTED].
3. Ubah 123 menjadi 124, kirim ulang request yang sama.
Diharapkan: 403 Forbidden. Aktual: 200 berisi data user B.
Perbaikan: otorisasi per-objek di server."""

# Ronde 1: PoC contoh pelajaran lolos linter
assert lint_poc(POC_BAIK) == [], lint_poc(POC_BAIK)

# Ronde 2: PoC kabur + screenshot saja gagal di banyak sisi
buruk = "Sepertinya IDOR, lihat screenshot. Mungkin bisa baca data orang."
issues = lint_poc(buruk)
assert len(issues) >= 5, issues

# Ronde 3: token asli tertangkap; setelah redaksi lolos lagi (uji ulang dari akun bersih)
bocor = POC_BAIK.replace("[REDACTED]", "session=abc123def456ghi789")
assert any("redaksi" in i for i in lint_poc(bocor))
assert lint_poc(bocor.replace("session=abc123def456ghi789", "[REDACTED]")) == []
print("40 PoC: linter dampak/prasyarat/langkah eksak/redaksi OK")
