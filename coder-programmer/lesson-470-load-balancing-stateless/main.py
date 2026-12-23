"""470 Load balancing stateless: round-robin 2 instance, session di store bersama."""

store_bersama = {}   # pengganti Redis/DB: di luar proses instance
class Instance:
    def __init__(self, nama):
        self.nama = nama
        self.memori_lokal = {}  # hanya cache yang boleh hilang
    def login(self, user):
        token = f"tok-{user}"
        store_bersama[token] = {"user": user, "keranjang": []}
        return token
    def tambah(self, token, item):
        sesi = store_bersama.get(token)
        if sesi is None:
            return 401, None
        sesi["keranjang"].append(item)
        return 200, (self.nama, list(sesi["keranjang"]))

instances = [Instance("app-1"), Instance("app-2")]
giliran = 0
def lb():
    global giliran
    inst = instances[giliran % len(instances)]
    giliran += 1
    return inst

token = lb().login("andi")            # login di app-1
kode, hasil = lb().tambah(token, "kopi")  # request berikut ke app-2
assert kode == 200 and hasil == ("app-2", ["kopi"]), "session harus terbaca lintas instance"
kode, hasil = lb().tambah(token, "gula")  # balik app-1
assert kode == 200 and hasil == ("app-1", ["kopi", "gula"])
assert lb().tambah("tok-palsu", "x")[0] == 401
tak_boleh_lokal = ["session", "keranjang", "file upload sementara", "rate-limit counter", "job terjadwal singleton"]
print("Data TIDAK boleh hanya di memori lokal:", ", ".join(tak_boleh_lokal))
print("OK 470: round-robin 2 instance, session bersama tetap berhasil berganti instance")
