import frappe
import uuid
import hmac
import hashlib
import base64


SANDBOX_URL = "https://rc-epay.esewa.com.np/api/epay/main/v2/form"


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def make_payment(product_name, amount):
    try:
        order = frappe.get_doc({
            "doctype": "Order",
            "order_id": str(uuid.uuid4()),
            "total_amount": float(amount),
            "status": "Pending"
        })
        order.insert(ignore_permissions=True)
        order_id = order.name

        amount = str(int(float(order.total_amount)))
        merchant_id = "EPAYTEST"

        transaction_id = str(uuid.uuid4())
        order.transaction_id = transaction_id
        order.save(ignore_permissions=True)
        frappe.db.commit()

        settings = frappe.get_single("Store Settings")
        secret_key = settings.get_password("esewa_secret_key")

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
            "url": SANDBOX_URL,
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