# Lesson 520 - ETL CSV: extract -> transform -> load, idempotent,
# baris rusak masuk karantina beserta alasan.
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))

from extract import extract      # noqa: E402
from load import load            # noqa: E402
from transform import transform  # noqa: E402

INPUT = HERE / "data" / "penjualan.csv"
OUTPUT_DIR = HERE / "output"
DB = OUTPUT_DIR / "penjualan.db"
QUARANTINE = OUTPUT_DIR / "karantina.csv"


def run_pipeline(label):
    raw = extract(INPUT)
    clean, quarantine = transform(raw)
    rows, grand_total = load(clean, quarantine, DB, QUARANTINE)
    print(f"[{label}] extract={len(raw)} bersih={len(clean)} "
          f"karantina={len(quarantine)} baris_db={rows} total_rp={grand_total:,}")
    return raw, clean, quarantine, rows, grand_total


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    raw, clean, quarantine, rows1, total1 = run_pipeline("jalan ke-1")
    _, _, _, rows2, total2 = run_pipeline("jalan ke-2 (idempotent?)")

    assert len(raw) == 8
    assert len(clean) == 4, clean
    assert len(quarantine) == 4, quarantine
    # Idempotent: jalan kedua tidak menambah baris maupun mengubah total.
    assert rows1 == rows2 == 4, (rows1, rows2)
    assert total1 == total2 == 2 * 185000 + 75000 + 5 * 17000 + 4 * 21000

    print("\nKarantina beserta alasan:")
    for row in quarantine:
        print(f"  id={row['id']}: {row['alasan']}")
    reasons = " | ".join(r["alasan"] for r in quarantine)
    for expected in ("jumlah harus positif", "tanggal bukan format ISO",
                     "produk kosong", "email_pembeli tidak valid"):
        assert expected in reasons, expected

    quarantine_lines = QUARANTINE.read_text().strip().splitlines()
    assert len(quarantine_lines) == 1 + 4, "karantina tidak boleh dobel"
    print(f"\nBerkas: {DB.name} (SQLite), {QUARANTINE.name} "
          f"({len(quarantine_lines) - 1} baris karantina + header)")
    print("OK lesson 520: 3 tahap terpisah, 2x jalan tidak dobel, "
          "karantina beralasan.")


if __name__ == "__main__":
    main()
