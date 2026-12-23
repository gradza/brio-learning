# Issue: persen_diskon salah untuk harga 0
Reproduksi: persen_diskon(0, 0) -> ZeroDivisionError.
Harapan: kembalikan 0.0 bila harga_awal == 0.
