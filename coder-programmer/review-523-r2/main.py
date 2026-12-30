"""Review 523 r2: error budget, timeline insiden, go/no-go, burn-rate alert."""

def main():
    volume, slo, gagal = 4_000_000, 0.9995, 1_800
    budget = round(volume * (1 - slo))
    sisa = budget - gagal
    print(f"error budget total={budget:.0f} request, terpakai={gagal}, sisa={sisa:.0f} ({sisa/budget:.0%})")
    assert budget == 2000 and sisa == 200
    timeline = {
        0: "alert burn-rate berbunyi; IC membuka insiden",
        5: "IC menugaskan pelaksana teknis + komunikasi; status awal ke pengguna",
        15: "pelaksana teknis mengisolasi penyebab; komunikasi update tiap 15 menit",
        30: "mitigasi/rollback diputuskan IC berdasarkan dampak pengguna",
        45: "error rate normal; IC menutup insiden, postmortem dijadwalkan",
    }
    peran = {"Incident Commander": "keputusan + koordinasi",
             "Pelaksana teknis": "diagnosis + mitigasi",
             "Komunikasi": "update pengguna/internal berkala"}
    for menit, aksi in timeline.items():
        print(f"  menit {menit}: {aksi}")
    print("peran:", peran)
    # Sisa 10% budget untuk sisa 30 hari -> rilis berisiko ditunda.
    keputusan = "NO-GO rilis checkout besok" if sisa / budget < 0.25 else "GO"
    print("keputusan:", keputusan,
          "| alternatif: rilis bertahap 1% setelah perbaikan keandalan + freeze fitur berisiko")
    print("postmortem blameless: dampak=1800 request gagal/lambat 45 menit; faktor sistemik=alert "
          "berbasis CPU terlambat + tidak ada burn-rate alert + deploy tanpa canary; action item: "
          "(1) burn-rate alert 1j/6j, pemilik SRE, 7 hari; (2) canary 5% wajib, pemilik platform, 14 hari; "
          "(3) runbook error-rate diuji game-day, pemilik IC rota, 30 hari")
    # Burn rate: konsumsi budget relatif laju yang diizinkan.
    burn_1j = (1800 / 4_000_000) / (1 - slo)  # kasar untuk jendela insiden
    print(f"burn-rate alert: jendela 1 jam (cepat, page) + 6 jam (konfirmasi) — kombinasi "
          f"menangkap insiden nyata tanpa page karena lonjakan sesaat; CPU saja tidak mengukur "
          f"dampak pengguna. Rasio kasar insiden={burn_1j:.2f}x budget-rate")
    assert keputusan.startswith("NO-GO")
    print("PASS 523-r2: budget 2000, sisa 200 (10%), NO-GO beralasan, alert gejala pengguna")

if __name__ == "__main__":
    main()
