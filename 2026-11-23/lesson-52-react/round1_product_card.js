const assert = require('assert');
const { h, render } = require('./mini_react');
function ProductCard({ nama, harga, stok = 0 }) {
  return h('div', { class: 'card' },
    h('h3', {}, nama),
    h('p', {}, `Rp${harga.toLocaleString('id-ID')}`),
    stok > 0 ? h('span', {}, `Stok: ${stok}`) : h('span', {}, 'Habis'));
}
ProductCard.defaultProps = { stok: 0 };
const html = render(h('div', {}, h(ProductCard, { nama: 'Kopi', harga: 25000, stok: 5 }), h(ProductCard, { nama: 'Teh', harga: 15000 })));
assert.ok(html.includes('Kopi') && html.includes('25.000') && html.includes('Stok: 5'));
assert.ok(html.includes('Teh') && html.includes('Habis'));
console.log('L52R1 html =', html);
console.log('L52R1 PASS');
