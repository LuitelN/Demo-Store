import frappe
import uuid
import hmac
import hashlib
import base64


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def make_payment(product_name, amount, items=None):
    try:
        order_items = []
        if items:
            for item in items:
                order_items.append({
                    "doctype": "Order Item",
                    "item_name": item.get("item_name"),
                    "price": item.get("price"),
                    "item_reference": item.get("name")
                })

        order = frappe.get_doc({
            "doctype": "Order",
            "order_id": str(uuid.uuid4()),
            "total_amount": float(amount),
            "status": "Pending",
            "items": order_items
        })
        order.insert(ignore_permissions=True)

        amount = str(int(float(order.total_amount)))

        transaction_id = str(uuid.uuid4())
        order.transaction_id = transaction_id
        order.save(ignore_permissions=True)
        frappe.db.commit()

        settings = frappe.get_single("Store Settings")
        secret_key = settings.get_password("esewa_secret_key")
        merchant_id = settings.esewa_merchant_id
        payment_url = settings.esewa_payment_url
        success_url = settings.esewa_success_url or "http://localhost:8000/api/method/store_demo.methods.payment_callback.payment_success"
        failure_url = settings.esewa_failed_url or "http://localhost:8000/api/method/store_demo.methods.payment_callback.payment_failed"

        signature_string = f"total_amount={amount},transaction_uuid={transaction_id},product_code={merchant_id}"

        signature = base64.b64encode(
            hmac.new(
                secret_key.encode("utf-8"),
                signature_string.encode("utf-8"),
                hashlib.sha256
            ).digest()
        ).decode()

        return {
            "url": payment_url,
            "params": {
                "amount": amount,
                "tax_amount": "0",
                "total_amount": amount,
                "transaction_uuid": transaction_id,
                "product_code": merchant_id,
                "product_service_charge": "0",
                "product_delivery_charge": "0",
                "success_url": success_url,
                "failure_url": failure_url,
                "signed_field_names": "total_amount,transaction_uuid,product_code",
                "signature": signature
            }
        }
    except Exception as e:
        frappe.log_error(title="eSewa make_payment Error", message=frappe.get_traceback())
        raise


@frappe.whitelist()
def verify_payment(order_id):
    import requests

    order = frappe.get_doc("Order", order_id)

    if not order.transaction_id:
        return {"success": False, "message": "No transaction ID found for this order"}

    amount = str(int(float(order.total_amount)))

    settings = frappe.get_single("Store Settings")
    merchant_id = settings.esewa_merchant_id
    verification_url = settings.esewa_verification_url

    params = {
        "product_code": merchant_id,
        "total_amount": amount,
        "transaction_uuid": order.transaction_id
    }

    try:
        response = requests.get(verification_url, params=params)
        data = response.json()

        frappe.log_error(
            title="eSewa Verification Response",
            message=str(data)
        )

        if data.get("status") == "COMPLETE":
            order.status = "Paid"
            order.gateway_reference = data.get("ref_id", "")
            order.save(ignore_permissions=True)
            frappe.db.commit()
            return {"success": True, "message": f"Payment verified! Ref: {data.get('ref_id', '')}"}
        else:
            return {"success": False, "message": f"Payment not verified. Status: {data.get('status', 'Unknown')}"}

    except Exception as e:
        frappe.log_error(title="eSewa Verification Error", message=frappe.get_traceback())
        return {"success": False, "message": f"Verification failed: {str(e)}"}