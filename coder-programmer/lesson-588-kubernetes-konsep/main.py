
# Kubernetes: Deployment menjaga keadaan diinginkan; Service menyeimbangkan Pod.
class Pod:
    def __init__(self,nama,versi): self.nama=nama; self.versi=versi; self.hidup=True
class Deployment:
    def __init__(self,replicas,versi): self.ingin=replicas; self.versi=versi; self.pods=[]; self._n=0
    def rekonsiliasi(self):
        self.pods=[p for p in self.pods if p.hidup and p.versi==self.versi]
        while len(self.pods)<self.ingin:
            self._n+=1; self.pods.append(Pod(f"app-{self._n}",self.versi))
        self.pods=self.pods[:self.ingin]
        return len(self.pods)
class Service:
    def __init__(self,dep): self.dep=dep; self.giliran=0
    def kirim(self):
        hidup=[p for p in self.dep.pods if p.hidup]
        if not hidup: return None
        pod=hidup[self.giliran%len(hidup)]; self.giliran+=1; return pod.nama

if __name__=="__main__":
    dep=Deployment(replicas=3,versi="v1"); assert dep.rekonsiliasi()==3
    svc=Service(dep)
    tujuan=[svc.kirim() for _ in range(6)]
    assert len(set(tujuan))==3                            # tersebar ke 3 Pod
    dep.pods[0].hidup=False                                # satu Pod mati
    assert dep.rekonsiliasi()==3                           # diganti otomatis
    assert all(p.hidup for p in dep.pods)
    dep.ingin=5; assert dep.rekonsiliasi()==5              # scale ke 5
    dep.ingin=2; assert dep.rekonsiliasi()==2              # scale turun
    dep.versi="v2"; dep.rekonsiliasi()                     # rolling update versi
    assert all(p.versi=="v2" for p in dep.pods)
    print("OK 588: 3 Pod, mati diganti, scale 5->2, versi v2, Service round-robin")
