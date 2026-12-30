"""Review 520 ronde 2 — Pipeline ETL idempotent (stdlib + SQLite).

order_id adalah PRIMARY KEY. Upsert hanya menimpa baris lama bila
updated_at yang masuk LEBIH BARU. Baris invalid masuk karantina dengan
hash payload sebagai PK, jadi run ulang tidak menggandakan karantina.
Urutan jalan: batch1, batch2, batch2 (ulang), batch1 (ulang data lama).
Hasil akhir harus tetap 10 order unik, status update tidak kembali lama,
karantina tetap 3 — itulah idempotent.
"""
import hashlib
import json
import sqlite3
from datetime import datetime

db = sqlite3.connect(":memory:")
db.execute(
    """CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        customer TEXT NOT NULL,
        total REAL NOT NULL,
        status TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )"""
)
db.execute(
    """CREATE TABLE karantina (
        hash TEXT PRIMARY KEY,
        alasan TEXT NOT NULL,
        payload TEXT NOT NULL
    )"""
)

BATCH1 = [
    {"order_id": "ORD-001", "customer": "Andi", "total": 150000,
     "status": "dibayar", "updated_at": "2026-12-20T10:00:00"},
    {"order_id": "ORD-002", "customer": "Budi", "total": 75000,
     "status": "dibayar", "updated_at": "2026-12-20T10:05:00"},
    {"order_id": "ORD-003", "customer": "Citra", "total": 200000,
     "status": "dikirim", "updated_at": "2026-12-20T11:00:00"},
    {"order_id": "ORD-004", "customer": "Dewi", "total": 99000,
     "status": "menunggu", "updated_at": "2026-12-20T12:00:00"},
    {"order_id": "ORD-005", "customer": "Eko", "total": 45000,
     "status": "menunggu", "updated_at": "2026-12-20T12:30:00"},
    {"order_id": "ORD-006", "customer": "Fani", "total": 310000,
     "status": "dibayar", "updated_at": "2026-12-20T13:00:00"},
    {"order_id": "ORD-007", "customer": "Gilang", "total": 88000,
     "status": "dikirim", "updated_at": "2026-12-20T14:00:00"},
    {"order_id": "ORD-008", "customer": "Hana", "total": 125000,
     "status": "selesai", "updated_at": "2026-12-20T15:00:00"},
]

BATCH2 = [
    # 3 sama persis dengan batch1
    dict(BATCH1[0]), dict(BATCH1[1]), dict(BATCH1[2]),
    # 2 lama, status berubah, updated_at lebih baru
    {"order_id": "ORD-004", "customer": "Dewi", "total": 99000,
     "status": "dibayar", "updated_at": "2026-12-21T09:00:00"},
    {"order_id": "ORD-005", "customer": "Eko", "total": 45000,
     "status": "dibatalkan", "updated_at": "2026-12-21T09:30:00"},
    # 2 baru
    {"order_id": "ORD-009", "customer": "Intan", "total": 56000,
     "status": "dibayar", "updated_at": "2026-12-21T10:00:00"},
    {"order_id": "ORD-010", "customer": "Joko", "total": 175000,
     "status": "menunggu", "updated_at": "2026-12-21T10:15:00"},
    # 3 invalid
    {"order_id": "ORD-011", "customer": "Kiki", "total": -5000,
     "status": "dibayar", "updated_at": "2026-12-21T11:00:00"},
    {"order_id": "", "customer": "Lala", "total": 30000,
     "status": "dibayar", "updated_at": "2026-12-21T11:05:00"},
    {"order_id": "ORD-012", "customer": "Made", "total": 67000,
     "status": "dibayar", "updated_at": "kemarin sore"},
]


def validasi(row):
    """Kembalikan alasan invalid, atau None bila valid."""
    if not isinstance(row.get("order_id"), str) or not row["order_id"].strip():
        return "order_id kosong"
    if not isinstance(row.get("customer"), str) or not row["customer"].strip():
        return "customer kosong"
    total = row.get("total")
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        return "total bukan angka"
    if total < 0:
        return "total negatif"
    if not isinstance(row.get("status"), str) or not row["status"].strip():
        return "status kosong"
    try:
        datetime.fromisoformat(row["updated_at"])
    except (TypeError, ValueError, KeyError):
        return "updated_at tidak valid"
    return None


def jalankan_batch(nama, batch):
    statistik = {"insert": 0, "update": 0, "diabaikan": 0,
                 "karantina_baru": 0, "karantina_duplikat": 0}
    for row in batch:
        alasan = validasi(row)
        if alasan:
            payload = json.dumps(row, sort_keys=True, ensure_ascii=False)
            h = hashlib.sha256(payload.encode()).hexdigest()
            cur = db.execute(
                "INSERT OR IGNORE INTO karantina VALUES (?, ?, ?)",
                (h, alasan, payload),
            )
            statistik["karantina_baru" if cur.rowcount else
                      "karantina_duplikat"] += 1
            continue

        lama = db.execute(
            "SELECT updated_at FROM orders WHERE order_id = ?",
            (row["order_id"],),
        ).fetchone()
        # Upsert berpenjaga waktu: WHERE di DO UPDATE membuat data lama
        # tidak bisa menimpa data yang lebih baru, walau batch diulang.
        db.execute(
            """INSERT INTO orders VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(order_id) DO UPDATE SET
                   customer = excluded.customer,
                   total = excluded.total,
                   status = excluded.status,
                   updated_at = excluded.updated_at
               WHERE excluded.updated_at > orders.updated_at""",
            (row["order_id"], row["customer"], row["total"],
             row["status"], row["updated_at"]),
        )
        if lama is None:
            statistik["insert"] += 1
        elif row["updated_at"] > lama[0]:
            statistik["update"] += 1
        else:
            statistik["diabaikan"] += 1
    db.commit()
    total = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    karantina = db.execute("SELECT COUNT(*) FROM karantina").fetchone()[0]
    print(f"{nama}: {statistik} -> orders={total}, karantina={karantina}")
    return statistik


def main():
    jalankan_batch("batch1       ", BATCH1)
    jalankan_batch("batch2       ", BATCH2)
    jalankan_batch("batch2 (ulang)", BATCH2)
    jalankan_batch("batch1 (ulang)", BATCH1)

    rows = db.execute(
        "SELECT order_id, customer, total, status, updated_at "
        "FROM orders ORDER BY order_id"
    ).fetchall()
    print("\nIsi akhir orders:")
    for r in rows:
        print(f"  {r[0]}  {r[1]:<7} total={r[2]:>7.0f}  {r[3]:<10} {r[4]}")
    print("Isi karantina:")
    for alasan, payload in db.execute(
            "SELECT alasan, payload FROM karantina ORDER BY alasan"):
        print(f"  [{alasan}] {payload}")

    # Idempotent: 8 awal + 2 baru = 10 unik, tidak berlipat oleh run ulang.
    assert len(rows) == 10, f"harus 10 order unik, dapat {len(rows)}"
    status = {r[0]: r[3] for r in rows}
    # Status hasil update batch2 tidak kembali ke status lama batch1,
    # walau batch1 dijalankan lagi sesudahnya.
    assert status["ORD-004"] == "dibayar", status["ORD-004"]
    assert status["ORD-005"] == "dibatalkan", status["ORD-005"]
    # Karantina tetap 3 walau batch2 (berisi 3 invalid) jalan dua kali.
    n_karantina = db.execute("SELECT COUNT(*) FROM karantina").fetchone()[0]
    assert n_karantina == 3, n_karantina

    print("\nPASS review-520: 10 order unik, status update bertahan, "
          "karantina tetap 3 setelah batch diulang")


if __name__ == "__main__":
    main()
