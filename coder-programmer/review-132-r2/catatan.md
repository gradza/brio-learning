# Review 132 ronde 2 — Arsitektur frontend
features/wishlist/{components,hooks,types.ts,index.ts}; shared/ui/EmptyState generik tanpa istilah wishlist; integrasi hanya di halaman (composition root). Antarfitur tak saling mengimpor internal; pertukaran data cukup {id,name}. useCart tak diubah.
Kuis: kata kunci pencarian lokal di ProductList; state keranjang dikelola bersama (hook/context fitur shop) untuk Header + Checkout.
