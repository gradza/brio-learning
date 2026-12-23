import { Button } from "../../../shared/ui/Button.js";

// Filter & halaman dibaca dari URL (state URL), bukan disimpan di variabel.
export function ProductList(products, { query, page }) {
  const visible = products.filter((p) => p.name.includes(query));
  return visible.map((p) => `${p.name} ${Button("Tambah")}`).join("\n")
    + `\nHalaman ${page}`;
}
