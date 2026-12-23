# 139 R2 — SRE error budget & postmortem
Rumus: total 30*24*60=43.200 menit; budget=(1-0,999)*43.200=43,2 menit; sisa=43,2-38=5,2
menit; terpakai 38/43,2=88,0%. Keputusan: NO-GO rilis promosi yang mengubah query checkout
besok — sisa 5,2 menit terlalu tipis. Syarat bila tetap jalan: feature flag + rilis bertahap
1%->10% dengan auto-halt saat error rate naik, dan rollback query siap <5 menit.
Postmortem blameless insiden 22 menit: dampak checkout gagal; timeline t0 deploy, t+8 alert
berbunyi, mitigasi rollback/limit pool, t+22 pulih. 5 Whys: pool habis <- query baru menahan
koneksi <- tanpa timeout/uji beban query <- review tidak mewajibkan cek pool <- tidak ada
guardrail/alert pool. Yang berjalan baik: rollback berhasil, komunikasi status jalan.
Action item: (1) SRE, alert pool >80% 3 menit, verifikasi game-day, 1 minggu; (2) Backend,
timeout+limit query checkout, verifikasi load test, 2 minggu; (3) QA, uji beban query di CI,
verifikasi pipeline merah pada query lambat, 2 minggu.
Kuis: budget 90% terpakai -> tunda rilis berisiko, prioritaskan keandalan.
