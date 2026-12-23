"""475 r3: tabletop error budget hampir habis saat checkout error."""
import pathlib
HERE = pathlib.Path(__file__).parent
total_request, slo = 2_000_000, 0.999
budget = total_request * (1 - slo)
terpakai, sisa = 1_700, budget - 1_700
laju_gagal_per_menit = 600 * 0.05
menit_habis = sisa / laju_gagal_per_menit
assert abs(budget - 2_000) < 1e-6 and abs(sisa - 300) < 1e-6 and laju_gagal_per_menit == 30
assert abs(menit_habis - 10) < 1e-9
print(f"budget {budget:.0f}, terpakai {terpakai}, sisa {sisa:.0f}; "
      f"gagal {laju_gagal_per_menit:.0f}/menit -> habis ~{menit_habis:.0f} menit")
rencana = [
    "Severity SEV-2: 5% checkout gagal = dampak pengguna nyata; sisa budget 300 (15%)",
    "Hipotesis utama: rilis versi baru (error mulai 5 mnt setelah deploy, hanya endpoint baru)",
    "Cek cepat 1: bandingkan error rate versi baru vs lama per endpoint",
    "Cek cepat 2: log/trace error checkout versi baru + status feature flag",
    "Keputusan: rollback / matikan feature flag / alihkan trafik ke versi lama SEKARANG,",
    "tanpa menunggu akar penyebab sempurna; pemicu: error terkonsentrasi di versi baru",
    "Kriteria pulih: error rate < 0,1% dan p95 normal selama 30 menit pengamatan",
]
status = ("Sebagian pelanggan mengalami kegagalan saat checkout sejak beberapa menit "
          "setelah pembaruan layanan pagi ini. Kami sedang mengembalikan layanan ke "
          "versi sebelumnya untuk menghentikan dampaknya. Penyebab pasti masih kami "
          "selidiki dan belum dapat kami pastikan. Pembaruan berikutnya dalam 15 menit.")
kalimat = [k for k in status.split(". ") if k.strip()]
assert len(kalimat) <= 5
dok = "# Tabletop insiden checkout\n\n"
dok += f"Budget = 2.000.000 x 0,1% = {budget:.0f}; sisa {sisa:.0f}; habis ~{menit_habis:.0f} menit pada 30 gagal/menit.\n\n"
dok += "\n".join("- " + r for r in rencana) + f"\n\nStatus stakeholder: {status}\n"
dok += "\nTanpa menurunkan SLO, mematikan alert, atau menyalahkan pen-deploy.\n"
(HERE / "tabletop-checkout.md").write_text(dok)
print("SEV-2, rollback tanpa menunggu akar penyebab, status", len(kalimat), "kalimat")
print("475 r3 OK")
