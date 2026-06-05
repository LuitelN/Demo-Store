import frappe
from store_demo.methods.esewa import make_payment


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def initiate_payment(product_name, amount):
    return make_payment(product_name=product_name, amount=amount)