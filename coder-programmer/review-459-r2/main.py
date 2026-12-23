# 459 Insiden deployment VPS (review ronde 2).
# PENGGANTI JUJUR: TIDAK ada VPS sungguhan yang disentuh. Diagnosis berlapis
# DNS/firewall/systemd/Nginx disimulasikan dari bukti log/status/ss/curl
# buatan yang konsisten; artefak nginx.conf + app.service + catatan insiden
# adalah berkas nyata di folder ini dan diperiksa isinya.
from pathlib import Path
HERE = Path(__file__).parent
nginx = (HERE / "nginx.conf").read_text()
unit = (HERE / "app.service").read_text()
catatan = (HERE / "CATATAN-INSIDEN.md").read_text()
assert "proxy_pass http://127.0.0.1:3000;" in nginx and "3001" not in nginx.split("proxy_pass")[1].split(";")[0]
assert "return 301 https://$host$request_uri;" in nginx
assert "Restart=on-failure" in unit and "Environment=PORT=3000" in unit
assert "502" in catatan and "nginx -t" in catatan

# Keadaan awal simulasi
keadaan = {
    "dns_benar": True,            # dig +short -> IP VPS
    "firewall_80_443": True,      # ufw allow 80,443
    "app_aktif": False,           # systemctl status app: inactive (dead)
    "app_port": 3000,             # ss -tlnp: node 127.0.0.1:3000 (setelah hidup)
    "nginx_upstream_port": 3001,  # SALAH: sisa konfigurasi lama
    "nginx_config_valid": True,
}
log = []  # urutan tindakan, untuk membuktikan nginx -t sebelum reload

def curl(target):
    if target == "http://app.contoh.id/":
        return 301  # redirect HTTP -> HTTPS
    if target == "https://app.contoh.id/":
        if not keadaan["dns_benar"] or not keadaan["firewall_80_443"]:
            return 0  # tidak terhubung sama sekali, bukan 502
        if not keadaan["app_aktif"]:
            return 502
        return 200 if keadaan["nginx_upstream_port"] == keadaan["app_port"] else 502
    if target == "http://localhost:3000/":
        return 200 if keadaan["app_aktif"] else 0
    if target == "http://localhost:3001/":
        return 0  # connection refused: tidak ada yang mendengar
    raise ValueError(target)

print("gejala awal HTTPS:", curl("https://app.contoh.id/"))
assert curl("https://app.contoh.id/") == 502
# Lapisan 1-2: DNS & firewall bersih -> 502 berarti nginx hidup tapi upstream gagal.
print("dig app.contoh.id -> IP VPS benar; ufw: 80/443 ALLOW; TCP 443 tersambung")
assert keadaan["dns_benar"] and keadaan["firewall_80_443"]

# Lapisan 3: systemd mati. Restart menghidupkan proses di port 3000.
print("systemctl status app: inactive (dead) -> systemctl restart app")
log.append("systemctl restart app"); keadaan["app_aktif"] = True
print("ss -tlnp: node mendengar 127.0.0.1:3000; curl localhost:3000 ->", curl("http://localhost:3000/"))
assert curl("http://localhost:3000/") == 200
# Masih 502 lewat nginx: masalah belum selesai, lanjut lapisan 4.
assert curl("https://app.contoh.id/") == 502
print("HTTPS masih 502; error log: connect() failed (111) upstream 127.0.0.1:3001")
print("curl localhost:3001 -> connection refused (0); proxy_pass salah port 3001 vs app 3000")
assert curl("http://localhost:3001/") == 0

# Lapisan 4: perbaiki upstream, uji konfigurasi DULU, baru reload.
keadaan["nginx_upstream_port"] = 3000
log.append("edit proxy_pass 3001 -> 3000")
log.append("nginx -t")
assert keadaan["nginx_config_valid"], "nginx -t harus sukses sebelum reload"
log.append("systemctl reload nginx")
assert log.index("nginx -t") < log.index("systemctl reload nginx")
print("urutan tindakan:", " | ".join(log))
assert curl("https://app.contoh.id/") == 200
assert curl("http://app.contoh.id/") == 301
print(f"hasil akhir: HTTP={curl('http://app.contoh.id/')} (301 ke HTTPS), "
      f"HTTPS={curl('https://app.contoh.id/')}, localhost:3000={curl('http://localhost:3000/')}")
print("Dua akar masalah: proses mati tanpa Restart, dan upstream port basi. "
      "Diagnosis dari bukti per lapisan menghindarkan tebak-tebakan.")
print("OK 459 r2 502 terdiagnosis DNS/firewall/systemd/upstream, nginx -t sebelum reload, 200+301")
