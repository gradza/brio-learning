# 493 Fine-tuning LLM — PENGGANTI JUJUR: TANPA training sungguhan.
# Yang dikerjakan: dataset instruksi tugas sempit (15 contoh JSONL),
# bagi latih/evaluasi, validator format + dedup + cek kebocoran,
# kriteria penilaian terperiksa.
import json
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent

# Tugas sempit: ubah kalimat keluhan pelanggan -> label + ringkasan 1 baris,
# format keluaran persis "LABEL: <label> | <ringkasan>".
CONTOH = [
    ("Aplikasi crash setiap membuka halaman pembayaran", "bug", "Crash di halaman pembayaran"),
    ("Tolong tambahkan mode gelap", "fitur", "Permintaan mode gelap"),
    ("Tagihan bulan ini dobel", "billing", "Tagihan dobel bulan ini"),
    ("Login gagal padahal kata sandi benar", "bug", "Login gagal meski kata sandi benar"),
    ("Bisa ekspor laporan ke CSV?", "fitur", "Permintaan ekspor CSV"),
    ("Refund belum masuk sejak seminggu", "billing", "Refund belum masuk seminggu"),
    ("Notifikasi terlambat satu jam", "bug", "Notifikasi terlambat satu jam"),
    ("Minta integrasi kalender", "fitur", "Permintaan integrasi kalender"),
    ("Harga naik tanpa pemberitahuan", "billing", "Kenaikan harga tanpa pemberitahuan"),
    ("Tombol simpan tidak merespons", "bug", "Tombol simpan tidak merespons"),
    ("Tambahkan pencarian suara", "fitur", "Permintaan pencarian suara"),
    ("Kupon diskon tidak bisa dipakai", "billing", "Kupon diskon gagal dipakai"),
    ("Gambar profil gagal diunggah", "bug", "Unggah gambar profil gagal"),
    ("Minta pengingat mingguan otomatis", "fitur", "Permintaan pengingat mingguan"),
    ("Invoice tidak terkirim ke email", "billing", "Invoice tidak terkirim"),
]
LABEL_SAH = {"bug", "fitur", "billing"}
INSTRUKSI = "Klasifikasikan keluhan pelanggan. Jawab persis: LABEL: <bug|fitur|billing> | <ringkasan>"


def buat_dataset():
    return [{"instruction": INSTRUKSI, "input": teks,
             "output": f"LABEL: {label} | {ringkas}"}
            for teks, label, ringkas in CONTOH]


def normalisasi(teks):
    return re.sub(r"\s+", " ", teks.strip().lower())


def validasi(dataset):
    masalah = []
    terlihat = set()
    for i, c in enumerate(dataset):
        for kolom in ("instruction", "input", "output"):
            if not str(c.get(kolom, "")).strip():
                masalah.append(f"contoh {i}: kolom {kolom} kosong")
        m = re.fullmatch(r"LABEL: (bug|fitur|billing) \| .+", c.get("output", ""))
        if not m:
            masalah.append(f"contoh {i}: format output tidak sesuai")
        kunci = normalisasi(c.get("input", ""))
        if kunci in terlihat:
            masalah.append(f"contoh {i}: duplikat input")
        terlihat.add(kunci)
    return masalah


def nilai_keluaran(keluaran, label_benar):
    # Kriteria penilaian terperiksa (bukan kesan): format + label + ringkasan ada.
    m = re.fullmatch(r"LABEL: (bug|fitur|billing) \| (.+)", keluaran.strip())
    if not m:
        return {"format": 0, "label": 0, "ringkasan": 0, "total": 0}
    skor = {"format": 1,
            "label": 1 if m.group(1) == label_benar else 0,
            "ringkasan": 1 if 3 <= len(m.group(2).split()) <= 8 else 0}
    skor["total"] = sum(skor.values())
    return skor


def main():
    dataset = buat_dataset()
    assert len(dataset) == 15
    assert validasi(dataset) == []

    # Validator menangkap contoh rusak & duplikat (uji negatif).
    rusak = dataset + [dict(dataset[0]),
                       {"instruction": INSTRUKSI, "input": "Baru", "output": "labelnya bug"}]
    masalah = validasi(rusak)
    assert len(masalah) == 2, masalah

    # Bagi latih/evaluasi deterministik: tiap label menyumbang 1 ke evaluasi.
    latih, evaluasi = [], []
    per_label = {}
    for c in dataset:
        label = c["output"].split("|")[0].replace("LABEL:", "").strip()
        per_label.setdefault(label, []).append(c)
    for label in sorted(per_label):
        evaluasi.append(per_label[label][-1])
        latih.extend(per_label[label][:-1])
    assert len(latih) == 12 and len(evaluasi) == 3
    assert {c["output"].split("|")[0] for c in evaluasi} == \
           {"LABEL: billing ", "LABEL: bug ", "LABEL: fitur "}

    # Cek kebocoran: tidak ada input evaluasi yang muncul di latih.
    input_latih = {normalisasi(c["input"]) for c in latih}
    bocor = [c["input"] for c in evaluasi if normalisasi(c["input"]) in input_latih]
    assert bocor == []

    # Tulis JSONL nyata dan baca kembali.
    for nama, bagian in (("latih.jsonl", latih), ("evaluasi.jsonl", evaluasi)):
        path = FOLDER / nama
        path.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in bagian) + "\n",
                        encoding="utf-8")
        dibaca = [json.loads(b) for b in path.read_text(encoding="utf-8").splitlines()]
        assert dibaca == bagian and validasi(dibaca) == []

    # Kriteria penilaian: keluaran sempurna vs format salah vs label salah.
    assert nilai_keluaran("LABEL: bug | Crash halaman pembayaran", "bug")["total"] == 3
    assert nilai_keluaran("Ini bug pembayaran", "bug")["total"] == 0
    assert nilai_keluaran("LABEL: fitur | Crash halaman pembayaran", "bug")["total"] == 2

    print("493 Fine-tuning LLM (dataset + validasi; TANPA training sungguhan)")
    print(f"  dataset: 15 contoh, latih={len(latih)} evaluasi={len(evaluasi)} "
          f"(1 per label: bug/fitur/billing)")
    print(f"  validator: dataset bersih 0 masalah; uji negatif menangkap {len(masalah)} masalah")
    print(f"  kebocoran evaluasi->latih: {len(bocor)}")
    print("  kriteria nilai: format persis + label benar + ringkasan 3-8 kata (maks 3)")
    print("  berkas: latih.jsonl + evaluasi.jsonl tertulis & terbaca kembali")
    print("OK 493 dataset instruksi valid, terpisah bersih, kriteria terperiksa")


if __name__ == '__main__':
    main()
