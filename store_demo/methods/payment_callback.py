import frappe
import json
import base64


@frappe.whitelist(allow_guest=True)
def payment_success():

    frappe.log_error(
        title="STORE SUCCESS CALLBACK",
        message=json.dumps(dict(frappe.form_dict), indent=2)
    )

    data = frappe.form_dict.get("data")
    success = False

    if data:
        try:
            decoded = json.loads(
                base64.b64decode(data).decode("utf-8")
            )

            transaction_uuid = decoded.get("transaction_uuid")
            status = decoded.get("status")

            order_name = frappe.db.get_value(
                "Order",
                {"transaction_id": transaction_uuid},
                "name"
            )

            if order_name:
                order = frappe.get_doc("Order", order_name)
                if status and status.upper() == "COMPLETE":
                    order.status = "Paid"
                    success = True
                else:
                    order.status = "Failed"
                order.save(ignore_permissions=True)
                frappe.db.commit()

        except Exception as e:
            frappe.log_error(
                title="Store Callback Error",
                message=str(e)
            )

    frappe.local.response["type"] = "redirect"
    frappe.local.response["location"] = "/payment-success" if success else "/payment-failed"


@frappe.whitelist(allow_guest=True)
def payment_failed():

    order_id = frappe.form_dict.get("order_id")

    if order_id:
        order_name = frappe.db.get_value(
            "Order",
            {"order_id": order_id},
            "name"
        )

        if order_name:
            order = frappe.get_doc("Order", order_name)
            order.status = "Failed"
            order.save(ignore_permissions=True)
            frappe.db.commit()

    frappe.local.response["type"] = "redirect"
    frappe.local.response["location"] = "/payment-failed"
