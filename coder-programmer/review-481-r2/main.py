"""481 r2: pilih_tugas greedy keuntungan terbesar, slot kosong paling akhir."""
def pilih_tugas(tugas):
    urut = sorted(tugas, key=lambda t: (-t[2], t[1], t[0]))
    slot = {}
    for nama, tenggat, untung in urut:
        # Batasi pemeriksaan: slot > len(tugas) tidak pernah dibutuhkan.
        for s in range(min(tenggat, len(tugas)), 0, -1):
            if s not in slot:
                slot[s] = (nama, untung)
                break
    terpilih = [slot[s] for s in sorted(slot)]
    return sum(u for _, u in terpilih), [n for n, _ in terpilih]

# Menempatkan tugas pada slot kosong paling akhir menjaga slot awal tetap
# bebas untuk tugas lain yang tenggatnya lebih ketat. Jika tugas longgar
# mengambil slot awal, tugas bertenggat pendek bisa kehilangan satu-satunya
# slotnya. Karena itu slot paling akhir yang masih sah adalah pilihan aman.
kasus = [
    ([("A",2,100),("B",1,19),("C",2,27),("D",1,25),("E",3,15)], (142,["C","A","E"])),
    ([], (0,[])),
    ([("A",1,10),("B",1,20),("C",1,15)], (20,["B"])),
    ([("X",0,100),("Y",2,5)], (5,["Y"])),
    ([("B",1,10),("A",1,10)], (10,["A"])),
    ([("Besar",10**9,7),("Awal",1,5)], (12,["Awal","Besar"])),
]
for masukan, harap in kasus:
    hasil = pilih_tugas(masukan)
    assert hasil == harap, (masukan, hasil, harap)
    print(masukan, "->", hasil)
print("481 r2 OK")
