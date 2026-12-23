# Tahap 1 ETL: EXTRACT — baca CSV mentah apa adanya, tanpa menilai.
# Pemisahan tahap membuat tiap langkah bisa diuji & diulang sendiri.
import csv
import pathlib


def extract(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows


if __name__ == "__main__":
    here = pathlib.Path(__file__).parent
    rows = extract(here / "data" / "penjualan.csv")
    print(f"extract: {len(rows)} baris mentah")
    for row in rows:
        print(row)
