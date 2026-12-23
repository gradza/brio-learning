# Tahap 2 ETL: TRANSFORM — bersihkan, hitung total, pisahkan baris rusak
# ke karantina BESERTA alasannya (tidak dibuang diam-diam).
import datetime


def transform(rows):
    clean, quarantine = [], []
    for row in rows:
        reasons = []
        try:
            rid = int(row["id"])
        except (TypeError, ValueError):
            rid, reasons = None, ["id bukan angka"]
        try:
            tanggal = datetime.date.fromisoformat((row["tanggal"] or "").strip())
        except ValueError:
            tanggal = None
            reasons.append("tanggal bukan format ISO YYYY-MM-DD")
        produk = (row["produk"] or "").strip()
        if not produk:
            reasons.append("produk kosong")
        try:
            jumlah = int(row["jumlah"])
            if jumlah <= 0:
                reasons.append("jumlah harus positif")
        except (TypeError, ValueError):
            jumlah = None
            reasons.append("jumlah bukan angka")
        try:
            harga = int(row["harga_satuan"])
            if harga < 0:
                reasons.append("harga_satuan negatif")
        except (TypeError, ValueError):
            harga = None
            reasons.append("harga_satuan bukan angka")
        email = (row["email_pembeli"] or "").strip()
        if "@" not in email or "." not in email.split("@")[-1]:
            reasons.append("email_pembeli tidak valid")

        if reasons:
            quarantine.append({**row, "alasan": "; ".join(reasons)})
        else:
            clean.append({
                "id": rid,
                "tanggal": tanggal.isoformat(),
                "produk": produk,
                "jumlah": jumlah,
                "harga_satuan": harga,
                "total": jumlah * harga,
                "email_pembeli": email,
            })
    return clean, quarantine
