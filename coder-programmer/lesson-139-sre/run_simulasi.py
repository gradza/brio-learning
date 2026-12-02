"""Driver simulasi L139: start server -> health 200 -> kill -> health 0 -> restart -> health 200."""
import subprocess, sys, time, urllib.request

def health():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as r:
            return r.status
    except Exception:
        return 0

p = subprocess.Popen([sys.executable, "api_latihan.py"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
print("health sebelum mati:", health())
p.terminate(); p.wait(); time.sleep(0.5)
print("health saat mati:", health(), "(0 = connection refused, API down)")
p = subprocess.Popen([sys.executable, "api_latihan.py"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
print("health sesudah restart:", health())
p.terminate(); p.wait()
print("server stopped; runbook diikuti: deteksi -> cek proses/log -> restart (bukan rollback, bukan deploy gagal)")
