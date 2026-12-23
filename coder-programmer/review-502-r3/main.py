"""Review 502 ronde 3 — Load balancing & session store (stdlib saja).

Tiga instance (A, B, C) di belakang load balancer round-robin yang hanya
mengirim ke instance sehat (health check).

Mode lama : session disimpan LOKAL di instance tempat login (sessionLokal).
            Request berikutnya yang mendarat di instance lain gagal
            ("session tidak dikenal") — inilah masalah sticky session.
Mode bersama: session disimpan di sharedSessionStore yang diakses semua
            instance (stateless terhadap instance). Request boleh mendarat
            di mana saja; instance mati di tengah jalan pun tidak masalah.
"""

# --------------------------------------------------------------- komponen


class SharedSessionStore:
    """Penyimpanan session bersama (di dunia nyata: Redis/DB terpisah)."""

    def __init__(self):
        self._data = {}

    def simpan(self, token, user):
        self._data[token] = user

    def ambil(self, token):
        return self._data.get(token)


class Instance:
    def __init__(self, nama, shared_store=None):
        self.nama = nama
        self.session_lokal = {}          # hanya dikenal instance ini
        self.shared = shared_store       # None pada mode lama
        self.hidup = True

    def health_check(self):
        return self.hidup

    def login(self, token, user):
        if self.shared is not None:
            self.shared.simpan(token, user)
        else:
            self.session_lokal[token] = user
        return f"login {user} di instance {self.nama}"

    def tangani(self, token):
        """True bila session dikenal instance ini."""
        if self.shared is not None:
            return self.shared.ambil(token) is not None
        return token in self.session_lokal


class LoadBalancer:
    """Round-robin, hanya ke instance yang lolos health check."""

    def __init__(self, instances):
        self.instances = instances
        self._berikutnya = 0

    def pilih(self):
        for _ in range(len(self.instances)):
            inst = self.instances[self._berikutnya % len(self.instances)]
            self._berikutnya += 1
            if inst.health_check():
                return inst
        return None  # semua mati

    def kirim(self, token):
        inst = self.pilih()
        if inst is None:
            return None, False
        return inst.nama, inst.tangani(token)


# ------------------------------------------------------------------ skenario


def jalankan(label, instances, token, jumlah_request, matikan_setelah=None):
    """Kirim request bergantian; catat tujuan & hasil tiap request."""
    lb = LoadBalancer(instances)
    log, gagal = [], 0
    print(f"\n--- {label} ---")
    for i in range(1, jumlah_request + 1):
        tujuan, berhasil = lb.kirim(token)
        status = "OK   " if berhasil else "GAGAL"
        if not berhasil:
            gagal += 1
        baris = f"request {i}: -> instance {tujuan}  [{status}]"
        if not berhasil:
            baris += " session tidak dikenal di instance ini"
        print(baris)
        log.append((tujuan, berhasil))
        if matikan_setelah == i:
            instances[0].hidup = False
            print(f"   *** instance {instances[0].nama} DIMATIKAN di tengah jalan ***")
    return log, gagal


def main():
    token = "token-sesi-123"

    # === Mode lama: session lokal, login di A, 6 request bergantian B/C/A...
    a, b, c = Instance("A"), Instance("B"), Instance("C")
    print(a.login(token, "alice") + "  (session hanya ada di A)")
    # Mulai dari B agar terlihat: hanya request yang kebetulan ke A yang lolos.
    lb_awal = LoadBalancer([b, c, a])
    log_lama, gagal_lama = [], 0
    print("\n--- Mode LAMA (sessionLokal per instance) ---")
    for i in range(1, 7):
        tujuan, berhasil = lb_awal.kirim(token)
        print(f"request {i}: -> instance {tujuan}  "
              f"[{'OK   ' if berhasil else 'GAGAL'}]"
              + ("" if berhasil else " session tidak dikenal di instance ini"))
        log_lama.append((tujuan, berhasil))
        gagal_lama += 0 if berhasil else 1
    assert [t for t, _ in log_lama] == ["B", "C", "A", "B", "C", "A"]
    assert gagal_lama == 4, f"mode lokal harusnya gagal 4 dari 6, dapat {gagal_lama}"

    # === Mode bersama/stateless: sharedSessionStore, A dimatikan di tengah
    store = SharedSessionStore()
    a2, b2, c2 = (Instance(n, shared_store=store) for n in "ABC")
    print("\n" + a2.login(token, "alice") + "  (session di sharedSessionStore)")
    log_bersama, gagal_bersama = jalankan(
        "Mode BERSAMA (sharedSessionStore), A mati setelah request 3",
        [a2, b2, c2], token, 6, matikan_setelah=3)
    assert gagal_bersama == 0, "mode bersama tidak boleh ada yang gagal"
    assert all(t != "A" for t, _ in log_bersama[3:]), \
        "health check: instance mati tidak boleh menerima request"

    # === Health check: A sehat lagi -> kembali menerima request
    a2.hidup = True
    lb = LoadBalancer([a2, b2, c2])
    tujuan_setelah_sembuh = [lb.kirim(token)[0] for _ in range(3)]
    print(f"\nHealth check: A hidup lagi, 3 request berikutnya -> {tujuan_setelah_sembuh}")
    assert "A" in tujuan_setelah_sembuh, "instance sehat lagi harus menerima request"

    # === Perbandingan & kesimpulan
    print("\n=== PERBANDINGAN ===")
    print(f"session lokal  : {gagal_lama}/6 request GAGAL "
          f"(hanya yang mendarat di A yang lolos)")
    print(f"session bersama: {gagal_bersama}/6 request gagal, "
          f"termasuk setelah A dimatikan di tengah jalan")
    print("\nKesimpulan: dengan session bersama, instance menjadi stateless "
          "sehingga scale out tinggal menambah instance tanpa sticky session, "
          "dan request bebas mendarat di instance mana pun. Bila satu instance "
          "mati, health check mengalihkan trafik ke yang sehat dan session "
          "pengguna tetap utuh, jadi pemulihan tidak memaksa login ulang.")

    print("\nSEMUA ASSERT LULUS.")


if __name__ == "__main__":
    main()
