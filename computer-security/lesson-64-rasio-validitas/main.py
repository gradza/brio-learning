"""Rasio validitas & reputasi: hitung, diagnosis penyebab turun, follow-up sopan (lab lokal)."""

def rasio_validitas(laporan):
    """laporan: daftar status 'valid'/'duplikat'/'tidak_valid'/'informatif'."""
    if not laporan:
        return 0.0
    return laporan.count("valid") / len(laporan)

def sehat(laporan, target=0.70):
    return rasio_validitas(laporan) >= target

def diagnosis(laporan):
    """Penyebab rasio turun yang bisa diperbaiki sebelum submit berikutnya."""
    saran = []
    if laporan.count("duplikat"):
        saran.append("cek duplikat/disclosure sebelum submit")
    if laporan.count("informatif"):
        saran.append("tuntut dampak keamanan konkret, bukan temuan informatif")
    if laporan.count("tidak_valid"):
        saran.append("validasi ulang di lab/in-scope + reproduksi eksak")
    return saran

FRASA_KASAR = ["segera balas", "saya bocorkan", "triager bodoh", "setiap jam"]

def lint_followup(teks, hari_sejak_pesan_terakhir):
    masalah = [f"kasar:{f}" for f in FRASA_KASAR if f in teks.lower()]
    if hari_sejak_pesan_terakhir < 7:
        masalah.append("terlalu_sering: beri triager waktu wajar")
    if "terima kasih" not in teks.lower():
        masalah.append("tanpa_salam_sopan")
    return masalah

# Ronde 1: hitung rasio — 7/10 = 70% sehat, 5/10 tidak
assert rasio_validitas(["valid"] * 7 + ["duplikat", "informatif", "tidak_valid"]) == 0.7
assert sehat(["valid"] * 7 + ["duplikat"] * 3) is True
assert sehat(["valid"] * 5 + ["duplikat"] * 5) is False
assert rasio_validitas([]) == 0.0

# Ronde 2: diagnosis — tiap jenis penolakan memetakan perbaikan konkret
d = diagnosis(["valid", "duplikat", "informatif", "tidak_valid"])
assert len(d) == 3 and diagnosis(["valid"] * 10) == []

# Ronde 3: komunikasi triager — sopan+jarang lolos; desakan/ancaman tertangkap
baik = "Halo, terima kasih atas triase-nya. Ada info tambahan yang bisa saya berikan untuk reproduksi?"
assert lint_followup(baik, 14) == []
assert lint_followup("Segera balas atau saya bocorkan!", 1) != []
assert lint_followup(baik, 1) != []  # pesan sopan pun jangan tiap hari
print("64 rasio-validitas: 7/10=70% sehat, diagnosis per penolakan, follow-up sopan berjeda OK")
