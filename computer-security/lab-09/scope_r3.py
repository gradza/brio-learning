#!/usr/bin/env python3
"""L9 Ronde 3 — Keputusan triase berbasis scope + perubahan scope di tengah jalan.

Lima temuan hipotetis (semua fiktif, program contoh-lab) dinilai:
LAPOR / TOLAK (out-of-scope) / PASIF-SA JA (temuan terlihat pasif, tidak diuji
lebih dalam) / TOLAK (tidak memenuhi syarat dampak).
Lalu skenario: program mempersempit scope di tengah perburuan (api dikeluarkan)
— temuan yang sudah dikerjakan sebelum perubahan vs sesudahnya.
"""
from scope_r1 import classify

FINDINGS = [
    # (id, aset, temuan, keputusan, alasan)
    ("F1", "app.contoh-lab.com", "Stored XSS di komentar, dieksekusi di akun korban",
     "LAPOR", "in-scope via wildcard; dampak diterima (pengambilalihan akun)"),
    ("F2", "blog.contoh.com", "Reflected XSS di parameter pencarian",
     "TOLAK", "aset tercantum out-of-scope; tidak boleh diuji lebih dalam"),
    ("F3", "cdn.pihak-ketiga.net", "Kredensial AWS terlihat di respons error publik (tanpa request aktif, terlihat saat browsing biasa)",
     "PASIF-SAJA", "layanan pihak ketiga out-of-scope; temuan terlihat pasif -> ikuti prosedur program, jangan uji/eksploitasi"),
    ("F4", "api.contoh-lab.com", "Header keamanan X-Frame-Options hilang, tanpa dampak yang bisa dibuktikan",
     "TOLAK", "in-scope tapi dampak tidak memenuhi syarat (header hilang saja)"),
    ("F5", "shop.contoh-lab.com", "IDOR: pesanan user lain bisa dibaca dengan menukar ID",
     "LAPOR", "in-scope via wildcard; dampak diterima (kebocoran data)"),
]

SCOPE_CHANGE = {
    "perubahan": "Program menghapus api.contoh-lab.com dari scope pada 23 Nov 12:00 WIB",
    "kasus": [
        ("T1", "api.contoh-lab.com", "BOLA ditemukan & dilaporkan 11:00 WIB (SEBELUM perubahan)",
         "TETAP VALID", "temuan dibuat saat aset masih in-scope; laporan sudah masuk"),
        ("T2", "api.contoh-lab.com", "BOLA baru ditemukan 13:00 WIB (SESUDAH perubahan), pengujian dimulai 12:30 WIB",
         "TOLAK + BERHENTI", "pengujian dilakukan setelah aset keluar scope — pelanggaran aturan"),
        ("T3", "api.contoh-lab.com", "Bukti lama (11:00) dipakai untuk klaim temuan baru yang berbeda",
         "TOLAK", "temuan baru butuh pengujian baru, dan aset sudah out-of-scope"),
    ],
}

if __name__ == "__main__":
    print("=== Keputusan triase 5 temuan ===")
    for fid, asset, finding, decision, why in FINDINGS:
        print(f"{fid} [{classify(asset):13s}] {asset:22s} {finding}")
        print(f"    -> {decision}: {why}")
    print()
    print("=== Perubahan scope tengah jalan ===")
    print(SCOPE_CHANGE["perubahan"])
    for tid, asset, desc, decision, why in SCOPE_CHANGE["kasus"]:
        print(f"{tid} {desc}\n    -> {decision}: {why}")
    # Verifikasi otomatis: keputusan konsisten dengan klasifikasi scope.
    assert classify("app.contoh-lab.com") == "IN-SCOPE"
    assert classify("blog.contoh.com") == "OUT-OF-SCOPE"
    assert classify("cdn.pihak-ketiga.net") == "OUT-OF-SCOPE"
    print("\nKonsistensi keputusan vs klasifikasi scope: OK")
