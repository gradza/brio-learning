# 554 Penyimpanan Lokal Mobile

## Konsep (kata sendiri)
Prefs key-value untuk tema/bahasa; SQLite untuk data terstruktur/offline yang dicari; token di secure storage Keychain/Keystore, bukan teks biasa; cache perlu kedaluwarsa.

## Refleksi
Memilih penyimpanan dari bentuk+sensitivitas data, bukan kebiasaan.

## Kuis
Refresh token paling tepat di secure storage berbasis Keychain/Keystore (opsi indeks 1).

## Catatan jujur
SIMULASI: Prefs=JSON file, SecureStorage hanya abstraksi memori (bukan Keychain/Keystore), dart tidak terpasang. Tanpa commit GitHub.
