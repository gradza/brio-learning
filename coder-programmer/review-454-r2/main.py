# 454 API Design dan Versioning (review ronde 2): audit + migrasi v1 -> v2.
pemetaan = [
 ("GET /getProductList?page=1", "GET /v2/products?cursor=...&limit=20",
  "breaking (path+pagination berubah) -> v1 tetap hidup selama deprecasi"),
 ("POST /product/delete?id=42", "DELETE /v2/products/42",
  "breaking (metode+path) -> klien lama tetap pakai v1 sampai migrasi"),
 ("GET /product/42 -> {namaProduk, harga:'15000'}",
  "GET /v2/products/42 -> {name, price:15000}",
  "breaking (nama field+tipe) di v2; aditif bila field baru ditambah di v1"),
 ("error teks 'gagal' / {err:404}",
  "{code:'PRODUCT_NOT_FOUND', message:'...', requestId:'req_...'}",
  "breaking format error di v2; status HTTP kini konsisten"),
 ("daftar tanpa info halaman berikut", "cursor pagination + nextCursor",
  "aditif di v2 (field baru), tidak merusak klien yang mengabaikannya"),
]
for lama, baru, kelas in pemetaan:
    print(f"v1 {lama}\n -> {baru}\n    {kelas}")
assert len(pemetaan) >= 4

rencana_90 = [
 "Hari 0: v2 rilis berdampingan; v1 tidak berubah, tidak ada klien rusak.",
 "Header v1: Deprecation: true, Sunset: <tanggal hari ke-90>, Link rel=successor-version ke v2.",
 "Pantau per klien: request v1/hari, error rate, versi SDK; hubungi klien aktif terbesar.",
 "Hari 60: pengingat + panduan migrasi; hari 75: brownout singkat terjadwal (opsional, diumumkan).",
 "Hari 90: matikan v1 hanya bila trafik v1 ~0; bila masih ada klien aktif, perpanjang sunset "
 "untuk klien itu / beri 410 Gone hanya setelah pemberitahuan final, jangan putus diam-diam.",
]
for r in rencana_90: print("-", r)

sukses_v2 = {"data": [{"id": 42, "name": "Kopi", "price": 15000}],
             "pagination": {"nextCursor": "eyJpZCI6NDJ9", "hasMore": True}}
error_422 = {"code": "VALIDATION_ERROR", "message": "price harus bilangan >= 0",
             "requestId": "req_01J", "details": [{"field": "price", "issue": "negative"}]}
assert isinstance(sukses_v2["data"][0]["price"], int)
assert sukses_v2["pagination"]["nextCursor"] and error_422["code"] and error_422["requestId"]
print("sukses v2:", sukses_v2); print("error 422:", error_422)
print("454 r2 PASS: 5 pemetaan terklasifikasi, deprecasi 90 hari, contoh cursor+422 konsisten")
