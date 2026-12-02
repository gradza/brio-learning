const assert = require('assert');
const { h, render } = require('./mini_react');
function Layout({ judul, children }) { return h('div', {}, h('header', {}, judul), h('main', {}, ...children)); }
function Tombol({ label, utama = false }) { return h('button', { class: utama ? 'btn-utama' : 'btn' }, label); }
const html = render(h(Layout, { judul: 'Dashboard' }, h('p', {}, 'Selamat datang'), h(Tombol, { label: 'Simpan', utama: true }), h(Tombol, { label: 'Batal' })));
assert.ok(html.includes('<header>Dashboard</header>') && html.includes('Selamat datang'));
assert.ok(html.includes('btn-utama') && html.includes('btn">Batal'));
console.log('L52R3 html =', html);
console.log('L52R3 PASS');
