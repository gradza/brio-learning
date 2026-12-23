# Lesson 516 - Arsitektur frontend per fitur + validator import antar-fitur.
# Aturan: kode di luar sebuah fitur hanya boleh mengimpor public API fitur itu
# (features/<nama>/index.js). Deep import ke components/state/api dilarang.
# shared/ boleh diimpor siapa pun, tapi shared tidak boleh mengimpor fitur.
import pathlib
import re

HERE = pathlib.Path(__file__).parent
SRC = HERE / "src"
IMPORT_RE = re.compile(r"""(?:from|import)\s+["'](\.[^"']+)["']""")


def feature_of(path):
    parts = path.relative_to(SRC).parts
    if parts[0] == "features" and len(parts) > 1:
        return parts[1]
    return None  # app/ atau shared/


def check_source(source_path, text):
    violations = []
    own_feature = feature_of(source_path)
    for spec in IMPORT_RE.findall(text):
        target = (source_path.parent / spec).resolve()
        try:
            rel = target.relative_to(SRC.resolve())
        except ValueError:
            violations.append(f"{source_path.name}: import keluar src: {spec}")
            continue
        parts = rel.parts
        if parts[0] == "features":
            target_feature = parts[1]
            is_public_api = parts == ("features", target_feature, "index.js")
            if target_feature != own_feature and not is_public_api:
                violations.append(
                    f"{source_path.relative_to(HERE)}: deep import ke fitur "
                    f"'{target_feature}' lewat {spec} — wajib lewat index.js")
        if parts[0] != "shared" and source_path.relative_to(SRC).parts[0] == "shared":
            violations.append(
                f"{source_path.relative_to(HERE)}: shared tidak boleh "
                f"mengimpor {spec}")
    return violations


def main():
    js_files = sorted(SRC.rglob("*.js"))
    assert js_files, "tidak ada berkas JS"
    print("=== Struktur per fitur ===")
    for f in js_files:
        print(" ", f.relative_to(HERE))

    features = sorted({feature_of(f) for f in js_files if feature_of(f)})
    assert features == ["auth", "cart", "catalog"], features
    for name in features:
        assert (SRC / "features" / name / "index.js").exists(), name

    violations = []
    for f in js_files:
        violations += check_source(f, f.read_text())
    assert not violations, "\n".join(violations)
    print(f"\nValidator: {len(js_files)} berkas, 0 pelanggaran deep import.")

    # Buktikan validator benar-benar menangkap pelanggaran (sumber sintetis,
    # tidak ditinggalkan sebagai berkas buruk di pohon).
    bad = check_source(SRC / "app" / "main.js",
                       'import { loadCart } from '
                       '"../features/cart/state/cartStore.js";')
    assert len(bad) == 1 and "deep import" in bad[0], bad
    print("Validator menangkap deep import sintetis:", bad[0])

    good = check_source(SRC / "app" / "main.js",
                        'import { loadCart } from "../features/cart/index.js";')
    assert good == [], good
    print("Import lewat public API (index.js) diterima.")
    print("\nOK lesson 516: struktur fitur nyata + validator import lulus.")


if __name__ == "__main__":
    main()
