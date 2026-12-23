import { Button } from "../../../shared/ui/Button.js";

// Draft form = state lokal komponen; sesi login sendiri milik server
// (cookie httpOnly), frontend tidak menyimpan token di JS.
export function LoginForm(draft = { email: "" }) {
  return `Email: ${draft.email}\n${Button("Masuk")}`;
}
