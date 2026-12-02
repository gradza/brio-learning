# L9 Putaran 2 (server) — CPU debugger: memori alamat 0-4, register HASIL
# Kuis baru: instruksi TAMBAH sebelum SIMPAN -> hasil salah/tidak dapat diprediksi (indeks 1).

def cpu(instruksi):
    """instruksi: list tuple (op, nilai). Mengembalikan (hasil, jejak)."""
    hasil = None
    jejak = []
    for alamat, (op, nilai) in enumerate(instruksi):
        if op == "SIMPAN":
            hasil = nilai
            arti = f"SIMPAN {nilai} ke HASIL"
        elif op == "KURANG":
            hasil = hasil - nilai
            arti = f"KURANG {nilai} dari HASIL"
        elif op == "KALI":
            hasil = hasil * nilai
            arti = f"KALI HASIL dengan {nilai}"
        elif op == "CETAK":
            arti = f"CETAK HASIL = {hasil}"
        elif op == "BERHENTI":
            arti = "BERHENTI"
        else:
            raise ValueError(op)
        jejak.append((alamat, op, arti, hasil))
        print(f"  alamat {alamat}: fetch {op} | decode: {arti} | execute -> HASIL = {hasil}")
        if op == "BERHENTI":
            break
    return hasil, jejak


print("=== Program asli: (20 - 5) x 2 ===")
prog_asli = [("SIMPAN", 20), ("KURANG", 5), ("KALI", 2), ("CETAK", None), ("BERHENTI", None)]
hasil_asli, _ = cpu(prog_asli)
assert hasil_asli == 30, hasil_asli
print(f"Hasil akhir: {hasil_asli} (sesuai prediksi 30)")

print("\n=== Bug urutan: alamat 1 dan 2 ditukar (KALI dulu, baru KURANG) ===")
prog_bug = [("SIMPAN", 20), ("KALI", 2), ("KURANG", 5), ("CETAK", None), ("BERHENTI", None)]
hasil_bug, _ = cpu(prog_bug)
assert hasil_bug == 35, hasil_bug
print(f"Hasil baru: {hasil_bug} — (20 x 2) - 5 = 35, bukan 30!")

# Kuis: SIMPAN 10, TAMBAH 5, CETAK — jika TAMBAH jalan sebelum SIMPAN, kotak A belum berisi 10
print("\nKUIS: menjalankan TAMBAH sebelum SIMPAN berarti menambah ke kotak yang belum diisi nilai awal —")
print("hasilnya salah atau tidak dapat diprediksi (indeks 1).")
print("\nKESIMPULAN: Urutan instruksi di memori menentukan hasil program karena CPU mengeksekusi")
print("instruksi satu per satu sesuai alamat dan setiap langkah memakai nilai terakhir di register/RAM.")
print("CPU tidak bisa menebak maksud programmer — ia hanya menjalankan apa yang tertulis, sesuai urutan.")
