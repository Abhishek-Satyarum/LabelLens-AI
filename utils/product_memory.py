from utils.firebase import db
import hashlib


def generate_product_code(product_name):

    code = hashlib.md5(
        product_name.lower().strip().encode()
    ).hexdigest()[:8].upper()

    return f"LBL-{code}"


def save_product(product_code, product_data):

    db.collection("products").document(product_code).set(
        product_data
    )

def generate_product_code(product_name):
    clean_name = product_name.strip().lower()

    code = hashlib.sha256(
        clean_name.encode()
    ).hexdigest()[:8].upper()

    return f"LBL-{code}"

def get_product(product_code):

    document = (
        db.collection("products")
        .document(product_code)
        .get()
    )

    if document.exists:
        return document.to_dict()

    return None


def search_products(query):

    query = query.lower().strip()

    products_ref = db.collection("products")

    documents = products_ref.stream()

    results = {}

    for document in documents:

        product = document.to_dict()

        product_name = product.get(
            "product_name",
            ""
        ).lower()

        product_code = document.id.lower()

        if (
            query in product_name
            or query in product_code
        ):

            results[document.id] = product

    return results