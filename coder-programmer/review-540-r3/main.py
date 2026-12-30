# Image vs container: image = cetakan read-only, container = instans dengan layer tulis
class Image:
    def __init__(self, files): self.files=dict(files)
    def run(self): return Container(dict(self.files))
class Container:
    def __init__(self, fs): self.fs=fs
    def write(self, k, v): self.fs[k]=v
img=Image({"app.py":"v1"}); a=img.run(); b=img.run(); a.write("log","x")
assert "log" in a.fs and "log" not in b.fs and "log" not in img.files
print("PASS review-540-r3 image cetakan, container instans terpisah")
