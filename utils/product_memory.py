import json
import os
import hashlib


MEMORY_FILE = "data/products.json"


def generate_product_code(product_name):
    code = hashlib.md5(
        product_name.lower().strip().encode()
    ).hexdigest()[:8].upper()

    return f"LBL-{code}"


def load_products():

    if not os.path.exists(MEMORY_FILE):
        return {}

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_product(product_code, product_data):

    os.makedirs("data", exist_ok=True)

    products = load_products()

    products[product_code] = product_data

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            products,
            file,
            indent=4,
            ensure_ascii=False
        )


def get_product(product_code):

    products = load_products()

    return products.get(product_code)


def search_products(query):

    products = load_products()

    query = query.lower().strip()

    results = {}

    for code, product in products.items():

        product_name = product.get(
            "product_name", ""
        ).lower()

        if (
            query in code.lower()
            or query in product_name
        ):
            results[code] = product

    return results