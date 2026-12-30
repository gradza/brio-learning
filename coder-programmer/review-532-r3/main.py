h=open("index.html").read()
assert h.count("ul.addEventListener('click'")==1 and "preventDefault()" in h
assert "dataset.aksi" in h and "tugas belum selesai" in h
print("532 r3 PASS delegation tunggal, filter/counter, peringatan kosong (verifikasi struktural)")
