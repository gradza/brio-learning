
"""488 r3: pytest -v nyata + urutan dibalik, bila pytest tersedia."""
import pathlib, shutil, subprocess, sys
HERE=pathlib.Path(__file__).parent
kandidat=[pathlib.Path("/tmp/coder-venv/bin/pytest"),shutil.which("pytest")]
exe=next((str(k) for k in kandidat if k and pathlib.Path(k).exists()),None)
if exe:
    r=subprocess.run([exe,"-v","test_inventaris.py"],cwd=HERE,capture_output=True,text=True)
    print(r.stdout,end=""); assert r.returncode==0, r.stderr
    kumpul=subprocess.run([exe,"--collect-only","-q","test_inventaris.py"],
                          cwd=HERE,capture_output=True,text=True)
    ids=[b.strip() for b in kumpul.stdout.splitlines() if "::" in b]
    assert ids, kumpul.stdout
    r2=subprocess.run([exe,"-q",*reversed(ids)],cwd=HERE,capture_output=True,text=True)
    print("urutan dibalik:",r2.stdout.strip().splitlines()[-1])
    assert r2.returncode==0, r2.stdout+r2.stderr
    print(f"pytest nyata lulus {len(ids)} tes, urutan biasa + dibalik:",exe)
else:
    print("PENGGANTI JUJUR: pytest tidak tersedia; artefak test_inventaris.py tetap ada")
    sys.path.insert(0,str(HERE))
    from inventaris import Inventaris
    assert Inventaris({"pensil":10}).ambil("pensil",10)==0
print("488 r3 OK")
