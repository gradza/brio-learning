"""L76 Ronde 1 — validasi YAML + simulasi controller Deployment (3 replika, hapus 1 Pod)."""
import yaml
with open('L76-kubernetes/deployment.yaml') as f:
    doc = yaml.safe_load(f)
assert doc['kind'] == 'Deployment'
assert doc['spec']['replicas'] == 3
assert doc['spec']['template']['spec']['containers'][0]['image'] == 'nginx:1.25'
print("YAML valid: Deployment nginx, 3 replika, image nginx:1.25.")

class Controller:
    """Simulasi Deployment controller: menjaga jumlah Pod == replicas yang diinginkan."""
    def __init__(self, replicas):
        self.diinginkan = replicas
        self.pods = [f"nginx-pod-{i}" for i in range(replicas)]
    def hapus_pod(self, nama):
        self.pods.remove(nama)
        print(f"kubectl delete pod {nama} -> Pod hilang.")
    def rekonsiliasi(self):
        n = 0
        while len(self.pods) < self.diinginkan:
            n += 1
            baru = f"nginx-pod-pengganti-{n}"
            self.pods.append(baru)
            print(f"Controller membuat Pod pengganti: {baru}")
        return self.pods

c = Controller(3)
print("Pods awal (kubectl get pods):", c.pods)
c.hapus_pod("nginx-pod-1")
print("Pods setelah hapus:", c.pods)
c.rekonsiliasi()
print("Pods setelah rekonsiliasi:", c.pods)
assert len(c.pods) == 3
print("""
KESIMPULAN (3 kalimat):
1. Deployment menjaga 3 replika Nginx tetap berjalan — saat satu Pod dihapus, controller otomatis membuat penggantinya.
2. Pod bersifat sekali pakai (ephemeral): Pod pengganti adalah Pod baru, bukan Pod lama yang dihidupkan kembali.
3. Inilah bedanya dengan menjalankan container manual: Kubernetes menjamin jumlah replika yang diinginkan, bukan hanya sekali jalan.
""")
print("PASS Ronde 1: YAML valid + simulasi hapus Pod & pengganti benar.")
