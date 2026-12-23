"""Review 502 ronde 2 - Stateless + load balancer.

Simulasi 2 instance (A, B) di belakang load balancer:
  1. Session LOKAL di memori instance -> login di A, request berikutnya
     diarahkan LB ke B -> B tidak kenal token -> gagal (bukti masalah).
  2. Refactor: SharedSessionStore bersama (token -> user, expiry) yang
     diakses semua instance -> instance mana pun bisa melayani request.
  3. Health check: LB hanya meneruskan ke instance sehat.
Stdlib-only.
"""
import secrets
import time


class InstanceLokal:
    """Versi awal: session disimpan di memori instance sendiri."""

    def __init__(self, nama):
        self.nama = nama
        self.sehat = True
        self.sessions = {}  # token -> user, HANYA dikenal instance ini

    def login(self, user):
        token = secrets.token_hex(8)
        self.sessions[token] = user
        return token

    def profil(self, token):
        user = self.sessions.get(token)
        return (200, {"user": user}) if user else (401, {"error": "sesi tidak dikenal"})


class SharedSessionStore:
    """Store bersama (di dunia nyata: Redis/DB) - satu sumber kebenaran sesi."""

    def __init__(self):
        self.data = {}  # token -> (user, expiry_epoch)

    def buat(self, user, ttl_detik=3600):
        token = secrets.token_hex(8)
        self.data[token] = (user, time.time() + ttl_detik)
        return token

    def ambil(self, token):
        entri = self.data.get(token)
        if entri is None:
            return None
        user, expiry = entri
        if time.time() >= expiry:
            del self.data[token]  # kedaluwarsa dibersihkan
            return None
        return user

    def hapus(self, token):
        self.data.pop(token, None)


class InstanceStateless:
    """Instance tanpa state lokal: semua sesi lewat store bersama."""

    def __init__(self, nama, store):
        self.nama = nama
        self.sehat = True
        self.store = store

    def login(self, user, ttl_detik=3600):
        return self.store.buat(user, ttl_detik)

    def logout(self, token):
        self.store.hapus(token)

    def profil(self, token):
        user = self.store.ambil(token)
        return (200, {"user": user}) if user else (401, {"error": "sesi tidak valid"})


class LoadBalancer:
    def __init__(self, instances):
        self.instances = instances
        self._giliran = 0

    def sehat_saja(self):
        return [i for i in self.instances if i.sehat]

    def pilih(self):
        sehat = self.sehat_saja()
        if not sehat:
            return None
        inst = sehat[self._giliran % len(sehat)]  # round-robin
        self._giliran += 1
        return inst

    def profil(self, token):
        inst = self.pilih()
        if inst is None:
            return 503, {"error": "tidak ada instance sehat"}
        status, body = inst.profil(token)
        return status, {**body, "dilayani": inst.nama}


def main():
    # --- 1. Masalah session lokal ---
    a_lokal, b_lokal = InstanceLokal("A"), InstanceLokal("B")
    token = a_lokal.login("melatix")
    assert a_lokal.profil(token)[0] == 200
    status_b, _ = b_lokal.profil(token)
    assert status_b == 401, "session lokal harus GAGAL dikenali instance B"
    print("PASS  session lokal: login di A, profil via B -> 401 (masalah terbukti)")

    # --- 2. Refactor shared store ---
    store = SharedSessionStore()
    a = InstanceStateless("A", store)
    b = InstanceStateless("B", store)
    lb = LoadBalancer([a, b])

    token = a.login("melatix")  # login lewat A
    status, body = b.profil(token)  # request berikut mendarat di B
    assert status == 200 and body["user"] == "melatix"
    print("PASS  shared store: login di A, profil dari B -> 200")

    # --- 3. Health check: A tidak sehat -> semua request ke B ---
    a.sehat = False
    assert lb.sehat_saja() == [b]
    for _ in range(4):
        status, body = lb.profil(token)
        assert status == 200 and body["dilayani"] == "B"
    print("PASS  A tidak sehat: LB hanya meneruskan ke B, request tetap 200")
    a.sehat = True

    # --- 4. Logout ditolak di kedua instance ---
    a.logout(token)
    assert a.profil(token)[0] == 401 and b.profil(token)[0] == 401
    print("PASS  logout: token ditolak A dan B")

    # --- 5. Token kedaluwarsa ditolak di kedua instance ---
    token_exp = b.login("melatix", ttl_detik=-1)  # sudah lewat expiry
    assert a.profil(token_exp)[0] == 401 and b.profil(token_exp)[0] == 401
    print("PASS  expired: token kedaluwarsa ditolak A dan B")

    # --- 6. Semua instance tidak sehat -> 503 jujur ---
    a.sehat = b.sehat = False
    token2 = store.buat("melatix")
    assert lb.profil(token2)[0] == 503
    print("PASS  semua instance tidak sehat -> 503")

    print(
        "\nKesimpulan: sticky session (LB menempelkan user ke instance yang sama) "
        "memang menambal session lokal, tapi rapuh - instance mati berarti sesi "
        "hilang, dan beban tidak bisa dibagi rata. Shared session store membuat "
        "instance benar-benar stateless sehingga LB bebas mengarahkan request ke "
        "mana pun dan instance bisa ditambah/diganti kapan saja. Harganya: store "
        "bersama menjadi titik kritis - ia bisa jadi bottleneck (setiap request "
        "membacanya) dan SPOF bila tidak direplikasi, jadi di produksi store "
        "seperti Redis harus di-cluster/direplikasi dan diberi TTL agar tidak "
        "membengkak."
    )
    print("\n502 OK: semua assert lulus.")


if __name__ == "__main__":
    main()
