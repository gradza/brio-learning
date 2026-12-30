
# Simulasi jujur model React: useState queue + immutable update + useEffect deps.
# (Tidak ada runtime React di VM ini; yang dilatih logika state-nya.)
class State:
    def __init__(self, awal): self.nilai=awal; self.antrean=[]
    def set(self, ubah): self.antrean.append(ubah)       # setter mengantre, tidak langsung
    def render(self):                                     # React memproses antrean saat render
        for u in self.antrean:
            self.nilai = u(self.nilai) if callable(u) else u
        self.antrean=[]; return self.nilai

class Effect:
    def __init__(self, fn): self.fn=fn; self.deps_lama=None; self.jalan=0
    def render(self, deps):
        if deps != self.deps_lama:                        # hanya jalan bila deps berubah
            self.fn(); self.jalan+=1; self.deps_lama=list(deps)

def tambah_tugas(tugas, teks):                            # array BARU, bukan mutasi
    return tugas + [{"id": len(tugas)+1, "teks": teks, "selesai": False}]
def tandai_selesai(tugas, id_):
    return [{**t, "selesai": True} if t["id"]==id_ else t for t in tugas]

if __name__ == "__main__":
    # Bentuk fungsi vs nilai basi:
    s=State(0); s.set(lambda v: v+1); s.set(lambda v: v+1); s.set(lambda v: v+1)
    assert s.render()==3                                  # tiap updater lihat nilai terbaru
    basi=State(0); jumlah=basi.nilai
    basi.set(jumlah+1); basi.set(jumlah+1)                 # keduanya dari snapshot 0
    assert basi.render()==1                               # satu increment hilang!
    # Daftar tugas immutable + nilai turunan tanpa state tambahan:
    tugas=[]; tugas=tambah_tugas(tugas,"belajar"); tugas=tambah_tugas(tugas,"latihan")
    sebelum=tugas; tugas=tandai_selesai(tugas,1)
    assert sebelum[0]["selesai"] is False and tugas[0]["selesai"] is True
    belum=sum(1 for t in tugas if not t["selesai"])       # derived, bukan state
    assert belum==1
    # useEffect: deps [kata] -> jalan hanya saat kata berubah (judul dokumen)
    judul=[]; eff=Effect(lambda: judul.append("render"))
    for kata in ["", "a", "a", "ab"]: eff.render([kata])
    assert eff.jalan==3
    print("OK 579: functional update 3 vs basi 1; immutable todo; effect deps")
