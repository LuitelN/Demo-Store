import frappe

def test():
    frappe.publish_realtime(
        event="global_test",
        message="Hello from backend 👋"
    )