"""476 Optimasi biaya cloud: tandai pemborosan, hitung hemat+risiko, guardrail."""

# (nama, biaya/bln USD, cpu% rata2, tag, catatan)
resources = [
    ("vm-dev-lama",        120, 2,  "dev",  "idle 60 hari"),
    ("disk-snapshot-2024",  45, 0,  "dev",  "snapshot yatim"),
    ("vm-prod-api",        300, 68, "prod", "layanan utama"),
    ("vm-staging-besar",   200, 8,  "staging", "oversized, bisa turun 1 kelas"),
    ("backup-prod",         60, 0,  "prod", "backup wajib"),
    ("ip-publik-nganggur",  15, 0,  "dev",  "tidak terpasang"),
]
def rekomendasi(r):
    nama, biaya, cpu, tag, catatan = r
    if tag == "prod":
        return None  # guardrail: prod/backup tidak dimatikan demi hemat
    if cpu < 5:
        return (nama, biaya, "matikan/hapus", "rendah")
    if cpu < 15:
        return (nama, biaya // 2, "turun kelas 50%", "sedang: uji beban puncak dulu")
    return None

rekom = [x for x in (rekomendasi(r) for r in resources) if x]
total_hemat = sum(x[1] for x in rekom)
for nama, hemat, aksi, risiko in rekom:
    print(f"- {nama}: {aksi}, hemat ${hemat}/bln, risiko {risiko}")
assert len(rekom) >= 3, "minimal 3 pemborosan ditandai"
# 120 + 45 + 100 (staging separuh) + 15 = 280
assert total_hemat == 280
nama_rekom = {x[0] for x in rekom}
assert "vm-prod-api" not in nama_rekom and "backup-prod" not in nama_rekom, "guardrail prod/backup"
print(f"Total hemat ${total_hemat}/bln tanpa menyentuh prod/backup")
print("OK 476")
