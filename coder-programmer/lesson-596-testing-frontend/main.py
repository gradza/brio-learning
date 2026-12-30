"""Lesson 596 — Testing frontend: uji perilaku pengguna, bukan implementasi.

Substitusi jujur: latihan aslinya React Testing Library (getByRole /
getByLabelText). Di sini komponen formulir dan DOM mini disimulasikan
dalam Python stdlib, tetapi disiplin testnya sama: elemen HANYA dicari
lewat role + nama yang terlihat pengguna atau labelnya — tidak pernah
lewat class CSS, urutan div, atau nama variabel state.
"""


class Elemen:
    def __init__(self, role, name, label=None, disabled=False, value=""):
        self.role, self.name, self.label = role, name, label
        self.disabled, self.value = disabled, value


class FormulirDaftar:
    """Komponen formulir: render() menghasilkan 'DOM' dari state saat ini."""

    def __init__(self):
        self.email = ""
        self.error = None

    def ketik_email(self, teks):
        self.email = teks

    def klik_kirim(self):
        if not self.email.strip():
            self.error = "Email wajib diisi"
        elif "@" not in self.email:
            self.error = "Format email tidak valid"
        else:
            self.error = None

    def render(self):
        valid = "@" in self.email and "." in self.email.split("@")[-1]
        elemen = [
            Elemen("textbox", "Email", label="Email", value=self.email),
            Elemen("button", "Kirim", disabled=not valid),
        ]
        if self.error:
            elemen.append(Elemen("alert", self.error))
        return elemen


# --- Helper pencarian ala Testing Library ---
def get_by_role(dom, role, name=None):
    cocok = [e for e in dom if e.role == role and (name is None or e.name == name)]
    assert len(cocok) == 1, f"getByRole({role!r}, name={name!r}): {len(cocok)} hasil"
    return cocok[0]


def get_by_label_text(dom, label):
    cocok = [e for e in dom if e.label == label]
    assert len(cocok) == 1, f"getByLabelText({label!r}): {len(cocok)} hasil"
    return cocok[0]


# --- Dua test perilaku pengguna ---
def test_error_muncul_saat_email_kosong():
    form = FormulirDaftar()
    # Pengguna menekan tombol Kirim tanpa mengisi email.
    tombol = get_by_role(form.render(), "button", name="Kirim")
    assert tombol.disabled  # belum valid -> tombol nonaktif
    form.klik_kirim()
    alert = get_by_role(form.render(), "alert")
    assert alert.name == "Email wajib diisi"
    print("test 1 PASS: email kosong -> pesan error 'Email wajib diisi' muncul")


def test_tombol_aktif_saat_isian_valid():
    form = FormulirDaftar()
    kolom = get_by_label_text(form.render(), "Email")
    assert kolom.role == "textbox" and kolom.value == ""
    form.ketik_email("[EMAIL-REDACTED]")
    tombol = get_by_role(form.render(), "button", name="Kirim")
    assert not tombol.disabled  # isian valid -> tombol kirim aktif
    form.klik_kirim()
    assert all(e.role != "alert" for e in form.render())  # tak ada error
    print("test 2 PASS: email valid -> tombol 'Kirim' aktif, tanpa error")


if __name__ == "__main__":
    test_error_muncul_saat_email_kosong()
    test_tombol_aktif_saat_isian_valid()
    print("PASS lesson 596: 2 test perilaku pengguna lolos (role/label saja).")
