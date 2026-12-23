# Venv nyata terpisah; instalasi requests tidak diunduh di run ini (dicatat jujur)
import subprocess,sys,os,shutil
for nama,versi in [("proyek-lama","2.28.2"),("proyek-baru","2.32.3")]:
 os.makedirs(nama,exist_ok=True)
 if not os.path.exists(f"{nama}/.venv/bin/python"):
  subprocess.run([sys.executable,"-m","venv","--without-pip",f"{nama}/.venv"],check=True)
 open(f"{nama}/requirements.txt","w").write(f"requests=={versi}\nurllib3==2.2.2\ncertifi==2024.7.4\n")
 open(f"{nama}/cek_versi.py","w").write("import sys; print(sys.executable)\n")
 out=subprocess.run([f"{nama}/.venv/bin/python",f"{nama}/cek_versi.py"],capture_output=True,text=True)
 print(nama,out.stdout.strip(),versi); assert nama in out.stdout
# pindah komputer: hapus .venv proyek-baru, buat ulang
shutil.rmtree("proyek-baru/.venv")
subprocess.run([sys.executable,"-m","venv","--without-pip","proyek-baru/.venv"],check=True)
out=subprocess.run(["proyek-baru/.venv/bin/python","proyek-baru/cek_versi.py"],capture_output=True,text=True)
print("pulih",out.stdout.strip()); assert "proyek-baru" in out.stdout
open("proyek-baru/README.md","w").write(".venv boleh dihapus/dibuat ulang dari requirements.txt yang dikunci ==. Versi target sebelum/sesudah: requests==2.32.3 (instalasi tidak dijalankan, tanpa unduhan).\n")
print("OK 423 r3")
