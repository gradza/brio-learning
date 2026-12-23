# 460 Kubernetes Deployment + Service (review ronde 2).
# PENGGANTI JUJUR: kubectl/kind/minikube dicek dan tidak tersedia di VM ini,
# jadi tidak ada cluster sungguhan. Artefak web.yaml nyata (keadaan awal
# salah selector) + simulasi selector/endpoints/rolling update di Python.
import shutil
from pathlib import Path

for alat in ("kubectl", "kind", "minikube"):
    print(f"{alat}: {shutil.which(alat) or 'tidak tersedia'}")

yaml_teks = (Path(__file__).parent / "web.yaml").read_text()
assert "replicas: 2" in yaml_teks and "image: nginx:1.25" in yaml_teks
bagian_deploy, bagian_svc = yaml_teks.split("---")
assert "tier: frontend" in bagian_deploy and "app: web" in bagian_deploy
assert "tier: api" in bagian_svc  # kesalahan yang harus didiagnosis

# Pod yang dibuat Deployment (label dari template)
pods = [{"name": f"web-{i}", "labels": {"app": "web", "tier": "frontend"},
         "image": "nginx:1.25", "ready": True} for i in (1, 2)]

def endpoints(selector):
    return [p["name"] for p in pods
            if p["ready"] and all(p["labels"].get(k) == v for k, v in selector.items())]

selector_salah = {"app": "web", "tier": "api"}
selector_benar = {"app": "web", "tier": "frontend"}
print("selector Service awal", selector_salah, "-> endpoints:", endpoints(selector_salah))
assert endpoints(selector_salah) == []  # Service ada, tapi tidak menunjuk Pod mana pun
print("diagnosis: label Pod tier=frontend, selector minta tier=api -> endpoints kosong, "
      "traffic ClusterIP tidak punya tujuan (bukan Pod yang rusak)")
print("perbaikan: selector tier=frontend -> endpoints:", endpoints(selector_benar))
assert endpoints(selector_benar) == ["web-1", "web-2"]

# Rolling update image 1.25 -> 1.26, replicas=2, maxSurge=1, maxUnavailable=0:
# Pod baru siap dulu sebelum Pod lama dimatikan; tersedia tidak pernah < 2.
langkah = [
    ("awal",            ["1.25", "1.25"], 2),
    ("surge pod baru",  ["1.25", "1.25", "1.26"], 3),
    ("matikan lama 1",  ["1.25", "1.26"], 2),
    ("surge pod baru",  ["1.25", "1.26", "1.26"], 3),
    ("matikan lama 2",  ["1.26", "1.26"], 2),
]
for nama, images, tersedia in langkah:
    print(f"{nama:16} pod={images} tersedia={tersedia}")
    assert tersedia >= 2 and len(images) == tersedia
assert langkah[-1][1] == ["1.26", "1.26"]
print("setelah update: kubectl set image deployment/web nginx=nginx:1.26 "
      "(di cluster sungguhan); rollback: kubectl rollout undo deployment/web")
print("Jangan edit Pod langsung: Pod dikelola ReplicaSet dari template Deployment; "
      "edit manual hilang saat Pod dibuat ulang dan tidak mengubah template. "
      "Ubah Deployment-nya, biarkan controller mengganti Pod.")
print("Ingress belum perlu: kebutuhan masih internal, ClusterIP cukup; Ingress "
      "baru relevan untuk routing HTTP dari luar cluster (host/path/TLS).")
print("OK 460 r2 endpoints kosong->2 sesudah selector diperbaiki, rolling 1.25->1.26 tanpa downtime")
