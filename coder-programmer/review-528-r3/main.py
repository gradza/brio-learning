"""Review 528 r3: audit + penyelamatan runbook ambigu (simulasi pembaca sendiri)."""
ASLI = "Restart service bila perlu, lalu periksa konfigurasinya dan pastikan sistem normal secepatnya."
AMBIGU = ["bila perlu (tanpa kriteria)", "periksa konfigurasinya (berkas apa? nilai apa?)",
          "pastikan sistem normal (normal = apa yang teramati?)", "secepatnya (batas waktu?)"]
BARU = """Tujuan: service kembali healthy, teramati dari health check.
Kondisi awal yang dicek: jalankan `curl -s localhost:8080/health`.
Jika health check gagal dua kali berturut-turut (jeda 30 detik): jalankan
`systemctl restart app`, lalu ulangi health check tiap 30 detik.
Bukti berhasil: health check mengembalikan {"status":"healthy"} dalam 2 menit.
Jika tidak healthy dalam 2 menit, atau restart kedua juga gagal: berhenti,
jangan restart lagi, eskalasikan ke on-call dengan output health check,
waktu restart, dan 50 baris log terakhir (`journalctl -u app -n 50`)."""

def main():
    print("asli :", ASLI)
    print("asumsi tersembunyi/ambigu:", "; ".join(AMBIGU))
    print("\ntulis ulang:\n" + BARU)
    for wajib in ("Jika health check gagal dua kali", "dalam 2 menit", "eskalasikan ke on-call",
                  "Bukti berhasil"):
        assert wajib in BARU, wajib
    # Simulasi pembaca tanpa penjelasan lisan (jujur: simulasi sendiri, bukan rekan nyata):
    titik_berhenti = ["'normal' tidak terdefinisi -> diperbaiki jadi status healthy teramati",
                      "'bila perlu' tanpa ambang -> diperbaiki jadi gagal 2x berturut-turut"]
    print("\ntitik berhenti pada simulasi pembaca:", titik_berhenti)
    print("pertanyaan diagnostik mentor sebelum memberi jawaban: (1) gejala persis apa yang "
          "teramati dan sejak kapan? (2) apa yang berubah terakhir sebelum gejala muncul? "
          "(3) pemeriksaan apa yang sudah dicoba dan apa hasil teramatinya?")
    print("PASS 528-r3: kriteria teramati, cabang jika-maka, batas eskalasi, bukti keberhasilan")

if __name__ == "__main__":
    main()
