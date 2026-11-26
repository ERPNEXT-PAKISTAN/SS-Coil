import frappe


@frappe.whitelist()
def get_data(filters=None):
	"""Return the same rows as Item Report to the Item Ledger page."""
	report = frappe.get_doc("Report", "Item Report")
	if not report.has_permission("read"):
		frappe.throw("Not permitted to view Item Report", frappe.PermissionError)

	from ss_coil.ss_coil.report.item_report.item_report import execute

	columns, data = execute(frappe.parse_json(filters) if isinstance(filters, str) else filters or {})
	return {"columns": columns, "data": data}
