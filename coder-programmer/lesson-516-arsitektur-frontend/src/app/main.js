// Komposisi aplikasi: hanya mengimpor public API tiap fitur (index.js),
// tidak pernah menembus ke components/state/api di dalam fitur.
import { ProductList, fetchProducts } from "../features/catalog/index.js";
import { CartList, loadCart } from "../features/cart/index.js";
import { LoginForm } from "../features/auth/index.js";

export async function renderApp() {
  const params = new URLSearchParams(location.search);
  const products = await fetchProducts();
  return [
    LoginForm(),
    ProductList(products, {
      query: params.get("q") ?? "",
      page: Number(params.get("page") ?? 1),
    }),
    CartList(loadCart()),
  ].join("\n---\n");
}
