"""L39 Review 3 — cek_versi.py: mencetak interpreter dan versi requests
yang dipakai proyek ini."""
import sys
import requests

print("Interpreter :", sys.executable)
print("requests    :", requests.__version__)
print("Lokasi      :", requests.__file__)
