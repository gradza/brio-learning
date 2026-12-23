# Lesson 519 - FastAPI validasi endpoint harga.
#
# KEADAAN MESIN INI (dicek saat membangun): FastAPI TIDAK terpasang
# (python3 sistem maupun venv brio-belajar: ModuleNotFoundError).
# Maka main.py mencoba FastAPI asli lebih dulu; bila tidak ada, ia memakai
# pengganti stdlib yang meniru perilaku validasi 422 FastAPI/Pydantic untuk
# endpoint ini, dan menyatakannya terang-terangan di output.
# Kode FastAPI aslinya ada di app_fastapi.py (sintaks dicek, tidak dijalankan).

try:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from pydantic import BaseModel, Field

    HAS_FASTAPI = True
except ImportError:
    HAS_FASTAPI = False


def run_with_fastapi():
    class ProductIn(BaseModel):
        name: str
        price: float = Field(ge=0)  # harga negatif -> 422 otomatis

    app = FastAPI()

    @app.post("/products", status_code=201)
    def create_product(payload: ProductIn):
        return {"name": payload.name, "price": payload.price}

    client = TestClient(app)
    return [
        ("harga valid", client.post("/products",
                                    json={"name": "Kopi", "price": 185000})),
        ("harga negatif", client.post("/products",
                                      json={"name": "Kopi", "price": -5})),
        ("harga teks", client.post("/products",
                                   json={"name": "Kopi", "price": "mahal"})),
    ]


def validate_product_stdlib(payload):
    # Peniru manual: bentuk error dibuat menyerupai detail 422 FastAPI,
    # termasuk koersi string numerik ("185000" -> 185000.0) ala Pydantic.
    errors = []
    name = payload.get("name")
    if not isinstance(name, str) or not name:
        errors.append({"loc": ["body", "name"],
                       "msg": "Input should be a valid string",
                       "type": "string_type"})
    price = payload.get("price")
    coerced = None
    if isinstance(price, bool) or price is None:
        errors.append({"loc": ["body", "price"],
                       "msg": "Input should be a valid number",
                       "type": "float_type"})
    else:
        try:
            coerced = float(price)
        except (TypeError, ValueError):
            errors.append({"loc": ["body", "price"],
                           "msg": "Input should be a valid number, "
                                  "unable to parse string as a number",
                           "type": "float_parsing"})
    if coerced is not None and coerced < 0:
        errors.append({"loc": ["body", "price"],
                       "msg": "Input should be greater than or equal to 0",
                       "type": "greater_than_equal"})
    if errors:
        return 422, {"detail": errors}
    return 201, {"name": name, "price": coerced}


class FakeResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body

    def json(self):
        return self._body


def run_with_stdlib():
    cases = [
        ("harga valid", {"name": "Kopi", "price": 185000}),
        ("harga negatif", {"name": "Kopi", "price": -5}),
        ("harga teks", {"name": "Kopi", "price": "mahal"}),
        ("harga string numerik", {"name": "Kopi", "price": "185000"}),
    ]
    return [(label, FakeResponse(*validate_product_stdlib(payload)))
            for label, payload in cases]


def main():
    if HAS_FASTAPI:
        print("FastAPI terpasang: memakai TestClient asli.")
        results = run_with_fastapi()
    else:
        print("FastAPI TIDAK terpasang di mesin ini -> pengganti stdlib "
              "peniru validasi 422 (bukan FastAPI asli).")
        results = run_with_stdlib()

    for label, res in results:
        print(f"{label:<24} -> {res.status_code} {res.json()}")

    by_label = dict(results)
    assert by_label["harga valid"].status_code == 201
    assert by_label["harga negatif"].status_code == 422
    assert by_label["harga teks"].status_code == 422
    neg_detail = by_label["harga negatif"].json()["detail"][0]
    assert neg_detail["loc"] == ["body", "price"]
    assert neg_detail["type"] == "greater_than_equal"
    txt_detail = by_label["harga teks"].json()["detail"][0]
    assert txt_detail["type"] == "float_parsing"
    if "harga string numerik" in by_label:
        # Pydantic (mode lax) mengoersi "185000" menjadi angka; peniru sama.
        assert by_label["harga string numerik"].status_code == 201

    print("\nOK lesson 519: negatif & teks -> 422, valid -> 201"
          + (" (FastAPI asli)." if HAS_FASTAPI else " (pengganti stdlib, jujur)."))


if __name__ == "__main__":
    main()
