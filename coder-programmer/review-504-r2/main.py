"""Review 504 ronde 2 - ETL JSONL pendaftaran.

Pipeline extract -> transform -> load:
  extract   : baca batch.jsonl (12 record mentah)
  transform : normalisasi (email strip+lower, kursus strip+lower,
              skor string -> int), validasi (email berbentuk, skor 0-100,
              kursus wajib), duplikat (student_id+kursus) ambil updated_at
              terbaru, sisanya masuk karantina beserta alasan
  load      : SQLite PK gabungan (student_id, kursus) dengan UPSERT
              (INSERT ... ON CONFLICT DO UPDATE) -> idempoten
Log rekonsiliasi tiap run: input = bersih + karantina + duplikat dibuang.
Dijalankan 3 run oleh main(): run1, run2 (input sama -> checksum identik),
run3 (1 skor diubah + 1 karantina diperbaiki -> update di tempat, total +1).
Stdlib-only. Artefak: batch.jsonl, batch_run3.jsonl, pendaftaran.db,
output.jsonl (ekspor tabel), karantina*.jsonl, log.txt (3 run).
"""
import hashlib
import json
import re
import sqlite3
from pathlib import Path

DIR = Path(__file__).parent
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def extract(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def transform(records):
    bersih, karantina = {}, []  # bersih: (student_id, kursus) -> record
    duplikat_dibuang = 0
    for rec in records:
        alasan = []
        student_id = str(rec.get("student_id", "")).strip()
        email = str(rec.get("email", "")).strip().lower()
        kursus = str(rec.get("kursus", "") or "").strip().lower()
        skor_raw = rec.get("skor")
        try:
            skor = int(str(skor_raw).strip())
        except (TypeError, ValueError):
            skor = None
        if not student_id:
            alasan.append("student_id kosong")
        if not EMAIL_RE.match(email):
            alasan.append(f"email tidak valid: {email!r}")
        if not kursus:
            alasan.append("kursus kosong")
        if skor is None:
            alasan.append(f"skor bukan angka: {skor_raw!r}")
        elif not 0 <= skor <= 100:
            alasan.append(f"skor di luar 0-100: {skor}")
        if alasan:
            karantina.append({"record": rec, "alasan": alasan})
            continue
        norm = {"student_id": student_id, "email": email, "kursus": kursus,
                "skor": skor, "updated_at": rec.get("updated_at", "")}
        kunci = (student_id, kursus)
        if kunci in bersih:
            duplikat_dibuang += 1
            # simpan yang updated_at-nya paling baru
            if norm["updated_at"] > bersih[kunci]["updated_at"]:
                bersih[kunci] = norm
        else:
            bersih[kunci] = norm
    return list(bersih.values()), karantina, duplikat_dibuang


def load(db, bersih):
    db.execute(
        "CREATE TABLE IF NOT EXISTS pendaftaran ("
        "student_id TEXT, kursus TEXT, email TEXT, skor INTEGER, "
        "updated_at TEXT, PRIMARY KEY (student_id, kursus))"
    )
    db.executemany(
        "INSERT INTO pendaftaran VALUES (?,?,?,?,?) "
        "ON CONFLICT(student_id, kursus) DO UPDATE SET "
        "email=excluded.email, skor=excluded.skor, updated_at=excluded.updated_at",
        [(r["student_id"], r["kursus"], r["email"], r["skor"], r["updated_at"])
         for r in bersih],
    )
    db.commit()


def ekspor(db):
    rows = db.execute(
        "SELECT student_id, kursus, email, skor, updated_at FROM pendaftaran "
        "ORDER BY student_id, kursus"
    ).fetchall()
    lines = [json.dumps(dict(zip(
        ["student_id", "kursus", "email", "skor", "updated_at"], r)),
        sort_keys=True) for r in rows]
    return lines


def checksum(lines):
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def jalankan(db, input_path, karantina_path, label, log):
    records = extract(input_path)
    bersih, karantina, duplikat = transform(records)
    load(db, bersih)
    karantina_path.write_text(
        "".join(json.dumps(k, ensure_ascii=False) + "\n" for k in karantina))
    lines = ekspor(db)
    (DIR / "output.jsonl").write_text("\n".join(lines) + "\n")
    total_db = db.execute("SELECT COUNT(*) FROM pendaftaran").fetchone()[0]
    # Rekonsiliasi: setiap record input terhitung tepat satu kali.
    assert len(records) == len(bersih) + len(karantina) + duplikat, (
        len(records), len(bersih), len(karantina), duplikat)
    baris = (f"{label}: input={len(records)} bersih={len(bersih)} "
             f"karantina={len(karantina)} duplikat_dibuang={duplikat} "
             f"total_db={total_db} checksum={checksum(lines)}")
    log.append(baris)
    print(baris)
    return {"bersih": bersih, "karantina": karantina, "duplikat": duplikat,
            "total_db": total_db, "checksum": checksum(lines)}


def main():
    db_path = DIR / "pendaftaran.db"
    if db_path.exists():
        db_path.unlink()  # mulai bersih agar 3 run bisa diulang deterministik
    db = sqlite3.connect(db_path)
    log = []

    # Run 1 + Run 2: input sama -> idempoten, checksum identik.
    r1 = jalankan(db, DIR / "batch.jsonl", DIR / "karantina.jsonl", "run1", log)
    r2 = jalankan(db, DIR / "batch.jsonl", DIR / "karantina.jsonl", "run2", log)
    assert r1["checksum"] == r2["checksum"] and r1["total_db"] == r2["total_db"] == 8
    assert len(r1["karantina"]) == 3 and r1["duplikat"] == 1
    alasan = sorted(a for k in r1["karantina"] for a in k["alasan"])
    print("karantina run1:", alasan)
    # Duplikat S001+python: yang menang updated_at terbaru (skor 90).
    skor_s001 = db.execute(
        "SELECT skor FROM pendaftaran WHERE student_id='S001' AND kursus='python'"
    ).fetchone()[0]
    assert skor_s001 == 90
    print("PASS  run1=run2 checksum identik, duplikat terbaru menang (S001 skor 90)")

    # Run 3: ubah skor S002 70->75 (+updated_at baru) dan perbaiki email
    # karantina S003 -> upsert update di tempat, total db 8 -> 9 (+1).
    records = extract(DIR / "batch.jsonl")
    for rec in records:
        if rec["student_id"] == "S002":
            rec["skor"] = "75"
            rec["updated_at"] = "2026-12-22T09:00:00"
        if rec["student_id"] == "S003":
            rec["email"] = "[EMAIL-REDACTED]"
            rec["updated_at"] = "2026-12-22T09:05:00"
    (DIR / "batch_run3.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in records))
    r3 = jalankan(db, DIR / "batch_run3.jsonl", DIR / "karantina_run3.jsonl",
                  "run3", log)
    assert r3["total_db"] == r1["total_db"] + 1 == 9
    assert len(r3["karantina"]) == 2  # S004 skor>100, S005 tanpa kursus
    skor_s002 = db.execute(
        "SELECT skor FROM pendaftaran WHERE student_id='S002' AND kursus='sql'"
    ).fetchone()[0]
    assert skor_s002 == 75
    assert db.execute(
        "SELECT COUNT(*) FROM pendaftaran WHERE student_id='S002'"
    ).fetchone()[0] == 1  # update di tempat, bukan baris baru
    print("PASS  run3: S002 skor 70->75 di tempat, S003 lolos karantina, total 8->9")

    (DIR / "log.txt").write_text("\n".join(log) + "\n")
    db.close()
    print("\n504 OK: rekonsiliasi 12 = 8 bersih + 3 karantina + 1 duplikat (run1/2), "
          "12 = 9 + 2 + 1 (run3).")


if __name__ == "__main__":
    main()
