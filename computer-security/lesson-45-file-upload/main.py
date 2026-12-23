"""File upload: allowlist server-side + magic bytes + nama acak di luar webroot (lab lokal)."""
import secrets
ALLOWED = {".jpg": b"\xff\xd8\xff", ".png": b"\x89PNG", ".pdf": b"%PDF"}

def naive_accept(filename: str, content_type: str) -> bool:
    """Validator lemah pelajaran: percaya ekstensi akhir + Content-Type klien."""
    return filename.lower().endswith((".jpg", ".png")) and content_type.startswith("image/")

def safe_store(filename: str, content: bytes) -> str | None:
    name = filename.replace("\\", "/").split("/")[-1]     # traversal dibuang
    if name.count(".") != 1:
        return None                                        # ekstensi ganda ditolak
    ext = "." + name.rsplit(".", 1)[1].lower()
    magic = ALLOWED.get(ext)
    if magic is None or not content.startswith(magic):
        return None                                        # allowlist + isi diverifikasi server
    if ext == ".svg" or b"<script" in content[:512].lower():
        return None
    return f"/storage-privat/{secrets.token_hex(16)}{ext}"  # nama acak, di luar webroot, tak dieksekusi

JPEG, PNG, PHP = b"\xff\xd8\xff\xe0data", b"\x89PNG\r\ndata", b"<?php echo 1;"
# Ronde 1: bypass lolos validator naif (ekstensi ganda + Content-Type palsu)
assert naive_accept("shell.php.jpg", "image/jpeg") and naive_accept("shell.jpg", "image/png")
# Ronde 2: validator aman menolak 5 teknik: ganda, huruf besar php, CT palsu/isi php,
#          magic-byte gambar+script, traversal — dan SVG berskrip
assert safe_store("shell.php.jpg", JPEG) is None
assert safe_store("shell.PHP", PHP) is None
assert safe_store("shell.jpg", PHP) is None
assert safe_store("x.png", PNG + b"<script>alert(1)</script>") is None
assert safe_store("../../shell.php", PHP) is None
assert safe_store("x.svg", b"<svg><script>alert(1)</script></svg>") is None
# Ronde 3: file sah diterima dengan nama acak di luar webroot; nama asli tak pernah dipakai
stored = safe_store("foto-liburan.JPG", JPEG)
assert stored and stored.startswith("/storage-privat/") and "foto" not in stored
assert safe_store("dokumen.pdf", b"%PDF-1.7 isi") is not None
print("45 file-upload: 6 bypass ditolak, allowlist+magic+nama acak luar webroot OK")
