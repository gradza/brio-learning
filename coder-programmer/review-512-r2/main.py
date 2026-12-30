"""Bedah & perbaiki jawaban mentoring (stdlib).

Memvalidasi tulisan ulang: struktur 5 bagian, <=250 kata, ada kondisi TIDAK
berlaku, dan 3 pertanyaan sebulan kemudian terjawab dari tulisan itu sendiri.
"""

REWRITE = """Konteks-Masalah: request pengguna menunggu SMTP yang lambat atau gagal,
sehingga halaman terasa macet dan email bisa hilang tanpa jejak.
Keputusan: kirim email lewat antrean (queue) dan worker terpisah.
Alternatif & Trade-off: kirim langsung di request lebih sederhana dan instan,
tetapi mengikat respons pada SMTP; queue menambah komponen yang harus
dipantau dan email tidak lagi seketika. Queue dipilih karena keandalan dan
kecepatan respons lebih penting daripada kesederhanaan di sini. Keputusan ini
TIDAK berlaku untuk OTP yang harus tiba dalam hitungan detik atau volume
email sangat kecil tanpa worker yang terawat.
Langkah Inti: buat job SendEmail, daftarkan ke worker, jalankan worker,
pantau antrean gagal.
Verifikasi & Tanda Kegagalan: matikan SMTP sesaat; job harus tertahan di
antrean lalu terkirim saat SMTP pulih. Jika job hilang, berlipat ganda, atau
antrean gagal tumbuh tanpa alert, solusinya belum bekerja."""

SECTIONS = ["Konteks-Masalah", "Keputusan", "Alternatif & Trade-off",
            "Langkah Inti", "Verifikasi & Tanda Kegagalan"]
# Pertanyaan sebulan kemudian -> kata kunci yang harus ada di tulisan.
FOLLOWUPS = {
    "SMTP mati semalam, email hilang?": ["tertahan", "terkirim saat SMTP pulih"],
    "Kenapa tidak langsung saja, lebih sederhana?": ["lebih sederhana", "mengikat respons"],
    "Boleh untuk OTP?": ["TIDAK berlaku untuk OTP"],
}


def validate(text: str) -> dict:
    words = len(text.split())
    return {"words": words,
            "sections_ok": all(s in text for s in SECTIONS),
            "has_not_applicable": "TIDAK berlaku" in text,
            "followups_ok": all(all(k in text for k in keys)
                                for keys in FOLLOWUPS.values())}


def main() -> None:
    v = validate(REWRITE)
    assert v["words"] <= 250, v
    assert v["sections_ok"] and v["has_not_applicable"] and v["followups_ok"], v
    # Jawaban lama hanya langkah: harus GAGAL validasi yang sama.
    old = "Buat job SendEmail, daftarkan ke worker, jalankan perintahnya, lalu deploy."
    ov = validate(old)
    assert not ov["sections_ok"] and not ov["has_not_applicable"]
    print(f"tulisan ulang: {v['words']} kata, 5 bagian lengkap, kondisi tidak-berlaku ada")
    for q in FOLLOWUPS:
        print(f"  terjawab dari tulisan: {q}")
    print("OK 512-r2: struktur, batas kata, batas keputusan, 3 pertanyaan — assert lulus")


if __name__ == "__main__":
    main()
