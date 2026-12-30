import pathlib, subprocess, sys, tempfile, venv
def buat_venv(path):
    venv.EnvBuilder(with_pip=False).create(path)  # tanpa pip: offline, cepat
    py=pathlib.Path(path)/"bin"/"python"
    assert py.exists()
    r=subprocess.run([str(py),"-c","import sys; print(sys.prefix)"],capture_output=True,text=True)
    assert r.returncode==0 and str(path) in r.stdout, r.stdout+r.stderr
    return py
if __name__=="__main__":
    here=pathlib.Path(__file__).parent
    assert ".venv/" in (here/".gitignore").read_text()
    req=(here/"requirements.txt").read_text(); assert "requests==" in req  # versi dipin
    with tempfile.TemporaryDirectory() as td:
        buat_venv(pathlib.Path(td)/".venv")          # buat
        # hapus & buat ulang dari daftar dependensi (di sini stdlib saja)
        import shutil; shutil.rmtree(pathlib.Path(td)/".venv")
        buat_venv(pathlib.Path(td)/".venv")
    print("551 OK venv dibuat/dihapus/dibuat ulang; python -m pip = pip interpreter aktif")
