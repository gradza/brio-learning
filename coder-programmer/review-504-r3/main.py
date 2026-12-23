"""Review 504 ronde 3 — Pipeline ETL CSV dua batch (stdlib saja).

Masukan : batch_pagi.csv + batch_sore.csv, total 14 baris, kolom
          transaction_id, updated_at, pelanggan, jumlah, harga, status.
          Di dalamnya ada 2 baris rusak (tanggal 2026-02-30, jumlah negatif),
          3 salinan/versi lama transaction_id yang sama, serta spasi dan
          status kapital yang harus dibersihkan.
Pipeline: catat asal file tiap baris -> bersihkan & validasi ->
          baris rusak ke karantina.csv beserta alasan ->
          dedup per transaction_id (updated_at terbaru menang) ->
          load atomik master_bersih.csv.tmp lalu os.replace ->
          ringkasan.json (total_masuk/bersih/karantina/duplikat_dibuang).
Uji     : pipeline dijalankan 2x, hash hasil identik, 9 baris unik;
          file .tmp sampah tidak merusak hasil jalan berikutnya.
"""

import csv
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

DIR = Path(__file__).resolve().parent
KOLOM = ["transaction_id", "updated_at", "pelanggan", "jumlah", "harga", "status"]
STATUS_SAH = {"lunas", "pending", "batal"}

# ------------------------------------------------------------- data masukan
# Ditulis ulang secara deterministik tiap run agar latihan bisa diulang.

BATCH_PAGI = [
    ["T001", "2026-12-22T08:00:00", " Ani ", "2", "10000", " LUNAS "],   # versi lama
    ["T002", "2026-12-22T08:05:00", "Budi", "1", "15000", "lunas"],      # versi lama
    ["T003", "2026-12-22T08:10:00", "Citra", "3", "7000", "Pending"],
    ["T004", "2026-02-30T08:15:00", "Dodi", "1", "5000", "lunas"],        # RUSAK: 30 Feb
    ["T005", "2026-12-22T08:20:00", "Eka", "-2", "5000", "lunas"],        # RUSAK: jumlah negatif
    ["T006", "2026-12-22T08:25:00", " Fajar", "2", "12000", "LUNAS"],
    ["T007", "2026-12-22T08:30:00", "Gita", "1", "9000", "pending"],     # versi lama
]

BATCH_SORE = [
    ["T001", "2026-12-22T15:00:00", "Ani", "3", "10000", "lunas"],       # terbaru T001
    ["T002", "2026-12-22T15:05:00", "Budi ", "2", "15000", " Lunas"],    # terbaru T002
    ["T007", "2026-12-22T15:10:00", "Gita", "2", "9000", "LUNAS"],       # terbaru T007
    ["T008", "2026-12-22T15:15:00", "Hadi", "1", "20000", "pending"],
    ["T009", "2026-12-22T15:20:00", "Intan", "4", "8000", "lunas"],
    ["T010", "2026-12-22T15:25:00", "Joko", "1", "11000", "batal"],
    ["T011", "2026-12-22T15:30:00", "Kiki", "2", "13000", "pending"],
]


def tulis_csv(path, baris_baris, kolom=KOLOM):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kolom)
        w.writerows(baris_baris)


def siapkan_masukan():
    tulis_csv(DIR / "batch_pagi.csv", BATCH_PAGI)
    tulis_csv(DIR / "batch_sore.csv", BATCH_SORE)


# ----------------------------------------------------------------- pipeline

def bersihkan_dan_validasi(mentah):
    """Kembalikan (baris_bersih, None) atau (None, alasan_karantina)."""
    tid = (mentah.get("transaction_id") or "").strip().upper()
    pelanggan = (mentah.get("pelanggan") or "").strip()
    status = (mentah.get("status") or "").strip().lower()
    updated_at = (mentah.get("updated_at") or "").strip()

    if not tid:
        return None, "transaction_id kosong"
    try:
        waktu = datetime.fromisoformat(updated_at)
    except ValueError:
        return None, f"updated_at tidak valid: {updated_at!r}"
    if not pelanggan:
        return None, "pelanggan kosong"
    try:
        jumlah = int((mentah.get("jumlah") or "").strip())
    except ValueError:
        return None, f"jumlah bukan bilangan bulat: {mentah.get('jumlah')!r}"
    if jumlah <= 0:
        return None, f"jumlah harus positif, dapat {jumlah}"
    try:
        harga = int((mentah.get("harga") or "").strip())
    except ValueError:
        return None, f"harga bukan bilangan bulat: {mentah.get('harga')!r}"
    if harga < 0:
        return None, f"harga negatif: {harga}"
    if status not in STATUS_SAH:
        return None, f"status tidak dikenal: {status!r}"

    return {
        "transaction_id": tid,
        "updated_at": waktu.isoformat(),
        "pelanggan": pelanggan,
        "jumlah": jumlah,
        "harga": harga,
        "status": status,
    }, None


def tulis_atomik_csv(path, baris_baris, kolom):
    """Tulis ke <path>.tmp lalu os.replace: pembaca tak pernah melihat
    file setengah jadi, dan .tmp sampah lama tertimpa begitu saja."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom, lineterminator="\n")
        w.writeheader()
        w.writerows(baris_baris)
    os.replace(tmp, path)


def jalankan_pipeline():
    total_masuk = 0
    karantina = []
    terbaik = {}   # transaction_id -> baris bersih ber-updated_at terbaru
    duplikat_dibuang = 0

    for nama_file in ("batch_pagi.csv", "batch_sore.csv"):
        with open(DIR / nama_file, newline="", encoding="utf-8") as f:
            for mentah in csv.DictReader(f):
                total_masuk += 1
                bersih, alasan = bersihkan_dan_validasi(mentah)
                if bersih is None:
                    karantina.append({**{k: mentah.get(k, "") for k in KOLOM},
                                      "asal_file": nama_file, "alasan": alasan})
                    continue
                bersih["asal_file"] = nama_file   # catat asal file
                lama = terbaik.get(bersih["transaction_id"])
                if lama is None:
                    terbaik[bersih["transaction_id"]] = bersih
                else:
                    duplikat_dibuang += 1
                    if bersih["updated_at"] > lama["updated_at"]:
                        terbaik[bersih["transaction_id"]] = bersih

    master = [terbaik[tid] for tid in sorted(terbaik)]
    tulis_atomik_csv(DIR / "master_bersih.csv", master, KOLOM + ["asal_file"])
    tulis_atomik_csv(DIR / "karantina.csv", karantina, KOLOM + ["asal_file", "alasan"])

    ringkasan = {
        "total_masuk": total_masuk,
        "bersih": len(master),
        "karantina": len(karantina),
        "duplikat_dibuang": duplikat_dibuang,
    }
    tmp = DIR / "ringkasan.json.tmp"
    tmp.write_text(json.dumps(ringkasan, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, DIR / "ringkasan.json")
    return ringkasan


def hash_hasil():
    h = hashlib.sha256()
    for nama in ("master_bersih.csv", "karantina.csv", "ringkasan.json"):
        h.update((DIR / nama).read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------------- uji

def main():
    siapkan_masukan()

    ringkasan1 = jalankan_pipeline()
    hash1 = hash_hasil()
    print(f"Run 1: {ringkasan1}")
    print(f"       hash hasil = {hash1[:16]}...")

    # .tmp sampah dari run yang terputus tidak boleh merusak run berikutnya
    (DIR / "master_bersih.csv.tmp").write_text("SAMPAH SETENGAH JADI\n", encoding="utf-8")
    print("       (master_bersih.csv.tmp diisi sampah, lalu pipeline jalan lagi)")

    ringkasan2 = jalankan_pipeline()
    hash2 = hash_hasil()
    print(f"Run 2: {ringkasan2}")
    print(f"       hash hasil = {hash2[:16]}...")

    assert ringkasan1 == ringkasan2 == {
        "total_masuk": 14, "bersih": 9, "karantina": 2, "duplikat_dibuang": 3}
    assert (ringkasan2["bersih"] + ringkasan2["karantina"]
            + ringkasan2["duplikat_dibuang"] == ringkasan2["total_masuk"])
    assert hash1 == hash2, "dua run harus menghasilkan hash identik (idempoten)"
    assert not (DIR / "master_bersih.csv.tmp").exists(), ".tmp harus habis oleh os.replace"

    with open(DIR / "master_bersih.csv", newline="", encoding="utf-8") as f:
        master = list(csv.DictReader(f))
    assert len(master) == 9
    assert len({r["transaction_id"] for r in master}) == 9, "harus 9 baris unik"
    per_id = {r["transaction_id"]: r for r in master}
    # versi terbaru yang menang, spasi/kapital sudah dibersihkan
    assert per_id["T001"]["jumlah"] == "3" and per_id["T001"]["asal_file"] == "batch_sore.csv"
    assert per_id["T002"]["jumlah"] == "2" and per_id["T002"]["status"] == "lunas"
    assert per_id["T007"]["status"] == "lunas"
    assert per_id["T003"]["status"] == "pending" and per_id["T006"]["pelanggan"] == "Fajar"
    assert "T004" not in per_id and "T005" not in per_id

    with open(DIR / "karantina.csv", newline="", encoding="utf-8") as f:
        karantina = list(csv.DictReader(f))
    assert len(karantina) == 2
    alasan = {r["transaction_id"]: r["alasan"] for r in karantina}
    print(f"\nKarantina: {alasan}")
    assert "2026-02-30" in alasan["T004"] and "positif" in alasan["T005"]

    print("\nMaster bersih (9 baris unik):")
    for r in master:
        print(f"  {r['transaction_id']}  {r['updated_at']}  {r['pelanggan']:<6} "
              f"jumlah={r['jumlah']} harga={r['harga']} status={r['status']:<7} "
              f"asal={r['asal_file']}")
    print("\nSEMUA ASSERT LULUS: 14 masuk = 9 bersih + 2 karantina + 3 duplikat dibuang;")
    print("hash identik antar-run dan .tmp sampah tidak berpengaruh.")


if __name__ == "__main__":
    main()
