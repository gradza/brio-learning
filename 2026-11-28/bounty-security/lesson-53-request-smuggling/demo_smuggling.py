"""Demo HTTP request smuggling CL.TE (BS53) — parser lokal.
Menunjukkan bagaimana front-end (pakai Content-Length) dan back-end
(pakai Transfer-Encoding) membaca batas request yang berbeda -> desync.
Jalankan: python3 demo_smuggling.py"""
CRLF = b"\r\n"
RAW = (
    b"POST /cari HTTP/1.1" + CRLF + b"Host: contoh.com" + CRLF
    + b"Content-Length: 21" + CRLF + b"Transfer-Encoding: chunked" + CRLF
    + CRLF + b"0" + CRLF + CRLF + b"SMUGGLED-REQUEST"
)

def parse_frontend(raw):
    """Front-end: percaya Content-Length=13 -> body 13 byte pertama."""
    head, _, body = raw.partition(b"\r\n\r\n")
    cl = int([l for l in head.split(b"\r\n") if l.startswith(b"Content-Length")][0].split(b":")[1])
    return body[:cl], body[cl:]

def parse_backend(raw):
    """Back-end: percaya Transfer-Encoding chunked -> chunk 0 = body kosong."""
    head, _, body = raw.partition(b"\r\n\r\n")
    assert body.startswith(b"0\r\n\r\n"), "chunk terakhir 0"
    return b"", body[len(b"0\r\n\r\n"):]

if __name__ == "__main__":
    fb, fleft = parse_frontend(RAW)
    bb, bleft = parse_backend(RAW)
    print("Front-end body:", fb, "| sisa (request berikutnya):", fleft)
    print("Back-end  body:", bb, "| sisa (request berikutnya):", bleft)
    assert fleft == b"" and bleft == b"SMUGGLED-REQUEST"
    print("DESYNC TERBUKTI: front-end menganggap semua byte termakan,")
    print("back-end menyisakan 'SMUGGLED-REQUEST' yang ditempel ke request berikut.")
    print("Perbaikan: tolak request dengan CL+TE sekaligus, normalisasi ke")
    print("satu header, dan hapus hop-by-hop header yang ambigu di proxy.")
