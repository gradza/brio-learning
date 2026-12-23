# 490 UI mobile & aksesibilitas — audit layar sebagai data.
# Target sentuh >=48dp, font sistem 200% tanpa teks terpotong,
# kontras mode gelap (WCAG), label pembaca layar untuk tombol ikon.
MIN_TARGET_DP = 48
LEBAR_LAYAR_DP = 360


def luminansi(rgb):
    def kanal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * kanal(r) + 0.7152 * kanal(g) + 0.0722 * kanal(b)


def rasio_kontras(fg, bg):
    l1, l2 = luminansi(fg), luminansi(bg)
    terang, gelap = max(l1, l2), min(l1, l2)
    return (terang + 0.05) / (gelap + 0.05)


# Layar awal (sengaja punya pelanggaran untuk diaudit & diperbaiki).
LAYAR_AWAL = [
    {"id": "btn-kembali", "jenis": "ikon", "lebar": 40, "tinggi": 40, "label": None},
    {"id": "btn-cari", "jenis": "ikon", "lebar": 48, "tinggi": 48, "label": "Cari"},
    {"id": "btn-bayar", "jenis": "tombol", "lebar": 320, "tinggi": 44, "label": "Bayar sekarang"},
    {"id": "chk-setuju", "jenis": "checkbox", "lebar": 32, "tinggi": 32, "label": "Setuju syarat"},
    {"id": "txt-judul", "jenis": "teks", "teks": "Riwayat transaksi bulan ini",
     "font_dp": 20, "lebar_kontainer": 200, "boleh_wrap": False},
    {"id": "txt-saldo", "jenis": "teks", "teks": "Saldo: Rp1.250.000",
     "font_dp": 16, "lebar_kontainer": 320, "boleh_wrap": True},
]
LABEL_IKON = {"btn-kembali": "Kembali", "btn-cari": "Cari"}


def lebar_teks_dp(teks, font_dp):
    # Estimasi: lebar rata-rata karakter ~0,5 x ukuran font.
    return len(teks) * font_dp * 0.5


def audit(layar, skala_font=2.0):
    masalah = []
    for el in layar:
        if el["jenis"] in ("ikon", "tombol", "checkbox"):
            if el["lebar"] < MIN_TARGET_DP or el["tinggi"] < MIN_TARGET_DP:
                masalah.append(f"{el['id']}: target sentuh {el['lebar']}x{el['tinggi']}dp < 48dp")
            if not el.get("label"):
                masalah.append(f"{el['id']}: tanpa label pembaca layar")
        if el["jenis"] == "teks":
            lebar = lebar_teks_dp(el["teks"], el["font_dp"] * skala_font)
            if lebar > el["lebar_kontainer"] and not el["boleh_wrap"]:
                masalah.append(f"{el['id']}: teks terpotong pada font {int(skala_font*100)}% "
                               f"({lebar:.0f}dp > {el['lebar_kontainer']}dp, wrap mati)")
    return masalah


def perbaiki(layar):
    hasil = []
    for el in layar:
        el = dict(el)
        if el["jenis"] in ("ikon", "tombol", "checkbox"):
            el["lebar"] = max(el["lebar"], MIN_TARGET_DP)
            el["tinggi"] = max(el["tinggi"], MIN_TARGET_DP)
            if not el.get("label"):
                el["label"] = LABEL_IKON[el["id"]]
        if el["jenis"] == "teks":
            el["boleh_wrap"] = True          # teks membungkus, bukan terpotong
            el["lebar_kontainer"] = min(LEBAR_LAYAR_DP - 32, 328)
        hasil.append(el)
    return hasil


def main():
    masalah_awal = audit(LAYAR_AWAL)
    assert len(masalah_awal) == 5, masalah_awal  # 3 target kecil, 1 label, 1 terpotong

    layar = perbaiki(LAYAR_AWAL)
    assert audit(layar) == [], audit(layar)
    for el in layar:
        if el["jenis"] in ("ikon", "tombol", "checkbox"):
            assert el["lebar"] >= 48 and el["tinggi"] >= 48 and el["label"]

    # Font 200%: judul membungkus jadi beberapa baris, tidak terpotong.
    judul = next(e for e in layar if e["id"] == "txt-judul")
    baris = -(-int(lebar_teks_dp(judul["teks"], judul["font_dp"] * 2)) // judul["lebar_kontainer"])
    assert baris >= 2 and judul["boleh_wrap"]

    # Kontras mode gelap (WCAG AA teks normal >= 4,5:1).
    pasangan = [
        ("teks utama #E8E8E8 di #121212", (232, 232, 232), (18, 18, 18)),
        ("teks sekunder #B0B0B0 di #121212", (176, 176, 176), (18, 18, 18)),
        ("tombol putih di biru #1565C0", (255, 255, 255), (21, 101, 192)),
        ("teks redup #5A5A5A di #121212 (buruk)", (90, 90, 90), (18, 18, 18)),
    ]
    rasio = {}
    for nama, fg, bg in pasangan:
        rasio[nama] = rasio_kontras(fg, bg)
    assert rasio["teks utama #E8E8E8 di #121212"] >= 4.5
    assert rasio["teks sekunder #B0B0B0 di #121212"] >= 4.5
    assert rasio["tombol putih di biru #1565C0"] >= 4.5
    assert rasio["teks redup #5A5A5A di #121212 (buruk)"] < 4.5  # terdeteksi gagal AA

    print("490 UI mobile & aksesibilitas (audit layar sebagai data)")
    print(f"  masalah awal: {len(masalah_awal)}")
    for m in masalah_awal:
        print(f"    - {m}")
    print(f"  setelah perbaikan: {len(audit(layar))} masalah; semua target >=48dp, "
          f"label ikon lengkap")
    print(f"  font 200%: judul membungkus {baris} baris, tidak terpotong")
    for nama, r in rasio.items():
        print(f"  kontras {nama}: {r:.2f}:1 {'LULUS AA' if r >= 4.5 else 'GAGAL AA'}")
    print("OK 490 target 48dp + font 200% + kontras WCAG + label pembaca layar lulus audit")


if __name__ == '__main__':
    main()
