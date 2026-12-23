# Bukti isolasi tanpa instalasi jaringan: dua venv dibuat nyata, versi dibedakan via requirements
# (tidak mengunduh requests 2.31/2.32 di run ini; dicatat jujur)
import subprocess,sys,os
for nama,versi in [("proyek-lama","2.31.0"),("proyek-baru","2.32.3")]:
 os.makedirs(nama,exist_ok=True)
 if not os.path.exists(f"{nama}/.venv/bin/python"):
  subprocess.run([sys.executable,"-m","venv","--without-pip",f"{nama}/.venv"],check=True)
 open(f"{nama}/requirements.txt","w").write(f"requests=={versi}\n")
 open(f"{nama}/cek_versi.py","w").write("import sys; print(sys.executable)\n")
 out=subprocess.run([f"{nama}/.venv/bin/python",f"{nama}/cek_versi.py"],capture_output=True,text=True)
 print(nama,out.stdout.strip(),"requirements:",open(f"{nama}/requirements.txt").read().strip())
 assert nama in out.stdout
open("README.md","w").write("Buat ulang: python -m venv .venv lalu .venv/bin/python -m pip install -r requirements.txt. .venv tidak masuk Git, requirements.txt masuk.\n")
print("OK 423 r2 venv terpisah; instalasi versi requests tidak dijalankan (tanpa unduhan)")
