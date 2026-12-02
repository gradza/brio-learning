#!/usr/bin/env python3
"""L16 — CVSS 4.0 dengan pustaka `cvss` (pip, terverifikasi) + kalkulator resmi
sebagai rujukan (NVD/FIRST — tidak bisa dibuka tanpa browser, jadi skor
dihitung lokal dengan pustaka yang mengimplementasikan spesifikasi FIRST).

Ronde 1: 3 temuan lab (stored XSS, BOLA, IDOR) — vektor + skor + alasan
  tiap metrik (AV/PR/UI/dampak).
Ronde 2: satu temuan, asumsi berbeda -> rentang skor (analis A vs B) +
  rekonsiliasi triager.
Ronde 3: 3 temuan lagi + CVSS vs tabel severity program (konteks bisnis
  mengubah severity meski CVSS sama).
"""
from cvss import CVSS4

FINDINGS_R1 = [
    ("Stored XSS (lab L11)", "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N",
     "AV:N (lewat jaringan) PR:N (tanpa akun) UI:A (korban buka halaman) VC/VI/VA:H (sesi korban)"),
    ("BOLA baca profil (lab L13)", "CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N",
     "AV:N PR:L (butuh akun user biasa — token valid) UI:N (tanpa interaksi korban) VC:H (data orang lain)"),
    ("IDOR baca pesanan (lab L12)", "CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N",
     "AV:N PR:L UI:N VC:L (satu pesanan per ID — dampak terbatas per objek)"),
]

FINDINGS_R3 = [
    ("Reflected XSS (butuh klik)", "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:N/SC:N/SI:N/SA:N"),
    ("BFLA promote ke admin (lab L13)", "CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"),
    ("Self-XSS (korban menempel sendiri)", "CVSS:4.0/AV:N/AC:H/AT:N/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N"),
]

# Tabel severity program fiktif (konteks bisnis) — dipakai Ronde 3.
PROGRAM_SEVERITY = {
    # (cvss_label, konteks) -> severity program
    ("High", "data pelanggan + pembayaran"): "Critical (program)",
    ("High", "blog statis tanpa data pengguna"): "Medium (program)",
    ("Medium", "data pelanggan + pembayaran"): "High (program)",
}


def score(vector):
    v = CVSS4(vector)
    return v.scores()[0], v.severity


if __name__ == "__main__":
    print("== RONDE 1: tiga temuan lab ==")
    for name, vec, why in FINDINGS_R1:
        s, sev = score(vec)
        print(f"  {name}\n    {vec}\n    -> {s} ({sev}) | {why}")
    # Verifikasi contoh dari codeExample L16: harus 8.6 High.
    s, sev = score("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N")
    assert (s, sev) == (8.6, "High"), (s, sev)
    print("  verifikasi codeExample L16: 8.6 High — COCOK")

    print("== RONDE 2: satu temuan, asumsi berbeda ==")
    variants = [
        ("Analis A (UI:A, PR:N) — korban klik link", "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"),
        ("Analis B (UI:N, PR:N) — XSS tereksekusi otomatis tanpa klik", "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"),
        ("Analis C (UI:A, PR:L) — butuh akun penyerang", "CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"),
    ]
    scores = []
    for label, vec in variants:
        s, sev = score(vec)
        scores.append(s)
        print(f"  {label}: {s} ({sev})")
    print(f"  rentang: {min(scores)}–{max(scores)} — triager memilih skenario yang "
          f"TERBUKTI di lab: stored XSS L11 dieksekusi otomatis saat admin membuka "
          f"halaman (UI:N) -> skor {scores[1]}; UI:A hanya bila butuh klik.")
    assert scores[1] > scores[0] > scores[2], "urutan skor harus B > A > C"

    print("== RONDE 3: CVSS vs severity program ==")
    for name, vec in FINDINGS_R3:
        s, sev = score(vec)
        print(f"  {name}: {s} ({sev})")
    s_stored, _ = score(FINDINGS_R1[0][1])
    print(f"  Stored XSS {s_stored} (High) di konteks 'data pelanggan + pembayaran' -> "
          f"{PROGRAM_SEVERITY[('High', 'data pelanggan + pembayaran')]}")
    print(f"  Stored XSS {s_stored} (High) di konteks 'blog statis tanpa data pengguna' -> "
          f"{PROGRAM_SEVERITY[('High', 'blog statis tanpa data pengguna')]}")
    print("  Kesimpulan: skor CVSS sama, severity program berbeda — CVSS mengukur "
          "keparahan teknis, program menambahkan konteks bisnis.")
    print("== selesai, exit 0 ==")
