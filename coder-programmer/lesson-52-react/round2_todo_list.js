const assert = require('assert');
const { h, render } = require('./mini_react');
function TodoItem({ teks, selesai }) { return h('li', {}, selesai ? `✓ ${teks}` : teks); }
function TodoList({ todos }) {
  if (todos.length === 0) return h('p', {}, 'Belum ada tugas');
  return h('ul', {}, ...todos.map((t, i) => h(TodoItem, { key: i, teks: t.teks, selesai: t.selesai })));
}
const html = render(h(TodoList, { todos: [{ teks: 'Belajar React', selesai: true }, { teks: 'Buat PR', selesai: false }] }));
const kosong = render(h(TodoList, { todos: [] }));
assert.ok(html.includes('✓ Belajar React') && html.includes('Buat PR') && !html.includes('✓ Buat PR'));
assert.ok(kosong.includes('Belum ada tugas'));
console.log('L52R2 html =', html, '| kosong =', kosong);
console.log('L52R2 PASS');
