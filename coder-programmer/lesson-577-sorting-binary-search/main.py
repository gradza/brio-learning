
# Sorting + binary search: data terurut -> buang separuh tiap langkah.
def binary_search(data, target):
    kiri, kanan, langkah = 0, len(data)-1, 0
    while kiri <= kanan:
        langkah += 1
        tengah = (kiri+kanan)//2
        if data[tengah] == target:
            return tengah, langkah
        if data[tengah] < target:
            kiri = tengah+1
        else:
            kanan = tengah-1
    return -1, langkah

def cari_nama(nama_acak, target):
    terurut = sorted(nama_acak)  # sorting dulu, syarat binary search
    return terurut, binary_search(terurut, target)

if __name__ == "__main__":
    assert binary_search([], 5) == (-1, 0)                 # kosong
    assert binary_search([7], 7)[0] == 0                   # satu elemen
    assert binary_search([7], 8)[0] == -1
    data = list(range(0, 2048, 2))                         # 1024 elemen
    assert binary_search(data, 0)[0] == 0                  # awal
    assert binary_search(data, 2046)[0] == 1023            # akhir
    assert binary_search(data, 999)[0] == -1               # tidak ada (ganjil)
    idx, langkah = binary_search(data, 1500)
    assert data[idx] == 1500 and langkah <= 11, langkah    # log2(1024)=10, +1
    terurut, (i, _) = cari_nama(["sari","budi","ani","dedi"], "dedi")
    assert terurut == ["ani","budi","dedi","sari"] and terurut[i] == "dedi"
    # Bukti syarat terurut: data acak bisa memberi jawaban salah
    acak = [10, 2, 30, 4, 50]
    assert binary_search(acak, 4)[0] == -1  # 4 ada tapi tidak ketemu!
    print(f"OK 577: 1024 elemen ketemu dalam {langkah} langkah (bukan 1024)")
