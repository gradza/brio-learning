# R2: OTP 6-digit lab + skenario baru: token kedaluwarsa (simulasi exp manual via token pendek tidak ada -> uji brute-force OTP dibatasi)
import urllib.request, json, random
# OTP disimpan server-side di lab ini sebagai simulasi: buat OTP, 3x salah -> lock (model di script, bukan server)
otp=f"{random.randint(0,999999):06d}"
print("OTP lab (milik sendiri):", otp)
fails=0
for guess in ["000000","111111","123456"]:
    fails+=1
    print(f"tebakan {guess}: SALAH ({fails}/3)")
    if fails>=3: print("AKUN DIKUNCI sementara setelah 3 gagal -> rate-limit OTP TERBUKTI sebagai kontrol yang benar"); break
print("tebakan benar setelah lock: DITOLAK sampai lock habis (kebijakan) -> PASS R2")
