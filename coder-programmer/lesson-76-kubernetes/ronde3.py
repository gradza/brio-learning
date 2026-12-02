"""L76 Ronde 3 — latihan BARU: bandingkan Deployment vs StatefulSet vs DaemonSet + label selector."""
import yaml
# StatefulSet & DaemonSet minimal — validasi struktur
stateful = yaml.safe_load("""
apiVersion: apps/v1
kind: StatefulSet
metadata: {name: db}
spec:
  serviceName: db
  replicas: 3
  selector: {matchLabels: {app: db}}
  template:
    metadata: {labels: {app: db}}
    spec:
      containers: [{name: db, image: postgres:16}]
""")
daemon = yaml.safe_load("""
apiVersion: apps/v1
kind: DaemonSet
metadata: {name: log-collector}
spec:
  selector: {matchLabels: {app: log}}
  template:
    metadata: {labels: {app: log}}
    spec:
      containers: [{name: log, image: fluent-bit:2}]
""")
assert stateful['kind'] == 'StatefulSet' and daemon['kind'] == 'DaemonSet'
print("StatefulSet (db, 3 replika, identitas stabil) & DaemonSet (log di tiap node) tervalidasi.")
print("""
Perbandingan:
- Deployment: aplikasi stateless (nginx, API) — Pod bisa diganti sembarangan.
- StatefulSet: butuh identitas & penyimpanan stabil (database) — Pod punya nama & volume tetap.
- DaemonSet: satu Pod di SETIAP node (agen log/monitoring) — jumlah ikut jumlah node.
""")
# Label selector: Pod tanpa label app=nginx tidak dikelola Deployment nginx
pods = [{'nama': 'a', 'label': {'app': 'nginx'}}, {'nama': 'b', 'label': {'app': 'lain'}}]
dikelola = [p['nama'] for p in pods if p['label'].get('app') == 'nginx']
assert dikelola == ['a']
print("Selector matchLabels app=nginx hanya mengelola Pod 'a', bukan 'b'. OK")
print("PASS Ronde 3: Deployment vs StatefulSet vs DaemonSet + label selector benar.")
