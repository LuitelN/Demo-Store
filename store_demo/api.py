import frappe
import json
from store_demo.methods.esewa import make_payment


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def initiate_payment(product_name, amount):
    if items and isinstance(items, str):
        items = json.loads(items)
    return make_payment(product_name=product_name, amount=amount)


@frappe.whitelist(allow_guest=True)
def get_items():
    items = frappe.get_all(
        "Store Item",
        fields=["name", "item_name", "price", "image", "description"],
        filters={},
        order_by="creation asc"
    )
    return items
