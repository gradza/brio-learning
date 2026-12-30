"""Simulasi jujur pola state Flutter: store + listener (setState -> rebuild). Flutter TIDAK terpasang di mesin ini."""
class Store:
    def __init__(self): self.count=0; self._listeners=[]; self.rebuilds=0
    def listen(self, fn): self._listeners.append(fn)
    def set_state(self, mutate):
        mutate(self)                      # ubah state di dalam setState
        self.rebuilds+=1                  # framework menjadwalkan rebuild
        for fn in self._listeners: fn(self.count)
if __name__=="__main__":
    s=Store(); seen=[]; s.listen(seen.append)
    s.set_state(lambda st: setattr(st,"count",st.count+1))
    s.set_state(lambda st: setattr(st,"count",st.count+1))
    assert s.count==2 and seen==[1,2] and s.rebuilds==2
    s.count=99                            # ubah TANPA setState: tampilan tidak tahu
    assert seen==[1,2], "listener tidak boleh terpanggil tanpa setState"
    print("537 OK simulasi setState/rebuild; main.dart ditulis, tidak dikompilasi (flutter absen)")
