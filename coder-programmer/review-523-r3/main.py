"""Review 523 r3: insiden pembayaran, budget terlampaui, rollback vs kapasitas."""

def main():
    budget = round(1_000_000 * (1 - 0.999))
    terpakai = 700 + 400
    sisa = budget - terpakai
    print(f"error budget total={budget}, terpakai sebelum insiden=700, insiden=+400, "
          f"total terpakai={terpakai} ({terpakai/budget:.0%}), sisa={sisa} (kelebihan {-sisa})")
    assert (budget, terpakai, sisa) == (1000, 1100, -100)
    print("tindakan segera: ROLLBACK rilis baru (atau matikan fitur via feature flag bila lebih "
          "cepat) — kegagalan 400/20.000=2% mulai setelah rilis sedangkan CPU/memori normal, "
          "jadi menambah kapasitas tidak menyentuh penyebab; gejala pengguna adalah request "
          "gagal, bukan antrean karena sumber daya habis.")
    print("status pengguna: Sebagian pembayaran gagal diproses selama 30 menit terakhir. "
          "Kami sedang mengembalikan perubahan terakhir yang terkait dan memantau tingkat "
          "keberhasilan pembayaran. Pembayaran yang gagal tidak terdebit dua kali. "
          "Pembaruan berikutnya dalam 30 menit.")
    print("postmortem: kronologi rilis -> error 2% 30 menit -> rollback; faktor kontribusi: "
          "rilis tanpa canary + alert hanya CPU/memori; action item: (1) canary 5% + auto-rollback "
          "error-rate, pemilik platform, 14 hari, verifikasi game-day; (2) burn-rate alert "
          "berbasis request gagal, pemilik SRE, 7 hari, verifikasi insiden simulasi terdeteksi <5 menit.")
    print("kebijakan sisa periode: budget terlampaui -> freeze rilis berisiko sampai periode SLO "
          "berikutnya, hanya perbaikan keandalan/keamanan yang boleh rilis dengan canary.")
    print("PASS 523-r3: budget 1000, terpakai 1100 (110%), rollback beralasan data")

if __name__ == "__main__":
    main()
