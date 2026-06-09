frappe.realtime.on("global_test", function(data) {
    frappe.msgprint(data.message);
});