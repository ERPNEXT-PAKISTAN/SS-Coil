"""Keep SS Coil Space workspace links and shortcuts in sync with app doctypes/reports."""

import frappe

WORKSPACE_NAME = "SS Coil Space"
SS_COIL_FLOW_PAGE = "ss-coil-flow"
ITEM_LEDGER_PAGE = "item-ledger"

# Standalone DocTypes in the SS Coil module (exclude child tables).
APP_DOCTYPES = (
	"SS Coil",
	"SO Production Plan",
	"Tag Number Settings",
	"Coil Balance Type",
	"Tolerances on Thickness",
	"Mills",
	"Tag Registry",
	"For Customer",
)

# ERPNext doctypes heavily used by this app.
TRACKING_DOCTYPES = (
	"Sales Order",
	"Stock Entry",
	"Purchase Receipt",
	"Purchase Invoice",
	"Delivery Note",
	"Sales Invoice",
)

SCRIPT_REPORTS = (
	("SS Coil Sales Report", "Sales Invoice"),
	("Tag Registry Trace", "Tag Registry"),
	("Production Planning", "Sales Order"),
	("Production Planning SS Coil", "SS Coil"),
	("Coil Stock Movement", "Stock Ledger Entry"),
	("Coil Tag Stock Trace", "Tag Registry"),
	("Item Report", "Stock Ledger Entry"),
)

WORKSPACE_NUMBER_CARDS = (
	{"label": "Total SS Coils", "number_card_name": "Total SS Coils"},
	{"label": "SS Coils Not Started", "number_card_name": "SS Coils Not Started"},
	{"label": "SS Coils In Process", "number_card_name": "SS Coils In Process"},
	{"label": "SS Coils Completed", "number_card_name": "SS Coils Completed"},
)

WORKSPACE_CHARTS = (
	{"chart_name": "SS Coil by Status", "label": "SS Coil by Status"},
	{"chart_name": "Tag Registry by Status", "label": "Tag Registry by Status"},
)

WORKSPACE_CONTENT = (
	'[{"id":"ss-ind-header","type":"header","data":{"text":"<span class=\\"h4\\"><b>Indicators</b></span>","col":12}},'
	'{"id":"ss-nc-total","type":"number_card","data":{"number_card_name":"Total SS Coils","col":3}},'
	'{"id":"ss-nc-ns","type":"number_card","data":{"number_card_name":"SS Coils Not Started","col":3}},'
	'{"id":"ss-nc-ip","type":"number_card","data":{"number_card_name":"SS Coils In Process","col":3}},'
	'{"id":"ss-nc-done","type":"number_card","data":{"number_card_name":"SS Coils Completed","col":3}},'
	'{"id":"ss-card-1","type":"card","data":{"card_name":"Planning & Production","col":4}},'
	'{"id":"ss-card-2","type":"card","data":{"card_name":"Documents & Tracking","col":4}},'
	'{"id":"ss-card-3","type":"card","data":{"card_name":"Reports & Settings","col":4}},'
	'{"id":"ss-chart-status","type":"chart","data":{"chart_name":"SS Coil by Status","col":6}},'
	'{"id":"ss-chart-tags","type":"chart","data":{"chart_name":"Tag Registry by Status","col":6}}]'
)

WORKSPACE_SHORTCUTS = (
	{"type": "Report", "link_to": "SS Coil Sales Report", "label": "SS Coil Sales Report", "color": "Green", "doc_view": "List"},
	{"type": "Page", "link_to": ITEM_LEDGER_PAGE, "label": "Item Ledger", "color": "Blue", "doc_view": ""},
	{"type": "Page", "link_to": SS_COIL_FLOW_PAGE, "label": "SS Coil Flow", "color": "Orange", "doc_view": ""},
	{"type": "DocType", "link_to": "SS Coil", "label": "SS Coil", "color": "Blue", "doc_view": "List"},
	{"type": "DocType", "link_to": "Sales Order", "label": "Sales Order", "color": "Orange", "doc_view": "List"},
	{"type": "DocType", "link_to": "Stock Entry", "label": "Stock Entry", "color": "Green", "doc_view": "List"},
	{"type": "DocType", "link_to": "Tag Registry", "label": "Tag Registry", "color": "Purple", "doc_view": "List"},
	{"type": "DocType", "link_to": "Mills", "label": "Mills", "color": "Grey", "doc_view": "List"},
	{"type": "DocType", "link_to": "SO Production Plan", "label": "SO Production Plan", "color": "Cyan", "doc_view": "List"},
	{"type": "DocType", "link_to": "For Customer", "label": "For Customer", "color": "Pink", "doc_view": "List"},
	{"type": "DocType", "link_to": "Tag Number Settings", "label": "Tag Number Settings", "color": "Yellow", "doc_view": "List"},
	{"type": "DocType", "link_to": "Coil Balance Type", "label": "Coil Balance Type", "color": "Cyan", "doc_view": "List"},
	{"type": "DocType", "link_to": "Tolerances on Thickness", "label": "Tolerances on Thickness", "color": "Blue", "doc_view": "List"},
	{"type": "Report", "link_to": "Production Planning", "label": "Production Planning", "color": "Red", "doc_view": "List"},
	{"type": "Report", "link_to": "Tag Registry Trace", "label": "Tag Registry Trace", "color": "Red", "doc_view": "List"},
	{"type": "Report", "link_to": "Coil Stock Movement", "label": "Coil Stock Movement", "color": "Blue", "doc_view": "List"},
	{"type": "Report", "link_to": "Coil Tag Stock Trace", "label": "Coil Tag Stock Trace", "color": "Purple", "doc_view": "List"},
	{"type": "Report", "link_to": "Item Report", "label": "Item Report", "color": "Blue", "doc_view": "List"},
)

SIDEBAR_ITEMS = (
	{"type": "Link", "label": "Home", "link_to": WORKSPACE_NAME, "link_type": "Workspace", "icon": "home", "indent": 0, "child": 0},
	{"type": "Link", "label": "Item Ledger", "link_to": ITEM_LEDGER_PAGE, "link_type": "Page", "icon": "list-ordered", "indent": 0, "child": 0},
	{"type": "Link", "label": "SS Coil Flow", "link_to": SS_COIL_FLOW_PAGE, "link_type": "Page", "icon": "route", "indent": 0, "child": 0},
	{"type": "Section Break", "label": "Production", "icon": "layers", "indent": 0, "child": 0, "collapsible": 1, "keep_closed": 0},
	{"type": "Link", "label": "SO Production Plan", "link_to": "SO Production Plan", "link_type": "DocType", "icon": "", "indent": 1, "child": 1},
	{"type": "Link", "label": "Mills", "link_to": "Mills", "link_type": "DocType", "icon": "tool", "indent": 1, "child": 1},
	{"type": "Link", "label": "Tag Number Settings", "link_to": "Tag Number Settings", "link_type": "DocType", "icon": "settings", "indent": 1, "child": 1},
	{"type": "Link", "label": "Coil Balance Type", "link_to": "Coil Balance Type", "link_type": "DocType", "icon": "sliders", "indent": 1, "child": 1},
	{"type": "Link", "label": "Tolerances on Thickness", "link_to": "Tolerances on Thickness", "link_type": "DocType", "icon": "ruler", "indent": 1, "child": 1},
	{"type": "Link", "label": "For Customer", "link_to": "For Customer", "link_type": "DocType", "icon": "users", "indent": 1, "child": 1},
	{"type": "Section Break", "label": "Documents", "icon": "folder", "indent": 0, "child": 0, "collapsible": 1, "keep_closed": 0},
	{"type": "Link", "label": "Stock Entry", "link_to": "Stock Entry", "link_type": "DocType", "icon": "package", "indent": 1, "child": 1},
	{"type": "Link", "label": "Sales Order", "link_to": "Sales Order", "link_type": "DocType", "icon": "shopping-cart", "indent": 1, "child": 1},
	{"type": "Link", "label": "SS Coil", "link_to": "SS Coil", "link_type": "DocType", "icon": "layers", "indent": 1, "child": 1},
	{"type": "Link", "label": "Delivery Note", "link_to": "Delivery Note", "link_type": "DocType", "icon": "truck", "indent": 1, "child": 1},
	{"type": "Link", "label": "Sales Invoice", "link_to": "Sales Invoice", "link_type": "DocType", "icon": "receipt", "indent": 1, "child": 1},
	{"type": "Link", "label": "Tag Registry", "link_to": "Tag Registry", "link_type": "DocType", "icon": "tag", "indent": 1, "child": 1},
	{"type": "Section Break", "label": "Reports", "icon": "notepad-text", "indent": 0, "child": 0, "collapsible": 1, "keep_closed": 1},
	{"type": "Link", "label": "SS Coil Sales Report", "link_to": "SS Coil Sales Report", "link_type": "Report", "icon": "", "indent": 1, "child": 1},
	{"type": "Link", "label": "Production Planning", "link_to": "Production Planning", "link_type": "Report", "icon": "", "indent": 1, "child": 1},
	{"type": "Link", "label": "Production Planning SS Coil", "link_to": "Production Planning SS Coil", "link_type": "Report", "icon": "", "indent": 1, "child": 1},
	{"type": "Link", "label": "Tag Registry Trace", "link_to": "Tag Registry Trace", "link_type": "Report", "icon": "", "indent": 1, "child": 1},
	{"type": "Link", "label": "Coil Stock Movement", "link_to": "Coil Stock Movement", "link_type": "Report", "icon": "package", "indent": 1, "child": 1},
	{"type": "Link", "label": "Coil Tag Stock Trace", "link_to": "Coil Tag Stock Trace", "link_type": "Report", "icon": "git-branch", "indent": 1, "child": 1},
	{"type": "Link", "label": "Item Report", "link_to": "Item Report", "link_type": "Report", "icon": "package", "indent": 1, "child": 1},
)


def _existing_doctypes(names):
	return [name for name in names if frappe.db.exists("DocType", name)]


def _append_doctype_link(doc, label, doctype, onboard=0):
	if not frappe.db.exists("DocType", doctype):
		return
	doc.append(
		"links",
		{
			"type": "Link",
			"label": label or doctype,
			"link_type": "DocType",
			"link_to": doctype,
			"onboard": onboard,
			"is_query_report": 0,
			"hidden": 0,
		},
	)


def _append_report_link(doc, report_name, ref_doctype):
	if not frappe.db.exists("Report", report_name):
		return
	doc.append(
		"links",
		{
			"type": "Link",
			"label": report_name,
			"link_type": "Report",
			"link_to": report_name,
			"report_ref_doctype": ref_doctype,
			"is_query_report": 1,
			"onboard": 0,
			"hidden": 0,
		},
	)


def sync_ss_coil_workspace():
	"""Rebuild SS Coil Space shortcuts, card links, and sidebar from app catalog."""
	if not frappe.db.exists("Workspace", WORKSPACE_NAME):
		return {"status": "skipped", "reason": "workspace missing"}

	ws = frappe.get_doc("Workspace", WORKSPACE_NAME)
	ws.links = []

	if frappe.db.exists("Page", SS_COIL_FLOW_PAGE):
		ws.append(
			"links",
			{
				"type": "Link",
				"label": "SS Coil Flow",
				"link_type": "Page",
				"link_to": SS_COIL_FLOW_PAGE,
				"onboard": 1,
				"is_query_report": 0,
				"hidden": 0,
			},
		)
	if frappe.db.exists("Page", ITEM_LEDGER_PAGE):
		ws.append(
			"links",
			{
				"type": "Link",
				"label": "Item Ledger",
				"link_type": "Page",
				"link_to": ITEM_LEDGER_PAGE,
				"onboard": 1,
				"is_query_report": 0,
				"hidden": 0,
			},
		)

	ws.append("links", {"type": "Card Break", "label": "Planning & Production", "hidden": 0, "onboard": 0})
	for dt in _existing_doctypes(APP_DOCTYPES):
		_append_doctype_link(ws, dt, dt, onboard=1 if dt == "SS Coil" else 0)

	ws.append("links", {"type": "Card Break", "label": "Documents & Tracking", "hidden": 0, "onboard": 0})
	for dt in _existing_doctypes(TRACKING_DOCTYPES):
		_append_doctype_link(ws, dt, dt, onboard=1 if dt in ("Sales Order", "Stock Entry") else 0)

	ws.append("links", {"type": "Card Break", "label": "Reports & Settings", "hidden": 0, "onboard": 0})
	for report_name, ref_doctype in SCRIPT_REPORTS:
		_append_report_link(ws, report_name, ref_doctype)

	if frappe.db.exists("Page", "print-designer"):
		ws.append(
			"links",
			{
				"type": "Link",
				"label": "Print Designer",
				"link_type": "Page",
				"link_to": "print-designer",
				"onboard": 0,
				"is_query_report": 0,
				"hidden": 0,
			},
		)

	ws.shortcuts = []
	for row in WORKSPACE_SHORTCUTS:
		if row["type"] == "DocType" and not frappe.db.exists("DocType", row["link_to"]):
			continue
		if row["type"] == "Report" and not frappe.db.exists("Report", row["link_to"]):
			continue
		if row["type"] == "Page" and not frappe.db.exists("Page", row["link_to"]):
			continue
		ws.append("shortcuts", row)

	ws.number_cards = []
	for row in WORKSPACE_NUMBER_CARDS:
		if not frappe.db.exists("Number Card", row["number_card_name"]):
			continue
		ws.append("number_cards", row)

	ws.charts = []
	for row in WORKSPACE_CHARTS:
		if not frappe.db.exists("Dashboard Chart", row["chart_name"]):
			continue
		ws.append("charts", row)

	ws.content = WORKSPACE_CONTENT

	ws.save(ignore_permissions=True)
	_sync_workspace_sidebar()
	frappe.clear_cache(doctype="Workspace")
	return {"status": "ok", "workspace": WORKSPACE_NAME}


def _sync_workspace_sidebar():
	sidebar_name = WORKSPACE_NAME
	if not frappe.db.exists("Workspace Sidebar", sidebar_name):
		return

	doc = frappe.get_doc("Workspace Sidebar", sidebar_name)
	doc.items = []
	for row in SIDEBAR_ITEMS:
		if row.get("link_type") == "DocType" and row.get("link_to") and not frappe.db.exists("DocType", row["link_to"]):
			continue
		if row.get("link_type") == "Report" and row.get("link_to") and not frappe.db.exists("Report", row["link_to"]):
			continue
		if row.get("link_type") == "Page" and row.get("link_to") and not frappe.db.exists("Page", row["link_to"]):
			continue
		doc.append("items", row)

	doc.save(ignore_permissions=True)


@frappe.whitelist()
def setup_ss_coil_workspace():
	sync_ss_coil_workspace()
	frappe.db.commit()
	return {"status": "ok"}
