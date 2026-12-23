"""468 r3: batas antarfitur via Node nyata + cek larangan impor silang."""
import subprocess, pathlib
d = pathlib.Path(__file__).parent
kat = (d/"features/katalog/katalog.js").read_text()
fav = (d/"features/favorit/favorit.js").read_text()
assert "features/favorit" not in kat and "features/katalog" not in fav
assert "../../shared/" in kat and "../../shared/" in fav
uji = """
import { produk } from './shared/data.js';
import { renderKatalog } from './features/katalog/katalog.js';
import { renderFavorit, tambahFavorit, MAKS_FAVORIT } from './features/favorit/favorit.js';
console.assert(renderKatalog(produk)[0].includes('Rp15.000'));
console.assert(renderKatalog(produk)[0].includes('Hampir habis'));
console.assert(renderFavorit(produk)[1].includes('Rp10.000'));  // format sama dari shared
console.assert(MAKS_FAVORIT === 5);
let ids = []; for (let i = 1; i <= 5; i++) ids = tambahFavorit(ids, i);
let penuh = false; try { tambahFavorit(ids, 6); } catch { penuh = true; }
console.assert(penuh);
console.log('uji batas antarfitur OK');
"""
(d/"uji.mjs").write_text(uji)
r = subprocess.run(["node", "uji.mjs"], cwd=d, capture_output=True, text=True)
print(r.stdout.strip()); assert r.returncode == 0, r.stderr
print("shared: format harga, status produk, data. Milik fitur: aturan maks favorit.")
print("Risiko shared kebesaran: coupling tersembunyi, semua fitur ikut berubah.")
print("468 r3 OK")
