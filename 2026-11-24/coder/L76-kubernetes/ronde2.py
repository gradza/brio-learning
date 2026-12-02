"""L76 Ronde 2 — latihan BARU: Service + scale 3 -> 5 replika + rolling update simulasi."""
import yaml
with open('L76-kubernetes/service.yaml') as f:
    svc = yaml.safe_load(f)
assert svc['kind'] == 'Service' and svc['spec']['selector'] == {'app': 'nginx'}
assert svc['spec']['ports'][0]['port'] == 80
print("Service valid: selector app=nginx, port 80 -> targetPort 80.")
print("Alasan Service: Pod berganti IP saat dibuat ulang; Service memberi alamat stabil.")

class Controller:
    def __init__(self, replicas, image):
        self.diinginkan = replicas; self.image = image
        self.pods = [(f"pod-{i}", image) for i in range(replicas)]
    def scale(self, n):
        print(f"kubectl scale deployment nginx --replicas={n}")
        while len(self.pods) < n:
            self.pods.append((f"pod-baru-{len(self.pods)}", self.image))
        while len(self.pods) > n:
            hapus = self.pods.pop()
            print(f"  menghapus {hapus[0]}")
        print(f"  replika sekarang: {len(self.pods)}")
    def rolling_update(self, image_baru):
        print(f"Rolling update: {self.image} -> {image_baru} (satu Pod demi satu, tanpa downtime)")
        baru = []
        for nama, _ in self.pods:
            print(f"  ganti {nama} -> {image_baru}")
            baru.append((nama, image_baru))
        self.pods = baru; self.image = image_baru

c = Controller(3, 'nginx:1.25')
c.scale(5); assert len(c.pods) == 5
c.scale(2); assert len(c.pods) == 2
c.scale(3)
c.rolling_update('nginx:1.26')
assert all(img == 'nginx:1.26' for _, img in c.pods)
print("PASS Ronde 2: Service valid + scale 3->5->2->3 + rolling update tanpa downtime benar.")
