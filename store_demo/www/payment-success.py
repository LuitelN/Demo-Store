import frappe

def get_context(context):
    order_id = frappe.request.args.get("order_id")
    if order_id:
        context.order = frappe.get_doc("Order", order_id)
    else:
        context.order = None