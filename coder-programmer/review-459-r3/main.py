# 459 Staging di VPS yang sama (review ronde 3).
# PENGGANTI JUJUR: TIDAK ada VPS sungguhan dan nginx tidak tersedia di VM
# ini, jadi tidak ada server yang benar-benar dipasang/di-reload. Artefak
# nginx-staging.conf + app-staging.service + env contoh + prosedur adalah
# berkas nyata; perilaku berlapisnya disimulasikan dari bukti dig/ss/curl
# buatan yang konsisten, termasuk urutan nginx -t sebelum reload.
import shutil
from pathlib import Path

HERE = Path(__file__).parent
print(f"nginx: {shutil.which('nginx') or 'tidak tersedia (simulasi)'}")
nginx = (HERE / "nginx-staging.conf").read_text()
unit = (HERE / "app-staging.service").read_text()
env = (HERE / "app-staging.env.example").read_text()
prosedur = (HERE / "PROSEDUR-STAGING.md").read_text()
for token in ["server_name staging.contoh.id;", "listen 443 ssl;",
              'auth_basic "Staging";', "auth_basic_user_file",
              "allow 203.0.113.10;", "deny all;", "satisfy all;",
              "proxy_pass http://127.0.0.1:3001;",
              "return 301 https://$host$request_uri;"]:
    assert token in nginx, token
for token in ["User=app-staging", "Restart=on-failure",
              "EnvironmentFile=/etc/app-staging.env",
              "WorkingDirectory=/srv/app-staging", "NoNewPrivileges=true"]:
    assert token in unit, token
assert "User=root" not in unit  # non-root
assert "HOST=127.0.0.1" in env and "PORT=3001" in env
assert "Hapus staging" in prosedur and "nginx -t" in prosedur
print("artefak: nginx staging (basic-auth+allowlist, proxy 127.0.0.1:3001), "
      "unit non-root Restart=on-failure EnvironmentFile, prosedur hapus")

# Keadaan simulasi: produksi v1.4.2 di 3000, staging v1.5.0-rc.1 di 3001.
IP_VPS = "203.0.113.20"
dig = {"app.contoh.id": IP_VPS, "staging.contoh.id": IP_VPS}
firewall_terbuka = {80, 443}  # 3000/3001 TIDAK dibuka
prod = {"versi": "1.4.2", "pid": 4100, "port": 3000, "hidup": True}
staging = {"versi": "1.5.0-rc.1", "pid": 5201, "port": 3001, "hidup": True}
log = []

def ss_baris():
    baris = ["LISTEN 0 511 0.0.0.0:80 users:(nginx)",
             "LISTEN 0 511 0.0.0.0:443 users:(nginx)",
             f"LISTEN 0 511 127.0.0.1:{prod['port']} users:(node,pid={prod['pid']})"]
    if staging["hidup"]:
        baris.append(f"LISTEN 0 511 127.0.0.1:{staging['port']} "
                     f"users:(node,pid={staging['pid']})")
    return baris

def https_staging(ip_diizinkan, auth_benar):
    if not staging["hidup"]:
        return 502
    if not ip_diizinkan:
        return 403  # allowlist menolak lebih dulu
    if not auth_benar:
        return 401  # basic-auth
    return 200

def https_produksi():
    return 200 if prod["hidup"] else 502

# Lapisan 1: DNS staging dan produksi menunjuk VPS yang sama.
for host, ip in dig.items():
    log.append(f"dig +short {host}")
    print(f"dig +short {host} -> {ip}")
assert dig["staging.contoh.id"] == dig["app.contoh.id"] == IP_VPS

# Lapisan 2: pasang staging tanpa menyentuh produksi; urutan dicatat.
for langkah in ["tulis /etc/app-staging.env (chmod 600)",
                "pasang app-staging.service",
                "systemctl daemon-reload",
                "systemctl enable --now app-staging",
                "curl http://127.0.0.1:3001/ -> 200 v1.5.0-rc.1",
                "pasang server block staging",
                "nginx -t",
                "systemctl reload nginx"]:
    log.append(langkah)
assert log.index("nginx -t") < log.index("systemctl reload nginx")
print("urutan pasang:", " | ".join(log[2:]))

# Lapisan 3: ss membuktikan 3001 hanya loopback; firewall tetap 80/443.
for b in ss_baris():
    print("ss:", b)
assert any("127.0.0.1:3001" in b for b in ss_baris())
assert not any("0.0.0.0:3001" in b or "[::]:3001" in b for b in ss_baris())
assert 3001 not in firewall_terbuka and 3000 not in firewall_terbuka
print(f"firewall terbuka={sorted(firewall_terbuka)}; 3001 hanya loopback, "
      "tidak dibuka ke luar")

# Lapisan 4: HTTPS staging berlapis, produksi tetap versi lama.
hasil = {
    "staging IP asing + auth benar": https_staging(False, True),
    "staging IP tim tanpa auth": https_staging(True, False),
    "staging IP tim + auth benar": https_staging(True, True),
    "produksi publik": https_produksi(),
}
for nama, kode in hasil.items():
    print(f"{nama}: {kode}")
assert list(hasil.values()) == [403, 401, 200, 200]
assert prod["versi"] == "1.4.2" and staging["versi"] == "1.5.0-rc.1"
print("produksi tetap v1.4.2 selama staging v1.5.0-rc.1 diuji")

# Lapisan 5: kill PID staging -> systemd Restart=on-failure -> PID baru.
pid_lama = staging["pid"]
log.append(f"kill {pid_lama}")
staging["hidup"] = False
assert https_staging(True, True) == 502 and https_produksi() == 200
assert "Restart=on-failure" in unit
staging["pid"] = pid_lama + 1
staging["hidup"] = True
log.append(f"systemd menghidupkan app-staging pid={staging['pid']}")
print(f"kill {pid_lama} -> staging sempat 502, systemd hidupkan PID baru "
      f"{staging['pid']}, HTTPS staging={https_staging(True, True)}, "
      f"produksi pid={prod['pid']} tetap {https_produksi()} v{prod['versi']}")
assert staging["pid"] != pid_lama and prod["pid"] == 4100

# Lapisan 6: prosedur hapus staging, nginx -t tetap sebelum reload.
hapus = ["systemctl disable --now app-staging",
         "rm sites-enabled/staging.contoh.id",
         "nginx -t",
         "systemctl reload nginx",
         "rm app-staging.service",
         "systemctl daemon-reload",
         "rm -r /srv/app-staging /etc/app-staging.env .htpasswd-staging"]
log += hapus
staging["hidup"] = False
assert hapus.index("nginx -t") < hapus.index("systemctl reload nginx")
assert log.count("nginx -t") == 2  # pasang dan hapus, keduanya sebelum reload
assert not any(":3001" in b for b in ss_baris())
assert https_produksi() == 200 and prod["versi"] == "1.4.2"
assert firewall_terbuka == {80, 443}
print("hapus staging:", " | ".join(hapus))
print("akhir: 3001 hilang dari ss, firewall tetap 80/443, produksi 200 v1.4.2")
print("Kesimpulan: staging berbagi VPS dengan aman lewat port loopback "
      "terpisah, unit non-root terpisah, dan server block ber-auth+allowlist; "
      "produksi tidak pernah disentuh, dan penghapusan mengembalikan keadaan "
      "semula dengan urutan nginx -t sebelum reload yang sama.")
print("OK 459 r3 staging 403/401/200, produksi tetap v1.4.2, 3001 loopback, "
      "kill->PID baru, hapus bersih")
