# Catatan 520 — ETL CSV

Tiga tahap terpisah sebagai modul sendiri:

1. **Extract** (`extract.py`) — baca `data/penjualan.csv` mentah apa adanya.
2. **Transform** (`transform.py`) — validasi & bersihkan, hitung `total`;
   baris rusak dipisah ke karantina **beserta alasan** (jumlah tidak positif,
   tanggal bukan ISO, produk kosong, email tidak valid).
3. **Load** (`load.py`) — upsert ke SQLite `output/penjualan.db` berdasarkan
   primary key `id`; karantina ditulis ke `output/karantina.csv`.

## Idempotent

Pipeline dijalankan **dua kali** di `main.py`: jumlah baris DB tetap 4 dan
total rupiah tetap sama, berkas karantina tetap 4 baris. Kuncinya upsert
(`ON CONFLICT(id) DO UPDATE`) — bukan insert buta — dan karantina ditulis
ulang, bukan di-append. Ini sifat wajib ETL produksi: job yang gagal di
tengah dan diulang tidak boleh menggandakan data.

Baris rusak tidak dibuang diam-diam: karantina + alasan membuat pemilik data
bisa memperbaiki sumbernya, sementara 4 baris bersih tetap termuat.
