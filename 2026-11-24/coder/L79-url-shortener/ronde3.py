"""L79 Ronde 3 — latihan BARU: estimasi kapasitas + bentrok kode acak vs base62(ID)."""
import random
# Kapasitas: berapa ID muat dalam kode 6 karakter base62?
print(f"62^6 = {62**6:,} kode berbeda (6 karakter).")
print(f"62^5 = {62**5:,} ; 62^4 = {62**4:,}")
# 1 juta ID berurutan -> panjang kode maks?
ALFABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
def base62(n):
    if n == 0: return ALFABET[0]
    out = ""
    while n > 0:
        n, s = divmod(n, 62); out = ALFABET[s] + out
    return out
print(f"ID 1.000.000 -> kode '{base62(1000000)}' ({len(base62(1000000))} karakter)")
# Kode ACAK 4 karakter: peluang bentrok (birthday paradox) pada 10.000 kode
random.seed(1)
ruang = 62**4
acak = [random.randrange(ruang) for _ in range(10000)]
print(f"Kode acak 4 karakter dari ruang {ruang:,}: {len(set(acak))} unik dari 10.000 -> {10000-len(set(acak))} bentrok")
print("Bandingkan: base62(ID) pada 10.000 ID -> 0 bentrok (terbukti ronde 1).")
assert len(set(acak)) < 10000  # bentrok benar-benar terjadi pada kode acak
print("PASS Ronde 3: kapasitas terhitung; kode acak terbukti bisa bentrok, base62(ID) tidak.")
