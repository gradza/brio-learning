"""Pipeline ETL latihan L136 (pandas).
Extract: baca data_mentah.csv. Transform: hapus duplikat, buang harga
kosong, perbaiki format tanggal. Load: tulis data_bersih.csv."""
import pandas as pd

df = pd.read_csv("data_mentah.csv", dtype={"id": int})
awal = len(df)
log = [f"Baris awal: {awal}"]
dup = df.duplicated(subset=["id"]).sum()
df = df.drop_duplicates(subset=["id"], keep="first")
log.append(f"Duplikat dihapus: {dup} baris (id 1, 2, dan 5 muncul 2x)")
kosong = df["harga"].isna().sum()
df = df[df["harga"].notna()]
log.append(f"Harga kosong dibuang: {kosong} baris (id 3 dan 9)")
df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
salah = df["tanggal"].isna().sum()
df = df[df["tanggal"].notna()]
log.append(f"Tanggal salah format dibuang: {salah} baris (id 11, format 2026/01/15)")
df["harga"] = df["harga"].astype(int)
df.to_csv("data_bersih.csv", index=False)
log.append(f"Baris akhir: {len(df)} (dari {awal}, dibuang {awal - len(df)})")
print(chr(10).join(log))
print(df.to_string(index=False))
