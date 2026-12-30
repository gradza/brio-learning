"""Lesson 598 — Message queue: retry maks 3x + consumer idempotent.

Antrean berisi 5 entri job email: satu entri adalah duplikat (ID sama
dengan job sebelumnya) dan satu job gagal pada percobaan pertama lalu
sukses saat retry. Worker melewati duplikat dengan set ID selesai.
"""
from collections import deque

MAKS_PERCOBAAN = 3

# 5 entri antrean; job-2 muncul dua kali (duplikat), job-3 gagal sekali.
ANTREAN_AWAL = [
    {"id": "job-1", "ke": "[EMAIL-REDACTED]", "subjek": "Selamat datang"},
    {"id": "job-2", "ke": "[EMAIL-REDACTED]", "subjek": "Reset kata sandi"},
    {"id": "job-2", "ke": "[EMAIL-REDACTED]", "subjek": "Reset kata sandi"},  # duplikat
    {"id": "job-3", "ke": "[EMAIL-REDACTED]", "subjek": "Tagihan bulan ini"},
    {"id": "job-4", "ke": "[EMAIL-REDACTED]", "subjek": "Pengingat jadwal"},
]
GAGAL_SEKALI = {"job-3"}  # server email menolak percobaan pertamanya


def kirim_email(job, percobaan_ke, terkirim):
    if job["id"] in GAGAL_SEKALI and percobaan_ke == 1:
        raise ConnectionError("server email sibuk, coba lagi")
    terkirim.append(job["id"])


def jalankan_worker(antrean):
    """Proses antrean; kembalikan (daftar terkirim, log, percobaan per job)."""
    selesai = set()          # set ID selesai -> penolak duplikat
    terkirim = []
    log = []
    percobaan = {}
    antrean = deque(antrean)
    while antrean:
        job = antrean.popleft()
        if job["id"] in selesai:
            log.append(f"{job['id']}: duplikat, dilewati")
            continue
        percobaan[job["id"]] = percobaan.get(job["id"], 0) + 1
        try:
            kirim_email(job, percobaan[job["id"]], terkirim)
        except ConnectionError as e:
            if percobaan[job["id"]] < MAKS_PERCOBAAN:
                log.append(f"{job['id']}: gagal percobaan "
                           f"{percobaan[job['id']]} ({e}), antre ulang")
                antrean.append(job)  # retry: masuk kembali ke antrean
            else:
                log.append(f"{job['id']}: gagal permanen setelah "
                           f"{MAKS_PERCOBAAN} percobaan")
            continue
        selesai.add(job["id"])
        log.append(f"{job['id']}: terkirim ke {job['ke']} "
                   f"(percobaan {percobaan[job['id']]})")
    return terkirim, log, percobaan


if __name__ == "__main__":
    terkirim, log, percobaan = jalankan_worker(ANTREAN_AWAL)
    for baris in log:
        print(baris)
    print("Terkirim:", terkirim)

    # 5 entri, 4 ID unik: tiap job terkirim tepat sekali.
    assert sorted(terkirim) == ["job-1", "job-2", "job-3", "job-4"]
    assert len(terkirim) == len(set(terkirim)) == 4
    # Duplikat job-2 dilewati, bukan dikirim dua kali.
    assert terkirim.count("job-2") == 1
    assert any("job-2: duplikat, dilewati" in b for b in log)
    # Job-3 gagal sekali lalu sukses pada retry (dalam batas maks 3).
    assert percobaan["job-3"] == 2 and "job-3" in terkirim
    assert all(n <= MAKS_PERCOBAAN for n in percobaan.values())
    print("PASS lesson 598: duplikat dilewati, retry berhasil, tiap job tepat sekali.")
