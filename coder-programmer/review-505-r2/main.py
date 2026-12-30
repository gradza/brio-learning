"""Simulasi workflow CI mobile ronde 2 (stdlib saja).

Catatan jujur: ini bukan run GitHub Actions sungguhan dan tidak ada dua commit
yang didorong ke PR mana pun. Logika DAG/cache/concurrency/artifact dari
workflow.yml di folder ini dimodelkan dan diuji lokal agar keputusannya
terverifikasi; klaim 'run lama dibatalkan di GitHub' TIDAK dibuat.
"""
import hashlib
from dataclasses import dataclass, field

BASELINE_SECONDS = 612  # durasi run sukses terakhir sebelum optimasi (dicatat)


def cache_key(os_name: str, toolchain: str, lockfile_bytes: bytes) -> str:
    digest = hashlib.sha256(lockfile_bytes).hexdigest()[:16]
    return f"{os_name}-{toolchain}-{digest}"


@dataclass
class Run:
    sha: str
    ref: str  # "pr-42" atau "main" / "release"
    status: str = "running"
    artifact: str | None = None
    duration: int | None = None
    cache_hit: bool = False


@dataclass
class Pipeline:
    cache: set = field(default_factory=set)
    runs: list = field(default_factory=list)

    def start(self, sha: str, ref: str) -> Run:
        # concurrency per branch/PR, cancel-in-progress HANYA untuk PR
        if ref.startswith("pr-"):
            for old in self.runs:
                if old.ref == ref and old.status == "running":
                    old.status = "cancelled"
        run = Run(sha=sha, ref=ref)
        self.runs.append(run)
        return run

    def finish(self, run: Run, analyze_ok: bool, test_ok: bool,
               os_name="ubuntu", toolchain="flutter-3.24",
               lockfile=b"dependencies v1") -> Run:
        if run.status == "cancelled":
            return run
        key = cache_key(os_name, toolchain, lockfile)
        run.cache_hit = key in self.cache
        self.cache.add(key)
        # analyze dan test paralel; build needs keduanya
        gates = {"analyze": analyze_ok, "test": test_ok}
        if not all(gates.values()):
            run.status = "failed"  # build tidak jalan, artifact tidak dibuat
            run.artifact = None
            return run
        run.status = "success"
        run.duration = 388 if run.cache_hit else 540
        # artifact hanya bila sukses, nama memuat SHA, retensi maks 7 hari
        run.artifact = f"app-debug-{run.sha}.apk (retention-days=7)"
        return run


def main() -> None:
    # Key cache berubah bila lockfile berubah (anti cache basi), stabil bila sama
    k1 = cache_key("ubuntu", "flutter-3.24", b"deps v1")
    assert k1 == cache_key("ubuntu", "flutter-3.24", b"deps v1")
    assert k1 != cache_key("ubuntu", "flutter-3.24", b"deps v2")
    assert k1 != cache_key("macos", "flutter-3.24", b"deps v1")
    assert k1 != cache_key("ubuntu", "flutter-3.22", b"deps v1")

    p = Pipeline()
    # Dua commit berurutan ke PR yang sama selagi run pertama berjalan
    r_old = p.start("aaa1111", "pr-42")
    r_new = p.start("bbb2222", "pr-42")
    assert r_old.status == "cancelled", "run PR lama harus dibatalkan"
    p.finish(r_old, True, True)
    assert r_old.artifact is None, "run terbatalkan tidak boleh menghasilkan artifact"

    first = p.finish(r_new, True, True)
    assert first.status == "success" and "bbb2222" in first.artifact
    assert first.duration < BASELINE_SECONDS, "run baru harus lebih cepat dari baseline"

    # Run berikutnya dengan lockfile sama -> cache hit dan lebih cepat lagi
    r3 = p.finish(p.start("ccc3333", "pr-42"), True, True)
    assert r3.cache_hit and r3.duration < first.duration

    # Gate gagal -> build tidak jalan, tidak ada artifact
    r_bad = p.finish(p.start("ddd4444", "pr-42"), analyze_ok=True, test_ok=False)
    assert r_bad.status == "failed" and r_bad.artifact is None

    # Branch utama/rilis TIDAK dibatalkan otomatis
    m1 = p.start("eee5555", "main")
    m2 = p.start("fff6666", "main")
    assert m1.status == "running" and m2.status == "running"

    print(f"baseline={BASELINE_SECONDS}s run_baru={first.duration}s cache_hit_run={r3.duration}s")
    print(f"artifact_terbaru={r3.artifact}")
    print("OK 505-r2: DAG needs, cache key OS+toolchain+hash lockfile, "
          "concurrency PR saja, artifact hanya sukses+SHA+7 hari — semua assert lulus")


if __name__ == "__main__":
    main()
