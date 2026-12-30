t=open("pipeline.yml").read()
assert "secrets.KEYSTORE_B64" in t and "secrets.KEYSTORE_PASSWORD" in t
assert "password123" not in t.lower()
print("PASS 633 keystore hanya dari secret CI terenkripsi")
