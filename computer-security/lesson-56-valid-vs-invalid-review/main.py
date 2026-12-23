"""Ronde 2+3 id56: Valid vs Invalid (triage laporan).
Ronde2: scorecard kelengkapan laporan. Ronde3: deteksi duplikat &
pola auto-reject (self-XSS, missing header tanpa dampak, dsb)."""
import re

AUTO_REJECT=[(r"self[- ]xss","Self-XSS tanpa vektor ke korban lain"),
 (r"missing (security )?header","Missing header tanpa dampak terbukti"),
 (r"clickjacking.*no sensitive|clickjacking.*halaman statis","Clickjacking tanpa aksi sensitif"),
 (r"rate limit.*login.*captcha","Klaim rate-limit tanpa bukti bypass"),
 (r"outdated (library|version).*no (known )?(cve|exploit)","Versi lama tanpa CVE/exploit")]
REQUIRED={"title":2,"impact":3,"steps":3,"evidence":2,"scope_asset":2}  # bobot

def triage(report):
    text=(report["title"]+" "+report.get("impact","")).lower()
    for pat,why in AUTO_REJECT:
        if re.search(pat,text): return "INVALID",why
    score=sum(w for k,w in REQUIRED.items() if report.get(k))
    if not report.get("in_scope"): return "INVALID","aset di luar scope"
    if score>=10: return "VALID",f"skor kelengkapan {score}/12"
    return "NEEDS-INFO",f"skor kelengkapan {score}/12, lengkapi steps/evidence/impact"

def fingerprint(title):
    return set(re.findall(r"[a-z0-9]+",title.lower()))-{"the","in","on","a","via","of"}
def is_duplicate(new,existing,t=0.6):
    a=fingerprint(new)
    for e in existing:
        b=fingerprint(e)
        if a and len(a&b)/len(a|b)>=t: return True,e
    return False,None

REPORTS=[
 (dict(title="IDOR invoice download",impact="user lain unduh invoice siapa pun",
       steps="1 login A 2 ganti id 3 unduh",evidence="video+curl",scope_asset="api.example.com",
       in_scope=True),"VALID"),
 (dict(title="Self-XSS in profile name",impact="payload jalan di browser sendiri",
       steps="isi nama",evidence="screenshot",scope_asset="www.example.com",in_scope=True),"INVALID"),
 (dict(title="Missing security header X-Frame-Options",impact="",
       steps="cek header",evidence="curl",scope_asset="www.example.com",in_scope=True),"INVALID"),
 (dict(title="SSRF webhook",impact="metadata cloud terbaca",steps="",
       evidence="",scope_asset="api.example.com",in_scope=True),"NEEDS-INFO"),
 (dict(title="SQL injection",impact="dump db",steps="payload",evidence="sqlmap",
       scope_asset="old.example.net",in_scope=False),"INVALID"),
]
if __name__=="__main__":
    for rep,expected in REPORTS:
        verdict,why=triage(rep); print(f"{verdict:10} {rep['title']:45} {why}")
        assert verdict==expected,(rep,verdict)
    dup,match=is_duplicate("IDOR on invoice download endpoint",
                           ["IDOR invoice download","Stored XSS comment"])
    assert dup and match=="IDOR invoice download"; print("duplikat terdeteksi:",match)
    assert not is_duplicate("SSRF webhook metadata",["IDOR invoice download"])[0]
    print("OK id56: 1 VALID, 3 INVALID (pola+scope), 1 NEEDS-INFO; duplikat Jaccard>=0.6")
