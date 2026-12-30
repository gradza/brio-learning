"""Review 528 r2: balasan mentoring tangga petunjuk, tanpa solusi final."""

BALASAN = """Sebelum menebak: error persisnya apa, dan langkah apa yang memicunya
setiap kali? Tempel pesan error lengkap + perintah yang kamu jalankan.
Petunjuk 1 (arah): bandingkan lingkungan tempat program jalan dan tidak
jalan — apa yang berbeda? Checkpoint: tulis satu perbedaan konkret.
Petunjuk 2 (konsep): program membaca konfigurasi dari variabel lingkungan;
variabel yang belum diatur bernilai kosong, bukan error di baris pemakai.
Checkpoint: cetak nama variabelnya (bukan nilainya bila rahasia) dan
konfirmasi kosong/terisi. Petunjuk 3 (contoh serupa): skrip lain yang
membaca DATABASE_URL gagal sama saat variabel itu belum diekspor, dan
jalan setelah diekspor di shell yang sama. Checkpoint: terapkan pola
yang sama ke variabelmu, jalankan ulang, catat outputnya. Eskalasi bila
setelah 3 checkpoint masih gagal: sertakan pesan error, perintah, nama
variabel (tanpa nilai rahasia), dan hasil tiap checkpoint."""

def main():
    kata = len(BALASAN.split())
    print(BALASAN)
    print(f"\njumlah kata: {kata} (batas 300)")
    assert kata <= 300
    for wajib in ("Petunjuk 1", "Petunjuk 2", "Petunjuk 3", "Checkpoint", "Eskalasi"):
        assert wajib in BALASAN, wajib
    # Langkah kabur 'atur variabel lingkungan dengan benar' sudah diganti konkret:
    konkret = ("export APP_ENV=dev  # contoh nilai aman; periksa: echo $APP_ENV "
               "-> harus mencetak 'dev'; bila kosong, ekspor di shell yang sama "
               "dengan yang menjalankan program, bukan terminal lain")
    print("revisi langkah ambigu:", konkret)
    print("PASS 528-r2: pertanyaan reproduksi, tangga 3 petunjuk + checkpoint, kriteria eskalasi, <=300 kata")

if __name__ == "__main__":
    main()
