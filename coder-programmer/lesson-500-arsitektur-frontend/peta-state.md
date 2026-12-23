# 500 peta fitur + klasifikasi state

Struktur: features/checkout,
features/auth, shared/ui, shared/lib (berkas nyata di src/).

| State | Jenis | Alasan |
|---|---|---|
| daftar produk dari API | server state | cache query + refetch, jangan salin ke global store |
| kata kunci pencarian di URL ?q= | URL state | dapat dibagikan/di-bookmark |
| isi form alamat checkout | form state | lokal di form sampai submit |
| modal keranjang terbuka | UI state | lokal komponen |
| token sesi | server/auth state | cookie httpOnly, bukan global store JS |
