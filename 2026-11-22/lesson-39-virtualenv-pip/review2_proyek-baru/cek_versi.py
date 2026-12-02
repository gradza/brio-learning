"""L39 Review 2 — cek_versi.py: mencetak interpreter, versi requests,
dan lokasi instalasi requests yang dipakai proyek ini."""
import sys
import requests

print("Interpreter :", sys.executable)
print("requests    :", requests.__version__)
print("Lokasi      :", requests.__file__)
