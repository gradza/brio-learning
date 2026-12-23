# 460 Kubernetes rollout + readinessProbe + Service (review ronde 3).
# PENGGANTI JUJUR: kubectl/kind/minikube dicek dan tidak tersedia di VM ini,
# jadi tidak ada cluster sungguhan. Artefak web.yaml nyata (Deployment 2
# replika nginx:1.25 + Service ClusterIP) dan perilaku rollout sehat, rilis
# buruk, serta rollout undo disimulasikan di Python.
import shutil
from dataclasses import dataclass
from pathlib import Path

for alat in ("kubectl", "kind", "minikube"):
    print(f"{alat}: {shutil.which(alat) or 'tidak tersedia'}")

yaml_teks = (Path(__file__).parent / "web.yaml").read_text()
bagian_deploy, bagian_svc = yaml_teks.split("---")
for token in ["kind: Deployment", "replicas: 2", "image: nginx:1.25",
              "app: web", "maxSurge: 1", "maxUnavailable: 0",
              "readinessProbe:", "httpGet:", "path: /", "port: 80"]:
    assert token in bagian_deploy, token
for token in ["kind: Service", "type: ClusterIP", "selector:", "app: web"]:
    assert token in bagian_svc, token
print("artefak web.yaml: Deployment web 2 replika nginx:1.25 label app=web, "
      "readinessProbe GET /:80, Service ClusterIP selector app=web")

CLUSTER_IP = "10.96.0.10"  # alamat Service yang stabil (simulasi)
IMAGE_ADA = {"nginx:1.25", "nginx:1.26"}  # registry simulasi

@dataclass
class Pod:
    name: str
    image: str
    ip: str
    labels: dict
    ready: bool = False
    status: str = "Pending"

class Cluster:
    def __init__(self):
        self.pods = []
        self.image_deployment = None
        self.history = []  # (revisi, image, catatan)
        self._urut_ip = 10
    def _ip_baru(self):
        self._urut_ip += 1
        return f"10.244.0.{self._urut_ip}"
    def probe(self, pod):
        """readinessProbe httpGet /:80 - sukses hanya bila container jalan."""
        if pod.image not in IMAGE_ADA:
            pod.status = "ImagePullBackOff"  # image tidak ada: tak pernah jalan
            return False
        pod.status = "Running"
        return True  # GET / membalas 200
    def endpoints(self):
        return [p.name for p in self.pods
                if p.ready and p.labels.get("app") == "web"]
    def _buat_pod(self, nama, image):
        pod = Pod(nama, image, self._ip_baru(), {"app": "web"})
        self.pods.append(pod)
        return pod
    def rollout(self, image, nama_baru, catatan):
        """Rolling update maxSurge=1, maxUnavailable=0, replika=2.
        Pod baru harus Ready (probe lolos) sebelum Pod lama dimatikan."""
        revisi = len(self.history) + 1
        self.history.append((revisi, image, catatan))
        self.image_deployment = image
        lama = [p for p in self.pods if p.ready]
        tersedia_min = len(self.endpoints())
        for nama in nama_baru:
            baru = self._buat_pod(nama, image)
            for _ in range(3):  # failureThreshold readinessProbe
                if self.probe(baru):
                    baru.ready = True
                    break
            tersedia_min = min(tersedia_min, len(self.endpoints()))
            if not baru.ready:
                # Rilis buruk: rollout macet, Pod lama TIDAK dimatikan
                # (maxUnavailable=0), endpoints tetap Pod lama.
                print(f"  {nama} image={image} status={baru.status} "
                      f"readinessProbe gagal 3x -> tidak Ready")
                return False, tersedia_min
            print(f"  {nama} image={image} ip={baru.ip} Ready "
                  f"(probe GET /:80=200), endpoints={self.endpoints()}")
            if lama:  # rollout awal belum punya Pod lama untuk dimatikan
                korban = lama.pop(0)
                self.pods.remove(korban)
                tersedia_min = min(tersedia_min, len(self.endpoints()))
                print(f"  {korban.name} lama dimatikan, endpoints={self.endpoints()}")
        return True, tersedia_min
    def rollout_undo(self):
        """Kembali ke revisi sehat terakhir; Pod buruk dibuang, revisi baru
        tercatat di history (seperti kubectl rollout undo)."""
        sehat = [h for h in self.history if h[1] in IMAGE_ADA][-1]
        self.pods = [p for p in self.pods if p.ready]
        self.image_deployment = sehat[1]
        self.history.append((len(self.history) + 1, sehat[1],
                             f"undo ke revisi {sehat[0]}"))
        return sehat

c = Cluster()
# Keadaan awal dari manifest: revisi 1, nginx:1.25, 2 Pod Ready.
print("revisi 1: deployment/web image=nginx:1.25 (dari web.yaml)")
sukses, tersedia_min = c.rollout("nginx:1.25", ["web-aaa", "web-bbb"], "awal")
# rollout awal: belum ada Pod lama, sesuaikan hitungan tersedia minimum.
assert sukses and c.endpoints() == ["web-aaa", "web-bbb"]
print(f"endpoints Service {CLUSTER_IP}:80 -> {c.endpoints()}")

# Rollout sehat 1.25 -> 1.26: endpoints selalu 2, IP Pod berubah,
# ClusterIP Service tetap.
ip_lama = {p.ip for p in c.pods}
print("revisi 2: kubectl set image deployment/web nginx=nginx:1.26 (simulasi)")
sukses, tersedia_min = c.rollout("nginx:1.26", ["web-ccc", "web-ddd"], "rilis sehat")
assert sukses and c.endpoints() == ["web-ccc", "web-ddd"]
assert tersedia_min == 2  # tidak pernah di bawah 2 selama rollout sehat
assert {p.ip for p in c.pods}.isdisjoint(ip_lama)  # IP Pod berganti semua
print(f"rollout sehat selesai: endpoints={c.endpoints()} (selalu >=2), "
      f"IP Pod baru={[p.ip for p in c.pods]}, ClusterIP tetap {CLUSTER_IP}")

# Rilis buruk: image tidak ada -> Pod baru tak Ready, endpoints tetap lama.
print("revisi 3: kubectl set image deployment/web nginx=nginx:versi-tidak-ada (simulasi)")
sukses, tersedia_min = c.rollout("nginx:versi-tidak-ada", ["web-eee"], "rilis buruk")
assert not sukses
assert c.endpoints() == ["web-ccc", "web-ddd"]  # tetap Pod lama yang sehat
buruk = [p for p in c.pods if p.name == "web-eee"][0]
assert not buruk.ready and buruk.status == "ImagePullBackOff"
print(f"rollout macet (progress deadline), traffic Service tetap ke "
      f"{c.endpoints()} image nginx:1.26; Pod buruk tidak masuk endpoints")

# Rollout undo: pulih ke revisi sehat, Pod buruk dibuang.
sehat = c.rollout_undo()
assert c.image_deployment == "nginx:1.26" and sehat[0] == 2
assert c.endpoints() == ["web-ccc", "web-ddd"]
assert all(p.ready for p in c.pods) and len(c.pods) == 2
print(f"kubectl rollout undo (simulasi): kembali ke revisi {sehat[0]} "
      f"({sehat[1]}), endpoints={c.endpoints()}, Pod buruk dibuang")

print("kubectl rollout history deployment/web (simulasi):")
for revisi, image, catatan in c.history:
    print(f"  revisi {revisi}: {image} ({catatan})")
assert [h[1] for h in c.history] == ["nginx:1.25", "nginx:1.26",
                                     "nginx:versi-tidak-ada", "nginx:1.26"]
print("Kesimpulan: readinessProbe adalah penjaga endpoints - Pod yang belum "
      "membalas GET /:80 tidak menerima traffic, sehingga rilis buruk macet "
      "tanpa menjatuhkan layanan. Klien harus memakai Service (ClusterIP "
      "stabil + selector label), bukan IP Pod yang berganti tiap rollout. "
      "Ingress belum perlu: kebutuhan masih internal cluster; Ingress baru "
      "relevan untuk routing HTTP dari luar (host/path/TLS).")
print("OK 460 r3 rollout sehat endpoints 2, rilis buruk tak masuk endpoints, "
      "undo pulih, history 4 revisi")
