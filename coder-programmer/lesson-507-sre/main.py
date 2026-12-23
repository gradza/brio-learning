"""507: simulasi insiden checkout lambat - SLI/SLO, mitigasi, postmortem."""
import pathlib
HERE = pathlib.Path(__file__).parent
# SLI: proporsi checkout berhasil < 1 detik. SLO: 99,5% per 30 hari.
total, gagal, lambat = 100_000, 800, 2_200
sli = (total - gagal - lambat) / total
slo = 0.995
budget = total * (1 - slo)
print(f"SLI={sli:.3%} SLO={slo:.1%} budget gagal/lambat diizinkan={budget:.0f}, aktual={gagal+lambat}")
assert sli < slo and gagal + lambat > budget     # SLO terancam -> alert SRE
dok = f"""# Insiden Checkout Lambat 507

SLI: proporsi checkout berhasil dalam <1 detik = {sli:.2%} (jendela simulasi).
SLO: 99,5% per 30 hari. Error budget {budget:.0f} dari {total:,} request;
aktual gagal+lambat {gagal+lambat:,}, budget terlampaui.

Mitigasi: (1) rollback rilis terakhir yang berkorelasi dengan lonjakan p95;
(2) naikkan replika checkout + batasi retry klien agar tidak memperparah;
(3) aktifkan mode degradasi: matikan rekomendasi non-kritis di checkout.

Pesan status: "Sebagian pengguna mengalami checkout lambat/gagal sejak
pukul ini. Tim sedang menangani dan akan memperbarui status dalam 30 menit.
Data pembayaran yang sudah terkonfirmasi tetap aman."

Postmortem tanpa menyalahkan:
- Garis waktu, dampak pengguna, deteksi (alert % checkout gagal vs SLO).
- Faktor penyebab sistemik: tidak ada load test jalur checkout baru,
  retry tanpa backoff memperparah antrean.
- Tindakan perbaikan 1: alert burn-rate SLO + dashboard per versi rilis.
- Tindakan perbaikan 2: uji beban checkout di CI dan batas retry+backoff.
"""
(HERE/"insiden-checkout.md").write_text(dok)
print("alert selaras SRE: % checkout gagal mengancam SLO, bukan sekadar CPU tinggi")
print("507 OK")
