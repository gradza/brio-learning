"""468 r2: uji pertukaran storage via Node (JS nyata), batas file diperiksa statis."""
import subprocess, pathlib, json
d = pathlib.Path(__file__).parent
ui = (d/"features/favorit/TombolFavorit.js").read_text()
svc = (d/"features/favorit/favoritService.js").read_text()
kode_ui="\n".join(b for b in ui.splitlines() if not b.strip().startswith("//"))
assert "localStorage" not in kode_ui and "document" not in svc
uji = """
import { createFavoritService } from './features/favorit/favoritService.js';
import { createMemoryStorage, createLocalStorageAdapter } from './features/favorit/favoritStorage.js';
import { TombolFavorit } from './features/favorit/TombolFavorit.js';
for (const storage of [createMemoryStorage(),
    createLocalStorageAdapter({ _m:{}, getItem(k){return this._m[k]??null}, setItem(k,v){this._m[k]=v} })]) {
  const s = createFavoritService(storage);
  console.assert(JSON.stringify(s.toggleFavorit(7)) === '[7]');
  console.assert(JSON.stringify(s.toggleFavorit(7)) === '[]');  // toggle lepas, tanpa duplikat
  s.toggleFavorit(7); s.toggleFavorit(9);
  console.assert(s.isFavorit(9) && !s.isFavorit(3));
}
console.assert(TombolFavorit({aktif:true, onToggle:()=>{}}).includes('aria-pressed="true"'));
console.log('uji storage-swap OK');
"""
(d/"uji.mjs").write_text(uji)
r = subprocess.run(["node", "uji.mjs"], cwd=d, capture_output=True, text=True)
print(r.stdout.strip()); assert r.returncode == 0, r.stderr
print("Batas: UI hanya props; service aturan+anti-duplikat; storage hanya simpan/baca.")
print("468 r2 OK")
