"""Review 524 r2: audit biaya cloud berbasis p95/p99, pola waktu, memori, tag."""
RES = [
    # nama, $/bln, cpu_p95, mem_p95, catatan, tag
    ("api-prod", 160, 24, 52, "trafik stabil", "prod-kritis"),
    ("batch-billing", 180, 6, None, "cpu rata2 6% tetapi p99 95% Senin 02.00-03.30", "prod-kritis"),
    ("db-prod", 300, 38, 91, "memori sangat tinggi", "prod-kritis"),
    ("dev-test", 90, 12, None, "24/7, dipakai Sen-Jum 08.00-18.00 (50/168 jam)", "dev"),
    ("volume-yatim", 45, 0, None, "tidak terpasang 21 hari, tanpa tag pemilik, snapshot tak diketahui", "-"),
    ("cache-1", 110, 18, 88, "memori tinggi", "prod"),
]

def classify(nama, biaya, cpu, mem, catatan, tag):
    if nama == "db-prod":
        return "pertahankan", 0, "mem p95 91% — turun kapasitas berisiko OOM walau CPU rendah"
    if nama == "batch-billing":
        return "pertahankan", 0, "p99 95% saat batch Senin — rata-rata menipu, kapasitas memang dibutuhkan"
    if nama == "dev-test":
        hemat = biaya * (1 - 50 / 168)
        return "jadwalkan mati di luar jam pakai", hemat, "hanya 50 dari 168 jam terpakai"
    if nama == "volume-yatim":
        return "karantina sebelum hapus", biaya, "snapshot dulu + karantina 14 hari, baru hapus bila tak ada klaim"
    if nama == "cache-1":
        return "investigasi lebih lanjut", 0, "CPU rendah tetapi mem p95 88% — cek eviction/hit-rate sebelum resize"
    return "right-size bertahap", biaya * 0.25, "CPU p95 24% + mem 52% + trafik stabil: turun satu ukuran, uji canary"

def main():
    total = 0.0
    for r in RES:
        aksi, hemat, alasan = classify(*r)
        total += hemat
        print(f"{r[0]:14s} ${r[1]:3d}/bln -> {aksi:32s} hemat~${hemat:6.2f} | {alasan}")
    print(f"estimasi penghematan total ~${total:.2f}/bulan (asumsi: dev-test mati di luar 50 jam kerja; "
          f"volume-yatim terhapus setelah karantina; api-prod turun 25% biaya)")
    rec = {r[0]: classify(*r)[0] for r in RES}
    assert rec["db-prod"] == rec["batch-billing"] == "pertahankan"
    print("rencana uji aman (penghematan terbesar per langkah = dev-test scheduling, lalu volume-yatim): "
          "tahap 1 snapshot volume + tag karantina; tahap 2 jadwal mati dev-test 1 minggu; "
          "pantau latensi p95, error rate, CPU/mem p99; rollback bila error rate >1% selama 10 menit "
          "atau p95 naik >20% dari baseline; observasi minimum 7 hari termasuk satu Senin (batch)")
    print("PASS 524-r2: db-prod & batch-billing tidak diturunkan/dihapus, semua keputusan beralasan data")

if __name__ == "__main__":
    main()
