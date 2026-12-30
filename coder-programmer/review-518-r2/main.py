"""Review 518 ronde 2 — Load Balancing: simulasi waktu diskret (stdlib saja).

Instance A=100ms, B=500ms, C=100ms. 30 request datang tiap 50ms
(t=0..1450ms, hampir bersamaan). Tiap instance melayani satu request
pada satu waktu; request berikutnya antre di instance itu.
Strategi dibandingkan: round-robin vs least-connections.
Lalu skenario health check: C mati di tengah, sehat lagi.
Tidak ada sleep — semua dihitung sebagai event diskret.
"""

LATENSI = {"A": 100, "B": 500, "C": 100}
N_REQUEST = 30
JARAK_DATANG = 50  # ms antar request


class Instance:
    def __init__(self, nama):
        self.nama = nama
        self.latensi = LATENSI[nama]
        self.tersedia_pada = 0      # kapan instance bebas berikutnya
        self.interval = []          # (mulai, selesai) tiap request
        self.selesai = 0            # jumlah request yang ditugaskan & selesai

    def aktif_pada(self, t):
        """Request yang sudah ditugaskan ke sini dan belum selesai pada t
        (termasuk yang masih antre)."""
        return sum(1 for _, selesai in self.interval if selesai > t)

    def tugaskan(self, datang):
        mulai = max(datang, self.tersedia_pada)
        selesai = mulai + self.latensi
        self.tersedia_pada = selesai
        self.interval.append((mulai, selesai))
        self.selesai += 1
        return selesai


def simulasi(strategi, sehat=None):
    """sehat: dict nama->bool yang bisa berubah di tengah jalan lewat
    callback per indeks request; None = semua sehat terus."""
    instances = {nama: Instance(nama) for nama in LATENSI}
    urutan = list(LATENSI)
    penunjuk_rr = 0
    penugasan = []        # nama instance per request, urut indeks
    aktif_maks = {nama: 0 for nama in LATENSI}
    durasi_terlama = 0
    selesai_terakhir = 0

    for i in range(N_REQUEST):
        datang = i * JARAK_DATANG
        kandidat = [n for n in urutan if sehat is None or sehat(i, n)]
        assert kandidat, "minimal satu instance sehat"

        if strategi == "round-robin":
            # Bergiliran buta di antara yang sehat, tanpa peduli beban.
            while urutan[penunjuk_rr % len(urutan)] not in kandidat:
                penunjuk_rr += 1
            pilihan = urutan[penunjuk_rr % len(urutan)]
            penunjuk_rr += 1
        elif strategi == "least-connections":
            # Aktif paling sedikit; seri -> latensi terkecil, lalu nama.
            pilihan = min(
                kandidat,
                key=lambda n: (
                    instances[n].aktif_pada(datang),
                    LATENSI[n],
                    n,
                ),
            )
        else:
            raise ValueError(strategi)

        inst = instances[pilihan]
        selesai = inst.tugaskan(datang)
        penugasan.append(pilihan)
        durasi_terlama = max(durasi_terlama, selesai - datang)
        selesai_terakhir = max(selesai_terakhir, selesai)
        for nama, ins in instances.items():
            aktif_maks[nama] = max(aktif_maks[nama], ins.aktif_pada(datang))

    distribusi = {n: penugasan.count(n) for n in LATENSI}
    return {
        "strategi": strategi,
        "penugasan": penugasan,
        "distribusi": distribusi,
        "aktif_maks": aktif_maks,
        "durasi_terlama_ms": durasi_terlama,
        "selesai_terakhir_ms": selesai_terakhir,
    }


def cetak(hasil):
    print(f"[{hasil['strategi']}] distribusi={hasil['distribusi']} "
          f"aktif_maks={hasil['aktif_maks']} "
          f"durasi_terlama={hasil['durasi_terlama_ms']}ms "
          f"selesai_terakhir={hasil['selesai_terakhir_ms']}ms")
    print(f"  urutan: {''.join(hasil['penugasan'])}")


def main():
    rr = simulasi("round-robin")
    lc = simulasi("least-connections")
    cetak(rr)
    cetak(lc)

    # Round-robin membagi rata 10/10/10 — termasuk ke B yang 5x lebih lambat,
    # jadi antrean B menumpuk dan request terakhirnya menunggu sangat lama.
    assert rr["distribusi"] == {"A": 10, "B": 10, "C": 10}
    assert rr["aktif_maks"]["B"] >= 5, "antrean B harus menumpuk di RR"

    # Least-connections menghindari instance sibuk: B kebagian jauh lebih
    # sedikit dan durasi terlama jauh lebih pendek.
    assert lc["distribusi"]["B"] < rr["distribusi"]["B"]
    assert lc["durasi_terlama_ms"] < rr["durasi_terlama_ms"]
    assert sum(lc["distribusi"].values()) == N_REQUEST

    # Health check: C sehat untuk request 0-8, mati pada 9-20, sehat lagi 21-29.
    def sehat(i, nama):
        if nama == "C" and 9 <= i <= 20:
            return False
        return True

    hc = simulasi("round-robin", sehat=sehat)
    cetak(hc)
    tengah = hc["penugasan"][9:21]
    akhir = hc["penugasan"][21:]
    print(f"  saat C mati (req 9-20): {''.join(tengah)}; "
          f"setelah sehat (req 21-29): {''.join(akhir)}")
    assert "C" not in tengah, "request baru tidak boleh ke instance mati"
    assert "C" in akhir, "instance sehat lagi harus menerima request lagi"
    assert sum(hc["distribusi"].values()) == N_REQUEST

    print("PASS review-518: RR rata tapi B menumpuk, LC lebih cepat selesai, "
          "health check mengeluarkan & mengembalikan C")


if __name__ == "__main__":
    main()
