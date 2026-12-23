"""Pipeline recon terkendali pada fixture lokal (tanpa jaringan/target nyata)."""
SCOPE = {"lab.local"}                       # hanya domain kendali sendiri
RAW_SUBS = ["www.lab.local", "api.lab.local", "www.lab.local",
            "dev.lab.local", "evil.other.com", "old.lab.local"]
LIVE = {"www.lab.local": 200, "api.lab.local": 200, "dev.lab.local": 403}  # old: mati
URLS = {"www.lab.local": ["/", "/login", "/login"],
        "api.lab.local": ["/v1/users", "/v1/users?id=1"]}
NUCLEI = [{"host": "www.lab.local", "template": "missing-header", "severity": "low"},
          {"host": "api.lab.local", "template": "exposed-debug", "severity": "high"}]

def in_scope(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in SCOPE)

def stage_subfinder(raw):                    # dedupe + scope filter SEBELUM tahap aktif
    return sorted({h for h in raw if in_scope(h)})
def stage_httpx(hosts, rate_limit):          # verifikasi hidup, rate limit wajib eksplisit
    assert 0 < rate_limit <= 50, "rate limit harus sopan & eksplisit"
    return [h for h in hosts if h in LIVE]
def stage_katana(hosts, depth):
    assert depth <= 2
    return sorted({f"https://{h}{p}" for h in hosts for p in URLS.get(h, [])})
def stage_nuclei(hosts, findings, rate_limit, severities):
    assert 0 < rate_limit <= 50
    return [f for f in findings if f["host"] in hosts and f["severity"] in severities]

# Ronde 1: funnel tiap tahap terhitung & dapat diaudit ulang
subs = stage_subfinder(RAW_SUBS)
assert subs == ["api.lab.local", "dev.lab.local", "old.lab.local", "www.lab.local"]
live = stage_httpx(subs, rate_limit=50)
assert live == ["api.lab.local", "dev.lab.local", "www.lab.local"]   # old mati gugur
urls = stage_katana(live, depth=2)
assert len(urls) == 4                                                 # duplikat /login gugur
hits = stage_nuclei(live, NUCLEI, rate_limit=50, severities={"medium", "high", "critical"})
assert [h["template"] for h in hits] == ["exposed-debug"]

# Ronde 2: out-of-scope tidak pernah mencapai tahap aktif; rate limit liar ditolak
assert "evil.other.com" not in subs
for bad_rl in (0, 10_000):
    try:
        stage_httpx(subs, bad_rl); raise AssertionError(bad_rl)
    except AssertionError as e:
        assert "rate limit" in str(e)

# Ronde 3: temuan nuclei = sinyal awal, wajib validasi manual sebelum klaim
report = [{**h, "validated": False, "klaim": "belum — validasi manual dulu"} for h in hits]
assert all(not r["validated"] for r in report)
print(f"31 pipeline-recon: PASS (subs {len(subs)} -> live {len(live)} -> urls {len(urls)} -> hits {len(hits)}, scope+rate-limit)")
