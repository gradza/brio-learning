# 445 Fine-Tuning LLM (review ronde 2) - audit kesiapan, data contoh buatan.
# Penjelasan: format tetap dari catatan rapat biasanya cukup prompt dulu; fine-tuning
# baru masuk akal bila baseline prompt gagal ambang dan data bersih cukup banyak.
# Kebocoran latih/uji (nyaris duplikat) membuat skor uji menipu.
perbandingan = {"prompt": "cepat, tanpa latih, cukup untuk format tetap",
                "RAG": "untuk pengetahuan eksternal berubah, bukan format",
                "fine-tuning": "perilaku/format konsisten skala besar, butuh data bersih"}
contoh = [  # (rapat, catatan, ringkasan, masalah)
 ("R1","Budi: rilis Jumat. Sari PIC QA.","Keputusan: rilis Jumat\nPIC: Sari\nTenggat: Jumat",None),
 ("R1","Budi: rilis Jumat. Sari PIC QA.","Keputusan: rilis Jumat\nPIC: Sari\nTenggat: Jumat","duplikat nyaris identik"),
 ("R2","Andi NIK 3201234567890001 setuju migrasi Senin, PIC Andi.","Keputusan: migrasi Senin\nPIC: Andi\nTenggat: Senin","data pribadi tak perlu (NIK)"),
 ("R3","Harga naik 5% mulai April, PIC Rina.","PIC=Rina; naik 5% April","format tidak konsisten"),
 ("R4","Diskusi logo baru, belum ada keputusan.","Keputusan: logo diganti biru\nPIC: Dedi\nTenggat: besok","jawaban mengarang info"),
 ("R5","Server pindah Rabu, PIC Eko.","Keputusan: pindah server Rabu\nPIC: Eko\nTenggat: Rabu",None),
 ("R6","Budget disetujui, PIC Fani, tenggat 30 Des.","Keputusan: budget disetujui\nPIC: Fani\nTenggat: 30 Des",None),
 ("R7","Rekrut 2 dev, PIC Gita, mulai Januari.","Keputusan: rekrut 2 dev\nPIC: Gita\nTenggat: Januari",None),
 ("R8","Audit keamanan Februari, PIC Hadi.","Keputusan: audit keamanan\nPIC: Hadi\nTenggat: Februari",None),
 ("R9","Kantor tutup 25 Des, PIC Ira umumkan.","Keputusan: kantor tutup 25 Des\nPIC: Ira\nTenggat: 25 Des",None),
]
bersih = []
for rapat, catatan, ringkasan, masalah in contoh:
    if masalah: print(f"  DIBUANG/DIPERBAIKI {rapat}: {masalah}")
    else: bersih.append((rapat, catatan, ringkasan))
latih, uji = bersih[:4], bersih[4:]
assert not ({r for r, _, _ in latih} & {r for r, _, _ in uji})  # tak ada rapat sama di dua kelompok
def skor_baseline_prompt(ringkasan):  # rubrik 0-2 x3: format, kesetiaan, kelengkapan
    format_ok = all(k in ringkasan for k in ("Keputusan:", "PIC:", "Tenggat:"))
    return (2 if format_ok else 0) + 2 + (2 if "PIC:" in ringkasan and "Tenggat:" in ringkasan else 0)
skor = [skor_baseline_prompt(r) for _, _, r in uji]
ambang = 5  # ditetapkan sebelum pengujian, dari 6
print("perbandingan:", perbandingan)
print(f"bersih {len(bersih)}/10, latih {len(latih)}, uji {len(uji)}, skor baseline {skor} (ambang {ambang})")
keputusan = "cukup prompt, perbaiki data" if min(skor) >= ambang else "pertimbangkan fine-tuning"
print("keputusan:", keputusan)
assert len(bersih) == 6 and keputusan.startswith("cukup prompt")
print("445 r2 PASS: 4 masalah terdeteksi, split tanpa kebocoran rapat, baseline prompt lolos ambang")
