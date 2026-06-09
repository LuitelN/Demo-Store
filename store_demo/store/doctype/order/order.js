frappe.ui.form.on("Order", {
    refresh(frm) {
        if (frm.doc.status === "Pending" && frm.doc.transaction_id) {
            frm.add_custom_button("Verify Payment", function() {
                frappe.call({
                    method: "store_demo.methods.esewa.verify_payment",
                    args: {
                        order_id: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message) {
                            frappe.msgprint({
                                title: "Verification Result",
                                message: r.message.message,
                                indicator: r.message.success ? "green" : "red"
                            });
                            if (r.message.success) {
                                frm.reload_doc();
                            }
                        }
                    }
                });
            }, "eSewa");
        }
    }
});