import pathlib
here=pathlib.Path(__file__).parent
yml=(here/".github/workflows/ci.yml").read_text()
for wajib in ["pull_request","actions/checkout@v4","setup-node@v4","npm ci","npm test"]:
    assert wajib in yml, wajib
assert "secret" not in yml.lower()  # rahasia di GitHub Secrets, bukan YAML
def pipeline(tests):
    """Tiru CI: step berurutan, satu gagal -> pipeline merah & berhenti."""
    log=[]
    for nama,fn in tests:
        try: fn(); log.append((nama,"pass"))
        except AssertionError: log.append((nama,"fail")); return False,log
    return True,log
def tambah(a,b): return a+b
ok,log=pipeline([("positif",lambda: (_ for _ in ()).throw(AssertionError) if tambah(2,3)!=5 else None),
                 ("negatif",lambda: (_ for _ in ()).throw(AssertionError) if tambah(-1,1)!=0 else None)])
assert ok
ok2,log2=pipeline([("sengaja gagal",lambda: (_ for _ in ()).throw(AssertionError)),
                   ("tidak jalan",lambda: None)])
assert not ok2 and len(log2)==1  # berhenti di kegagalan pertama = pipeline merah
print("556 OK workflow CI + simulasi merah->hijau",log)
