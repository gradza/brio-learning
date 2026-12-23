# 443 Secrets Management (review ronde 3) - simulasi, tanpa secret asli.
# Penjelasan: secret per lingkungan+layanan, hak minimum, umur singkat, pemilik jelas;
# rotasi dua versi aktif; ambil saat runtime, samarkan log, gagal aman bila kedaluwarsa.
MATRIKS = {  # job: (secret, hak, umur_menit, pemilik)
 "build": ("artifact-staging-read", "read-only", 15, "tim platform"),
 "deploy-staging": ("deploy-staging", "write layanan staging", 15, "tim platform"),
 "deploy-prod": ("deploy-prod", "write layanan target prod", 15, "tim platform"),
}
def ambil_secret(job, lingkungan, versi_aktif, kedaluwarsa=False):
    secret, hak, umur, pemilik = MATRIKS[job]
    if lingkungan not in secret: return None, "DITOLAK: secret lingkungan lain"
    if kedaluwarsa: return None, "GAGAL AMAN: secret kedaluwarsa, job berhenti"
    return f"***{secret} v{versi_aktif}***", f"diambil runtime, log disamarkan, hak {hak}, {umur}m, pemilik {pemilik}"
# rotasi dua versi: v1 aktif -> terbitkan v2 -> terima dua-duanya -> verifikasi audit -> cabut v1
versi_diterima = {1}; versi_diterima.add(2)
assert ambil_secret("deploy-prod", "prod", 2)[0] and versi_diterima == {1, 2}
versi_diterima.discard(1); assert versi_diterima == {2}
skenario = {
 "secret staging bocor": "cabut+rotasi staging saja; prod tak tersentuh krn secret terpisah",
 "build coba akses prod": ambil_secret("build", "prod", 2)[1],
 "rotasi saat traffic tinggi": "dua versi diterima selama transisi, tanpa downtime",
}
for k, v in skenario.items(): print(f"{k}: {v}")
assert "DITOLAK" in skenario["build coba akses prod"]
assert ambil_secret("build", "staging", 2, kedaluwarsa=True)[0] is None
print("443 r3 PASS: matriks hak minimum, rotasi dua versi, 3 skenario terdokumentasi")
