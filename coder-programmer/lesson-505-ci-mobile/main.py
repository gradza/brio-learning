"""505: workflow CI nyata + perintah sama lokal; test gagal menghentikan pipeline.
JUJUR: tanpa GitHub; pipeline disimulasikan lokal dengan perintah yang sama."""
import pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).parent
yml = (HERE/"ci.yml").read_text()
assert "pull_request" in yml and "needs: test" in yml and "secrets.MOBILE_SIGNING_KEY" in yml
def pipeline(test_isi):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)/"test_x.py"; p.write_text(test_isi)
        r = subprocess.run([sys.executable,"-m","unittest","discover","-s",tmp,"-v"],
                           capture_output=True, text=True)
        tahap = ["test"]
        if r.returncode == 0: tahap.append("build")   # build hanya bila test lulus
        return r.returncode, tahap
gagal, tahap_gagal = pipeline(
    "import unittest\nclass T(unittest.TestCase):\n"
    " def test_x(self): self.assertEqual(2+2,5)\n")
print("test sengaja gagal -> exit", gagal, "tahap jalan:", tahap_gagal)
assert gagal != 0 and tahap_gagal == ["test"]          # pipeline berhenti di test
r = subprocess.run([sys.executable,"-m","unittest","discover","-s",str(HERE/"tests"),"-v"],
                   capture_output=True, text=True)
print(r.stderr.strip().splitlines()[-1])
assert r.returncode == 0
print("test diperbaiki -> pipeline lanjut ke build; signing key di secret CI")
print("505 OK (simulasi lokal, bukan GitHub Actions)")
