"""Etika disclosure: state machine coordinated disclosure + linter draf laporan (lab lokal)."""

# Kronologi temuan fiktif di lab: (hari, peristiwa)
TIMELINE = [
    (0, "ditemukan"),
    (0, "dilaporkan_kanal_resmi"),
    (3, "vendor_merespons"),
    (45, "patch_terkonfirmasi"),
    (46, "izin_publikasi_tertulis"),
    (47, "writeup_publik"),
]

def boleh_publikasi(events):
    """Publikasi hanya setelah izin tertulis DAN patch terkonfirmasi."""
    done = {e for _, e in events}
    return "izin_publikasi_tertulis" in done and "patch_terkonfirmasi" in done

def langkah_eskalasi(hari_sejak_lapor, vendor_merespons, tenggat_program=90):
    """Eskalasi sopan via platform setelah tenggat program; tidak pernah bocorkan."""
    if vendor_merespons:
        return "tunggu_perbaikan"
    if hari_sejak_lapor < tenggat_program:
        return "follow_up_sopan_kanal_resmi"
    return "eskalasi_platform_bukan_bocorkan"

DRAFT_BAIK = {
    "aset_in_scope": "https://contoh-lab.local",
    "reproduksi_minimal": "login akun lab, ubah id profil sendiri, respons 200",
    "dampak": "data profil pengguna lain terbaca",
    "pernyataan": "tidak mengunduh data pengguna; tidak publikasi sebelum izin tertulis",
}
FRASA_TERLARANG = ["bayar atau", "saya bocorkan", "publikasikan besok", "jual ke"]

def lint_draft(draft, teks_tambahan=""):
    wajib = ["aset_in_scope", "reproduksi_minimal", "dampak", "pernyataan"]
    masalah = [f"kurang:{k}" for k in wajib if not draft.get(k)]
    teks = (str(draft) + teks_tambahan).lower()
    masalah += [f"pemerasan:{f}" for f in FRASA_TERLARANG if f in teks]
    return masalah

# Ronde 1: urutan etis — lapor dulu, publikasi paling akhir dan hanya berizin
assert [e for _, e in TIMELINE].index("dilaporkan_kanal_resmi") < \
       [e for _, e in TIMELINE].index("writeup_publik")
assert boleh_publikasi(TIMELINE) is True
assert boleh_publikasi(TIMELINE[:4]) is False          # patch saja belum cukup
assert boleh_publikasi([(0, "ditemukan")]) is False     # temuan saja: jangan publikasi

# Ronde 2: vendor diam — follow-up sopan, lewat tenggat eskalasi platform, bukan bocor
assert langkah_eskalasi(10, False) == "follow_up_sopan_kanal_resmi"
assert langkah_eskalasi(120, False) == "eskalasi_platform_bukan_bocorkan"
assert langkah_eskalasi(120, True) == "tunggu_perbaikan"
assert langkah_eskalasi(45, False, tenggat_program=30) == "eskalasi_platform_bukan_bocorkan"

# Ronde 3: linter draf — draf baik lolos; pemerasan & field hilang tertangkap
assert lint_draft(DRAFT_BAIK) == []
assert lint_draft(DRAFT_BAIK, "bayar atau saya bocorkan") != []
assert lint_draft({"aset_in_scope": "x"}) != []
print("57 etika-disclosure: lapor dulu, publikasi hanya berizin+patch, eskalasi platform, anti-pemerasan OK")
