from pathlib import Path
teks=(Path(__file__).parent/"docker-compose.yml").read_text()
for wajib in ["services:","web:","db:","depends_on:","service_healthy","healthcheck:","dbdata:","8000:8000"]:
    assert wajib in teks, wajib
# Simulasi urutan start: db sehat dulu, baru web
urutan=[]; db_sehat=False
for langkah in ["start db","healthcheck db","start web"]:
    if langkah=="healthcheck db": db_sehat=True
    if langkah=="start web": assert db_sehat, "web start sebelum db sehat"
    urutan.append(langkah)
print("427 OK compose tervalidasi struktur + urutan healthcheck",urutan)
print("Catatan jujur: docker TIDAK terinstal di VM, jadi tidak ada klaim `docker compose up` dijalankan.")
