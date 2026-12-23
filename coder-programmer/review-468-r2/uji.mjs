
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
