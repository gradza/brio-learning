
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
