# 440 Testing Python dengan pytest
- Arrange-act-assert, nama test = keadaan + hasil, parametrize untuk tabel kasus, fixture untuk setup pakai-ulang.
- Kasus wajib: normal, batas (1 kg, 5 kg), nol, sangat besar, input gagal (negatif -> ValueError).
- pytest tidak terinstal di VM: test ditulis idiomatik pytest + shim minimal agar tetap dieksekusi sebagai skrip; tidak diklaim "pytest passed".
- Kuis: fixture = menyiapkan data/setup yang dapat dipakai ulang oleh test.
