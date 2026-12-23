"""475 r2: insiden checkout - error budget, severity, timeline, status update."""
import pathlib
HERE = pathlib.Path(__file__).parent
slo, hari, trafik_hari = 0.999, 30, 1_000_000
total = hari * trafik_hari
budget_gagal = total * (1 - slo)              # request gagal yang diizinkan
assert total == 30_000_000 and abs(budget_gagal - 30_000) < 1
error_rate_insiden = 0.04
gagal_per_hari = trafik_hari * error_rate_insiden
jam_habis = budget_gagal / gagal_per_hari * 24
burn = error_rate_insiden / (1 - slo)          # 40x laju normal yang diizinkan
assert gagal_per_hari == 40_000 and abs(jam_habis - 18) < 0.01 and abs(burn - 40) < 0.01
print(f"budget 30 hari: {budget_gagal:,.0f} request gagal dari {total:,}")
print(f"error 4% = {gagal_per_hari:,.0f} gagal/hari, burn rate {burn:.0f}x, budget habis ~{jam_habis:.0f} jam")
# Severity dari dampak pengguna: 4% checkout gagal + p95 2,5d (dari 300ms) = SEV-2
# (bukan SEV-1 karena 96% masih berhasil; CPU DB normal tidak menurunkan severity).
severity = "SEV-2"
timeline = [
    "19.10 alert error rate 4% + p95 2,5d terkonfirmasi (10 mnt setelah rilis)",
    "19.12 incident commander ditunjuk; bekukan rilis lain; cek dashboard per versi",
    "19.15 bandingkan error versi baru vs lama; CPU DB normal -> bukan saturasi DB",
    "19.18 bukti: error terkonsentrasi di versi baru -> keputusan ROLLBACK",
    "19.20 rollback dimulai; status update pertama terkirim",
    "19.25 verifikasi error rate turun ke ~0,1% dan p95 < 400ms; pantau 30 mnt",
]
status1 = ("Sebagian pengguna mengalami kegagalan checkout sejak 19.10 WIB. "
           "Tim sedang menangani; penyebab pasti belum terkonfirmasi. Pembaruan berikutnya 19.30.")
status2 = ("Mitigasi selesai: layanan dikembalikan ke versi sebelumnya dan tingkat "
           "kegagalan checkout kembali normal. Pemantauan berlanjut; laporan menyusul.")
assert "belum terkonfirmasi" in status1  # tidak mengklaim penyebab sebelum terbukti
dok = "# Insiden checkout\n\nSeverity: " + severity + "\n\n" + "\n".join("- " + t for t in timeline)
dok += f"\n\nBudget: {budget_gagal:,.0f} gagal/30 hari; habis ~{jam_habis:.0f} jam pada error 4%.\n"
dok += f"\nStatus 1: {status1}\n\nStatus 2: {status2}\n"
(HERE / "insiden-checkout.md").write_text(dok)
print(severity, "| keputusan rollback berdasar error terkonsentrasi di versi baru")
print("475 r2 OK")
