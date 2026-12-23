def halaman(items, nomor, ukuran):
    mulai = (nomor - 1) * ukuran
    return items[mulai:mulai + ukuran]
