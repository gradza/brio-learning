# 443 Secrets Management (review ronde 2) - simulasi, tanpa kredensial asli.
# Penjelasan: hak minimum per job + pisah staging/prod + token pendek OIDC membatasi
# radius ledakan; rotasi dual-credential menghindari downtime.
KEBUTUHAN = {  # matriks secret x job: hanya yang benar-benar dibutuhkan
 "test": set(), "build": set(),
 "deploy-staging": {"db-staging", "payment-staging", "deploy-token-staging"},
 "deploy-prod": {"db-prod", "payment-prod", "deploy-token-prod"},
}
def boleh(job, secret, persetujuan_manual=False):
    if secret not in KEBUTUHAN[job]: return False, "di luar matriks kebutuhan"
    if secret.endswith("-prod") and not persetujuan_manual: return False, "prod butuh persetujuan manual"
    return True, "token OIDC pendek, terikat repo+branch+environment"
kasus = [("test","db-prod",True,False), ("build","payment-prod",True,False),
         ("deploy-staging","db-prod",True,False), ("deploy-staging","db-staging",False,True),
         ("deploy-prod","db-prod",False,False), ("deploy-prod","db-prod",True,True)]
for job, secret, manual, harap in kasus:
    ok, alasan = boleh(job, secret, manual)
    print(f"{job:15} -> {secret:18} manual={manual} : {'IZIN' if ok else 'TOLAK'} ({alasan})")
    assert ok == harap
rotasi = ["buat kredensial baru", "deploy dengan kredensial baru", "verifikasi health+log",
          "cabut kredensial lama", "audit: siapa/job apa mengakses secret prod + alert akses di luar deploy"]
assert rotasi.index("verifikasi health+log") < rotasi.index("cabut kredensial lama")
print("rotasi dual-credential:", " -> ".join(rotasi))
print("443 r2 PASS: test/build ditolak secret prod, prod butuh persetujuan, rotasi tanpa downtime")
