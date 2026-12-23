# 139 R3 — Incident Commander
Budget: maks gagal 0,1% x 200.000 = 200; terpakai 170; sisa 30 request (15%). Tidak boleh
rilis berisiko; prioritaskan reliabilitas. Mitigasi berurutan: (1) matikan feature flag
promosi — dampak cepat, risiko rendah, pantau 5xx 5 menit; (2) alihkan traffic dari region
bermasalah — kurangi dampak pengguna, risiko kapasitas region lain, pantau latensi p95;
(3) rollback deploy pembayaran bila 5xx belum turun — risiko rollback sendiri, pantau error
rate. Urutan waktu deploy bukan bukti penyebab. CPU normal mengarah ke dependensi/region,
bukan kapasitas. Update awal: dampak+mulai+tindakan+update berikut, tanpa spekulasi.
Update pulih: dampak berakhir, pemantauan lanjut. Postmortem: timeline 5 kejadian, faktor
sistemik (flag tanpa batas traffic, alert region terlambat), 3 action item terukur ber-rol
dan tenggat. Kuis: budget 90% terpakai -> tunda/batasi rilis berisiko, utamakan reliabilitas.
