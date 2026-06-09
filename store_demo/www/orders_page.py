import frappe

no_cache = 1


def get_context(context):
    page = int(frappe.request.args.get("page", 1))
    page_size = 10
    start = (page - 1) * page_size

    orders = frappe.get_all(
        "Order",
        fields=["name", "total_amount", "status", "creation"],
        order_by="creation desc",
        limit=page_size,
        start=start
    )

    for order in orders:
        order["order_items"] = frappe.get_all(
            "Order Item",
            filters={"parent": order["name"]},
            fields=["item_name", "price"]
        )

    context.orders = orders
    context.page = page
    context.title = "Order History"