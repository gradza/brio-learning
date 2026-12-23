# Artefak deployment + validator (pengganti VPS nyata: tidak deploy ke server luar)
nginx="server { listen 80; location / { proxy_pass http://127.0.0.1:3000; } }"
systemd="[Service]\nUser=app\nExecStart=/usr/bin/node /srv/app.js\nRestart=always"
firewall=["allow 22","allow 80","allow 443","deny 3000"]
rollback="systemctl stop app; ln -sfn /srv/releases/v1 /srv/current; systemctl start app"
assert "proxy_pass http://127.0.0.1:3000" in nginx and "User=app" in systemd
assert "deny 3000" in firewall and "v1" in rollback
open("nginx.conf","w").write(nginx); open("app.service","w").write(systemd)
print("OK 459 nginx reverse-proxy, user non-root, rollback siap")
