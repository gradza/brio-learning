import { CheckoutForm } from "../features/checkout/index.js";
// Rute berat di-lazy: dynamic import, tidak masuk bundel awal.
export const rute = {
  "/checkout": () => CheckoutForm,
  "/laporan": () => import("../features/laporan/index.js"),
};
