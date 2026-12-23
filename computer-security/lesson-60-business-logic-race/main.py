"""Business logic & race condition: check-then-act rentan vs atomik+idempotency (lab lokal)."""

class TokoRentan:
    """Periksa kupon dan pakai kupon adalah dua langkah terpisah (celah race)."""
    def __init__(self):
        self.kupon_terpakai = set()
        self.diskon_total = 0
    def periksa(self, kupon):
        return kupon not in self.kupon_terpakai
    def pakai(self, kupon, nilai=10):
        self.kupon_terpakai.add(kupon)
        self.diskon_total += nilai

class TokoAman:
    """Klaim atomik (satu langkah) + idempotency key; validasi server-side."""
    def __init__(self, harga_satuan=100, stok=5):
        self.harga_satuan, self.stok = harga_satuan, stok
        self.kupon_terpakai, self.kunci_idempoten = set(), {}
    def klaim_kupon(self, kupon, idempotency_key):
        if idempotency_key in self.kunci_idempoten:
            return self.kunci_idempoten[idempotency_key]  # ulangan = hasil sama, bukan diskon baru
        hasil = kupon not in self.kupon_terpakai
        if hasil:
            self.kupon_terpakai.add(kupon)
        self.kunci_idempoten[idempotency_key] = hasil
        return hasil
    def total(self, kuantitas, harga_dari_klien=None):
        if not isinstance(kuantitas, int) or kuantitas <= 0 or kuantitas > self.stok:
            raise ValueError("kuantitas tidak valid")
        return kuantitas * self.harga_satuan  # harga selalu dari server, klien diabaikan

# Ronde 1: race — dua permintaan paralel sama-sama lolos periksa sebelum status berubah
t = TokoRentan()
lolos_a, lolos_b = t.periksa("LAB10"), t.periksa("LAB10")  # interleaving paralel
if lolos_a: t.pakai("LAB10")
if lolos_b: t.pakai("LAB10")
assert t.diskon_total == 20, "kupon sekali pakai memberi diskon ganda di versi rentan"

# Ronde 2: atomik + idempotency — klaim kedua gagal, ulangan kunci sama tak menggandakan
a = TokoAman()
assert a.klaim_kupon("LAB10", "req-1") is True
assert a.klaim_kupon("LAB10", "req-2") is False   # permintaan paralel kedua ditolak
assert a.klaim_kupon("LAB10", "req-1") is True    # retry idempoten: hasil lama, tanpa efek baru
assert len(a.kupon_terpakai) == 1

# Ronde 3: validasi logika server — kuantitas negatif/nol/melebihi stok ditolak, harga klien diabaikan
for q in (-1, 0, 99):
    try:
        a.total(q); assert False, f"kuantitas {q} harus ditolak"
    except ValueError:
        pass
assert a.total(2, harga_dari_klien=1) == 200
print("60 business-logic-race: diskon ganda di check-then-act, atomik+idempotency+validasi server menahan OK")
