"""Review 525 r3: insiden canary v1.5 — ambang, rollback, rencana promosi ulang."""
BASE = {"akurasi": 91.0, "psi": 0.07, "p95": 180, "error": 0.4}
HARI = [(1, 90.2, 0.12, 210, 0.5), (2, 87.5, 0.26, 340, 1.8), (3, 86.8, 0.29, 360, 2.1)]

def main():
    print("hari | akurasi (turun) | PSI | p95 | error | ambang dilanggar")
    turun_berturut = 0
    for hari, acc, psi, p95, err in HARI:
        turun = round(BASE["akurasi"] - acc, 1)
        turun_berturut = turun_berturut + 1 if turun > 3 else 0
        langgar = []
        if turun > 3: langgar.append(f"akurasi turun {turun} poin (>3)")
        if p95 > 300: langgar.append(f"p95 {p95}ms (>300)")
        if psi > 0.20: langgar.append(f"PSI {psi} (>0,20 investigasi drift)")
        print(f"{hari} | {acc}% (-{turun}) | {psi} | {p95}ms | {err}% | {'; '.join(langgar) or '-'}")
    assert turun_berturut == 2  # hari 2 dan 3 berturut-turut
    print("\nKEPUTUSAN: ROLLBACK ke v1.4. Bukti: akurasi turun >3 poin dua hari berturut-turut "
          "(3,5 lalu 4,2), p95 340/360ms melewati 300ms, PSI 0,26/0,29 melewati 0,20, "
          "error naik 0,4% -> 2,1%. Promosi/tahan tidak dapat dipertahankan dari data ini.")
    print("catatan insiden: model v1.5, data latih v12, commit a3f91c, canary 10%. "
          "Hipotesis drift/performa: PSI naik bersama akurasi turun -> distribusi fitur produksi "
          "bergeser dari data latih v12. Hipotesis operasional: p95 dan error naik bersamaan -> "
          "rilis menambah beban/latensi (fitur baru mahal atau resource kurang), terpisah dari drift.")
    print("rencana: periksa pipeline fitur (sumber PSI), kumpulkan label terbaru, uji kandidat "
          "secara shadow tanpa melayani pengguna. Kriteria promosi ulang kuantitatif: akurasi "
          "shadow >=90,0% (turun <=1 poin dari baseline) selama 3 hari, PSI <=0,10, p95 <=220ms, "
          "error <=0,6%, lalu canary 10% diulang dengan ambang rollback yang sama.")
    print("PASS 525-r3")

if __name__ == "__main__":
    main()
