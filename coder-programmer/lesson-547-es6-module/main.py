import subprocess,pathlib,sys
here=pathlib.Path(__file__).parent
r=subprocess.run(["node","main.mjs"],cwd=here,capture_output=True,text=True)
print(r.stdout,end=""); assert r.returncode==0, r.stderr
