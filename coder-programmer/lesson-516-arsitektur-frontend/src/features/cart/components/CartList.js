import { Button } from "../../../shared/ui/Button.js";

export function CartList(items) {
  if (!items.length) return "Keranjang kosong";
  return items.map((i) => `${i.name} x${i.qty}`).join("\n")
    + `\n${Button("Checkout")}`;
}
