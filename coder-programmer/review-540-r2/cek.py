isi=open("Dockerfile").read()
assert "FROM python:3.12-slim" in isi and 'CMD ["python", "main.py"]' in isi
print("PASS review-540-r2 Dockerfile struktural (docker tidak dijalankan)")
