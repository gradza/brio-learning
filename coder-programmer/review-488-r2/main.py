"""488 r2: jalankan pytest -v nyata bila tersedia; jujur bila tidak."""
import pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).parent
kandidat = [pathlib.Path("/tmp/coder-venv/bin/pytest"), shutil.which("pytest")]
exe = next((str(k) for k in kandidat if k and pathlib.Path(k).exists()), None)
if exe:
    r = subprocess.run([exe,"-v","test_diskon.py"], cwd=HERE, capture_output=True, text=True)
    print(r.stdout, end=""); print(r.stderr, end="", file=sys.stderr)
    assert r.returncode == 0
    print("pytest nyata lulus:", exe)
else:
    print("PENGGANTI JUJUR: pytest tidak tersedia; artefak test_diskon.py tetap ada")
    sys.path.insert(0, str(HERE))
    from diskon import total_setelah_diskon
    assert total_setelah_diskon(100_000) == 95_000
print("488 r2 OK")
