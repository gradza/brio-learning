"""Triase lonjakan tagihan +35% tanpa mengorbankan SLA (stdlib).

A API prod $240 p95 CPU35/mem40 stabil; B worker dev $180 jam kerja;
C DB prod $500 p95 CPU78 sensitif latensi; D snapshot $90 idle 90 hari.
"""

def schedule_saving(cost, used_h=40):
    return round(cost * (168 - used_h) / 168, 2)


def triage():
    return [
        # nama, tindakan, hemat, justifikasi ringkas
        ("A API produksi", "right-sizing turun 1 tier bertahap", 60.00,
         "p95 CPU 35% & memori 40% stabil: tier lebih kecil masih menyisakan "
         "headroom; asumsi hemat 25% dari $240, divalidasi bertahap"),
        ("B worker development", "penjadwalan mati di luar jam kerja",
         schedule_saving(180), "hanya dipakai Sen-Jum 09.00-17.00 (40/168 jam)"),
        ("C database produksi", "dipertahankan", 0.00,
         "p95 CPU 78% dan sensitif latensi: mengecilkan mengancam SLA"),
        ("D snapshot lama", "penghapusan setelah verifikasi backup", 90.00,
         "tidak dipakai 90 hari, tanpa tag owner; verifikasi bukan satu-satunya salinan"),
    ]


GUARDRAILS = {
    "A": ("p95 CPU, p95 latensi, error rate", "CPU p95 > 70% 15 mnt atau error naik",
          "10% trafik dulu 24 jam, lalu penuh", "kembali ke tier lama bila alarm"),
    "B": ("kegagalan job pagi hari", "job gagal karena worker belum menyala",
          "jadwal 1 minggu uji", "nyalakan 24/7 sementara bila ada keluhan"),
    "C": ("p95 CPU & latensi query", "CPU p95 > 85%", "tanpa perubahan",
          "evaluasi tier naik, bukan turun"),
    "D": ("keberhasilan restore uji", "restore gagal", "arsip 7 hari sebelum hapus",
          "pulihkan dari arsip"),
}


def main() -> None:
    rows = triage()
    total = sum(r[2] for r in rows)
    assert schedule_saving(180) == 137.14
    assert total == 60 + 137.14 + 0 + 90  # 287,14
    assert rows[2][1] == "dipertahankan" and rows[2][2] == 0
    assert set(GUARDRAILS) == {"A", "B", "C", "D"}
    for name, action, saving, why in rows:
        print(f"{name}: {action} | hemat ${saving:.2f}/bln | {why}")
        print(f"   guardrail: pantau {GUARDRAILS[name[0]][0]}; alarm {GUARDRAILS[name[0]][1]}; "
              f"validasi {GUARDRAILS[name[0]][2]}; rollback {GUARDRAILS[name[0]][3]}")
    print(f"total hemat perkiraan ${total:.2f}/bln")
    print("OK 508-r3: triase, hitungan, guardrail — assert lulus")


if __name__ == "__main__":
    main()
