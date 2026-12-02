import { createCart } from './hooks/useCart.js';
const cart = createCart();
cart.add({ id: 1, name: 'Buku', price: 50000 });
cart.add({ id: 2, name: 'Pensil', price: 5000 });
console.assert(cart.items.length === 2, '2 item');
console.assert(cart.total() === 55000, 'total 55000');
cart.remove(2);
console.assert(cart.total() === 50000, 'total 50000 setelah hapus');
console.log('useCart OK: 2 tambah + 1 hapus, total akhir 50000');
