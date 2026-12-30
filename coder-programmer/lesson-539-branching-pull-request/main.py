"""Branching sungguhan dengan git lokal: feature branch -> commit -> merge --no-ff ke main.
Pull request GitHub TIDAK dibuat (tanpa commit/push GitHub sesuai instruksi); PR adalah
lapisan review di atas branch yang sama sebelum merge."""
import subprocess, tempfile
from pathlib import Path
def git(cwd,*args):
    r=subprocess.run(["git",*args],cwd=cwd,capture_output=True,text=True)
    assert r.returncode==0, (args,r.stderr); return r.stdout.strip()
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        git(d,"init","-b","main"); git(d,"config","user.email","belajar@lokal"); git(d,"config","user.name","Brio Belajar")
        Path(d,"app.txt").write_text("v1\n"); git(d,"add","."); git(d,"commit","-m","feat: versi awal")
        git(d,"switch","-c","feature/salam")
        Path(d,"app.txt").write_text("v1\nsalam\n"); git(d,"add","."); git(d,"commit","-m","feat: tambah salam")
        git(d,"switch","main")
        assert "salam" not in Path(d,"app.txt").read_text()  # main belum berubah sebelum merge
        git(d,"merge","--no-ff","feature/salam","-m","Merge pull request #1 from feature/salam")
        assert "salam" in Path(d,"app.txt").read_text()
        log=git(d,"log","--oneline","--graph")
        assert "Merge pull request" in log and "tambah salam" in log
        print("539 OK branch->commit->merge lokal\n"+log)
