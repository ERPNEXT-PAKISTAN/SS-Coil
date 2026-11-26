import frappe
from frappe import _
from frappe.utils import flt, getdate


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		filters.company = frappe.defaults.get_user_default("Company")
	if not filters.get("company"):
		frappe.throw(_("Select a Company."))
	if filters.get("from_date") and filters.get("to_date") and getdate(filters.from_date) > getdate(filters.to_date):
		frappe.throw(_("From Date cannot be after To Date."))

	columns = [
		{"label": _("DATE / TIME"), "fieldname": "receiving_datetime", "fieldtype": "Datetime", "width": 165},
		{"label": _("Tag No"), "fieldname": "tag_no", "fieldtype": "Data", "width": 145},
		{"label": _("Child Tag No"), "fieldname": "child_tag_no", "fieldtype": "Data", "width": 145},
		{"label": _("Specification"), "fieldname": "specification", "fieldtype": "Data", "width": 150},
		{"label": _("Thickness / MM"), "fieldname": "thickness", "fieldtype": "Float", "precision": 3, "width": 115},
		{"label": _("Width / MM"), "fieldname": "width", "fieldtype": "Float", "precision": 3, "width": 105},
		{"label": _("Mill Tag Weight"), "fieldname": "mill_tag_weight", "fieldtype": "Float", "precision": 3, "width": 130},
		{"label": _("Store Coil No."), "fieldname": "store_coil_no", "fieldtype": "Data", "width": 145},
		{"label": _("IN"), "fieldname": "in_qty", "fieldtype": "Float", "precision": 3, "width": 105},
		{"label": _("OUT"), "fieldname": "out_qty", "fieldtype": "Float", "precision": 3, "width": 105},
		{"label": _("Received Weight"), "fieldname": "received_weight", "fieldtype": "Float", "precision": 3, "width": 130},
		{"label": _("Scrap KGs"), "fieldname": "scrap_kgs", "fieldtype": "Float", "precision": 3, "width": 110},
		{"label": _("Finish Good"), "fieldname": "finish_good", "fieldtype": "Float", "precision": 3, "width": 115},
		{"label": _("Out Weight"), "fieldname": "out_weight", "fieldtype": "Float", "precision": 3, "width": 115},
		{"label": _("Balance"), "fieldname": "balance", "fieldtype": "Float", "precision": 3, "width": 110},
		{"label": _("Voucher No"), "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 155},
		{"label": _("DC No"), "fieldname": "delivery_note_no", "fieldtype": "Data", "width": 150},
		{"label": _("Invoice No"), "fieldname": "sales_invoice_no", "fieldtype": "Data", "width": 150},
		{"label": _("Customer"), "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 150},
		{"label": _("For Customer"), "fieldname": "for_customer", "fieldtype": "Link", "options": "For Customer", "width": 145},
	]

	joins, tag_expression = _joins_and_tag_expression()
	conditions = ["sle.company = %(company)s", "sle.is_cancelled = 0", "sle.actual_qty != 0"]
	values = {"company": filters.company}
	for field, sql in (
		("item_code", "sle.item_code = %(item_code)s"),
		("warehouse", "sle.warehouse = %(warehouse)s"),
		("item_group", "item.item_group = %(item_group)s"),
		("brand", "item.brand = %(brand)s"),
	):
		if filters.get(field):
			conditions.append(sql)
			values[field] = filters[field]
	if filters.get("batch_no"):
		conditions.append("(sle.batch_no = %(batch_no)s or tag.batch_no = %(batch_no)s or root_tag.batch_no = %(batch_no)s or root_sed.batch_no = %(batch_no)s or root_pri.batch_no = %(batch_no)s)")
		values["batch_no"] = filters.batch_no
	if filters.get("tag_no"):
		conditions.append(f"({tag_expression} like %(tag_no)s or tag.parent_tag_no like %(tag_no)s or tag.root_tag_no like %(tag_no)s or root_tag.tag_no like %(tag_no)s)")
		values["tag_no"] = f"%{filters.tag_no}%"
	if filters.get("customer"):
		conditions.append("coalesce(ste.custom_customer, dn.customer, si.customer, so.customer) = %(customer)s")
		values["customer"] = filters.customer
	if filters.get("from_date"):
		values["from_date"] = filters.from_date
	if filters.get("to_date"):
		values["to_date"] = filters.to_date

	base_where = " and ".join(conditions)
	date_to = " and sle.posting_date <= %(to_date)s" if filters.get("to_date") else ""
	date_from = " and sle.posting_date >= %(from_date)s" if filters.get("from_date") else ""
	period_rows = frappe.db.sql(
		f"""select { _select_fields(tag_expression) }
			from `tabStock Ledger Entry` sle {joins}
			where {base_where}{date_from}{date_to}
			order by sle.posting_date, sle.posting_time, sle.creation, sle.name""",
		values,
		as_dict=True,
	)
	coil_output_rows = _coil_output_events(filters)
	coil_input_rows = _coil_input_events(filters)
	coil_process_rows = coil_output_rows + coil_input_rows
	period_rows.extend(row for row in coil_process_rows if not filters.get("from_date") or getdate(row.posting_date) >= getdate(filters.from_date))
	period_rows.sort(key=_movement_order)

	opening_by_root = {}
	if filters.get("from_date"):
		opening_rows = frappe.db.sql(
			f"""select root_tag.tag_no as root_tag_no, sum(sle.actual_qty) as opening_qty
				from `tabStock Ledger Entry` sle {joins}
				where {base_where} and sle.posting_date < %(from_date)s{date_to}
				group by root_tag.tag_no""",
			values,
			as_dict=True,
		)
		opening_by_root = {row.root_tag_no: flt(row.opening_qty) for row in opening_rows}
		for row in coil_process_rows:
			if getdate(row.posting_date) < getdate(filters.from_date):
				opening_by_root[row.root_tag_no] = opening_by_root.get(row.root_tag_no, 0) + flt(row.actual_qty)

	document_refs = _document_refs({row.movement_tag_no for row in period_rows if row.movement_tag_no})
	balance_by_root = dict(opening_by_root)
	data = []
	for row in period_rows:
		root = row.root_tag_no or row.movement_tag_no
		qty = flt(row.actual_qty)
		balance_by_root[root] = balance_by_root.get(root, 0) + qty
		is_in = qty > 0
		is_receipt = is_in and (
			row.voucher_type == "Purchase Receipt"
			or (row.voucher_type == "Stock Entry" and row.stock_entry_purpose == "Material Receipt")
		)
		is_manufactured_finish = is_in and row.stock_entry_purpose == "Manufacture" and row.get("coil_event_type") == "OUTPUT" and not _is_scrap(row, filters)
		scrap_qty = abs(qty) if _is_scrap(row, filters) else 0
		refs = document_refs.get(row.movement_tag_no, {})
		data.append({
		"receiving_datetime": row.receiving_datetime,
			"tag_no": root,
			"child_tag_no": row.movement_tag_no if row.movement_tag_no != root else "",
			"specification": row.specification,
			"thickness": row.thickness,
			"width": row.width,
			"mill_tag_weight": row.mill_tag_weight,
			"store_coil_no": row.store_coil_no,
			"in_qty": max(qty, 0),
			"out_qty": abs(min(qty, 0)),
			"received_weight": qty if is_receipt else 0,
			"scrap_kgs": scrap_qty,
			"finish_good": qty if is_manufactured_finish else 0,
			"out_weight": abs(min(qty, 0)),
			"balance": balance_by_root[root],
			"voucher_type": row.voucher_type,
			"voucher_no": row.voucher_no,
			"delivery_note_no": ", ".join(refs.get("delivery_notes", [])),
			"sales_invoice_no": ", ".join(refs.get("sales_invoices", [])),
			"customer": row.customer,
			"for_customer": row.for_customer,
		})
	return columns, data


def _joins_and_tag_expression():
	tag_expression = "coalesce(sed.custom_output_tag_no, sed.custom_tag_no, pri.custom_tag_no, dni.custom_tag_no, sii.custom_tag_no, sle.batch_no, '')"
	joins = f"""
		left join `tabItem` item on item.name = sle.item_code
		left join `tabStock Entry Detail` sed on sle.voucher_type = 'Stock Entry' and sed.name = sle.voucher_detail_no
		left join `tabStock Entry` ste on ste.name = sle.voucher_no and sle.voucher_type = 'Stock Entry'
		left join `tabPurchase Receipt Item` pri on sle.voucher_type = 'Purchase Receipt' and pri.name = sle.voucher_detail_no
		left join `tabPurchase Receipt` pr on pr.name = sle.voucher_no and sle.voucher_type = 'Purchase Receipt'
		left join `tabDelivery Note Item` dni on sle.voucher_type = 'Delivery Note' and dni.name = sle.voucher_detail_no
		left join `tabDelivery Note` dn on dn.name = sle.voucher_no and sle.voucher_type = 'Delivery Note'
		left join `tabSales Invoice Item` sii on sle.voucher_type = 'Sales Invoice' and sii.name = sle.voucher_detail_no
		left join `tabSales Invoice` si on si.name = sle.voucher_no and sle.voucher_type = 'Sales Invoice'
		left join `tabTag Registry` tag on tag.tag_no = {tag_expression}
		left join `tabTag Registry` root_tag on root_tag.tag_no = coalesce(tag.root_tag_no, tag.parent_tag_no, tag.tag_no, {tag_expression})
		left join `tabSales Order` so on so.name = coalesce(tag.sales_order, root_tag.sales_order)
		left join `tabStock Entry` root_se on root_tag.source_doctype = 'Stock Entry' and root_se.name = root_tag.source_docname
		left join `tabPurchase Receipt` root_pr on root_tag.source_doctype = 'Purchase Receipt' and root_pr.name = root_tag.source_docname
		left join `tabStock Entry Detail` root_sed on root_tag.source_child_doctype = 'Stock Entry Detail' and root_sed.name = root_tag.source_child_name
		left join `tabPurchase Receipt Item` root_pri on root_tag.source_child_doctype = 'Purchase Receipt Item' and root_pri.name = root_tag.source_child_name
	"""
	return joins, tag_expression


def _select_fields(tag_expression):
	return f"""
		{tag_expression} as movement_tag_no,
		coalesce(root_tag.tag_no, tag.root_tag_no, tag.parent_tag_no, {tag_expression}) as root_tag_no,
		timestamp(sle.posting_date, sle.posting_time) as receiving_datetime,
		coalesce(root_sed.custom_specification, root_pri.custom_specification,
			sed.custom_specification, pri.custom_specification, '') as specification,
		coalesce(root_sed.custom_thickness, root_pri.custom_thickness,
			sed.custom_thickness, pri.custom_thickness) as thickness,
		coalesce(root_sed.custom_width, root_pri.custom_width,
			sed.custom_width, pri.custom_width) as width,
		coalesce(root_sed.custom_estimated_wt, root_pri.custom_estimated_wt,
			sed.custom_estimated_wt, pri.custom_estimated_wt, 0) as mill_tag_weight,
		coalesce(root_sed.batch_no, root_pri.batch_no, root_tag.batch_no,
			sle.batch_no, tag.batch_no, root_tag.tag_no, {tag_expression}) as store_coil_no,
		sle.actual_qty, sle.posting_date, sle.posting_time, sle.creation,
		sle.voucher_type, sle.voucher_no, sle.item_code, item.item_group,
		ste.purpose as stock_entry_purpose,
		case when ste.purpose = 'Manufacture' and sed.is_finished_item = 1 then 'OUTPUT'
			when ste.purpose = 'Manufacture' then 'INPUT' else null end as coil_event_type,
		coalesce(ste.custom_customer, dn.customer, si.customer, so.customer) as customer,
		coalesce(sed.custom_for_customer, pri.custom_for_customer, ste.custom_for_customer, so.custom_for_customer,
			root_sed.custom_for_customer, root_pri.custom_for_customer) as for_customer
	"""


def _document_refs(tags):
	if not tags:
		return {}
	tags = tuple(tags)
	refs = {}
	for row in frappe.db.sql(
		"""select distinct dni.custom_tag_no as tag_no, dn.name as document_no
			from `tabDelivery Note Item` dni inner join `tabDelivery Note` dn on dn.name = dni.parent
			where dn.docstatus < 2 and dni.custom_tag_no in %(tags)s
			order by dn.posting_date, dn.name""",
		{"tags": tags}, as_dict=True,
	):
		refs.setdefault(row.tag_no, {"delivery_notes": [], "sales_invoices": []})["delivery_notes"].append(row.document_no)
	for row in frappe.db.sql(
		"""select distinct sii.custom_tag_no as tag_no, si.name as document_no
			from `tabSales Invoice Item` sii inner join `tabSales Invoice` si on si.name = sii.parent
			where si.docstatus < 2 and sii.custom_tag_no in %(tags)s
			order by si.posting_date, si.name""",
		{"tags": tags}, as_dict=True,
	):
		refs.setdefault(row.tag_no, {"delivery_notes": [], "sales_invoices": []})["sales_invoices"].append(row.document_no)
	return refs


def _coil_output_events(filters):
	conditions = [
		"so.company = %(company)s",
		"ifnull(trim(co.tag_no), '') != ''",
		"not exists (select 1 from `tabStock Ledger Entry` ledger "
		"inner join `tabStock Entry Detail` detail on detail.name = ledger.voucher_detail_no "
		"where ledger.voucher_type = 'Stock Entry' and ledger.company = %(company)s "
		"and ledger.is_cancelled = 0 and ledger.actual_qty > 0 "
		"and coalesce(detail.custom_output_tag_no, detail.custom_tag_no) = co.tag_no)",
	]
	values = {"company": filters.company}
	if filters.get("item_code"):
		conditions.append("coalesce(detail.item_code, registry.item_code) = %(item_code)s")
		values["item_code"] = filters.item_code
	if filters.get("item_group"):
		conditions.append("item.item_group = %(item_group)s")
		values["item_group"] = filters.item_group
	if filters.get("brand"):
		conditions.append("item.brand = %(brand)s")
		values["brand"] = filters.brand
	if filters.get("warehouse"):
		conditions.append("coalesce(detail.t_warehouse, soi.warehouse) = %(warehouse)s")
		values["warehouse"] = filters.warehouse
	if filters.get("batch_no"):
		conditions.append("(detail.batch_no = %(batch_no)s or registry.batch_no = %(batch_no)s or root_registry.batch_no = %(batch_no)s or root_detail.batch_no = %(batch_no)s or root_pri.batch_no = %(batch_no)s)")
		values["batch_no"] = filters.batch_no
	if filters.get("tag_no"):
		conditions.append("(co.tag_no like %(tag_no)s or registry.parent_tag_no like %(tag_no)s or registry.root_tag_no like %(tag_no)s or root_registry.tag_no like %(tag_no)s)")
		values["tag_no"] = f"%{filters.tag_no}%"
	if filters.get("customer"):
		conditions.append("coalesce(co.customer, so.customer) = %(customer)s")
		values["customer"] = filters.customer
	if filters.get("to_date"):
		conditions.append("coalesce(manufacture.posting_date, date(sc.modified)) <= %(to_date)s")
		values["to_date"] = filters.to_date
	return frappe.db.sql(
		f"""select
			co.tag_no as movement_tag_no,
			coalesce(root_registry.tag_no, registry.root_tag_no, registry.parent_tag_no, co.tag_no) as root_tag_no,
			timestamp(coalesce(manufacture.posting_date, date(sc.modified)),
				coalesce(manufacture.posting_time, time(sc.modified))) as receiving_datetime,
			coalesce(root_detail.custom_specification, root_pri.custom_specification, sc.specifications, '') as specification,
			coalesce(root_detail.custom_thickness, root_pri.custom_thickness, co.thickness) as thickness,
			coalesce(root_detail.custom_width, root_pri.custom_width, co.width) as width,
			coalesce(root_detail.custom_estimated_wt, root_pri.custom_estimated_wt, 0) as mill_tag_weight,
		coalesce(root_detail.batch_no, root_pri.batch_no, root_registry.batch_no, detail.batch_no, co.tag_no, root_registry.tag_no) as store_coil_no,
			coalesce(nullif(co.actual_wt, 0), nullif(co.estimated_wt, 0), 0) as actual_qty,
			coalesce(manufacture.posting_date, date(sc.modified)) as posting_date,
			coalesce(manufacture.name, sc.name) as voucher_no,
			case when manufacture.name is not null then 'Stock Entry' else 'SS Coil' end as voucher_type,
			coalesce(detail.item_code, registry.item_code, co.`class`) as item_code,
			item.item_group,
			'Manufacture' as stock_entry_purpose,
			coalesce(co.customer, so.customer) as customer,
			coalesce(co.for_customer, so.custom_for_customer, root_detail.custom_for_customer, root_pri.custom_for_customer) as for_customer,
			coalesce(manufacture.posting_time, time(sc.modified)) as posting_time,
			sc.creation as creation, 'OUTPUT' as coil_event_type
			from `tabCoil Output` co
			inner join `tabSS Coil` sc on sc.name = co.parent and co.parentfield = 'job_output'
			left join `tabSales Order` so on so.name = sc.order_no
			left join `tabSales Order Item` soi on soi.name = sc.sales_order_item
			left join `tabTag Registry` registry on registry.tag_no = co.tag_no
			left join `tabTag Registry` root_registry on root_registry.tag_no = coalesce(registry.root_tag_no, registry.parent_tag_no, registry.tag_no)
			left join `tabStock Entry Detail` detail on coalesce(detail.custom_output_tag_no, detail.custom_tag_no) = co.tag_no and detail.is_finished_item = 1
			left join `tabStock Entry` manufacture on manufacture.name = detail.parent and manufacture.docstatus = 1 and manufacture.purpose = 'Manufacture'
			left join `tabItem` item on item.name = coalesce(detail.item_code, registry.item_code, co.`class`)
			left join `tabStock Entry` root_se on root_registry.source_doctype = 'Stock Entry' and root_se.name = root_registry.source_docname
			left join `tabPurchase Receipt` root_pr on root_registry.source_doctype = 'Purchase Receipt' and root_pr.name = root_registry.source_docname
			left join `tabStock Entry Detail` root_detail on root_registry.source_child_doctype = 'Stock Entry Detail' and root_detail.name = root_registry.source_child_name
			left join `tabPurchase Receipt Item` root_pri on root_registry.source_child_doctype = 'Purchase Receipt Item' and root_pri.name = root_registry.source_child_name
			where {' and '.join(conditions)}
			order by posting_date, co.tag_no""",
		values,
		as_dict=True,
	)


def _coil_input_events(filters):
	conditions = [
		"so.company = %(company)s",
		"ifnull(trim(input.tag_no), '') != ''",
		"coalesce(nullif(input.actual_wt, 0), input.estimated_wt, 0) > 0",
		"exists (select 1 from `tabCoil Output` output_row where output_row.parent = sc.name and output_row.parentfield = 'job_output' and ifnull(trim(output_row.tag_no), '') != '')",
		"not exists (select 1 from `tabStock Ledger Entry` ledger "
		"inner join `tabStock Entry Detail` detail on detail.name = ledger.voucher_detail_no "
		"inner join `tabStock Entry` entry on entry.name = ledger.voucher_no "
		"where ledger.voucher_type = 'Stock Entry' and ledger.company = %(company)s "
		"and ledger.is_cancelled = 0 and ledger.actual_qty < 0 and entry.purpose = 'Manufacture' "
		"and detail.is_finished_item = 0 and detail.custom_tag_no = input.tag_no)",
	]
	values = {"company": filters.company}
	if filters.get("item_code"):
		conditions.append("coalesce(detail.item_code, registry.item_code, input.class) = %(item_code)s")
		values["item_code"] = filters.item_code
	if filters.get("item_group"):
		conditions.append("item.item_group = %(item_group)s")
		values["item_group"] = filters.item_group
	if filters.get("brand"):
		conditions.append("item.brand = %(brand)s")
		values["brand"] = filters.brand
	if filters.get("warehouse"):
		conditions.append("coalesce(detail.s_warehouse, soi.warehouse) = %(warehouse)s")
		values["warehouse"] = filters.warehouse
	if filters.get("batch_no"):
		conditions.append("(detail.batch_no = %(batch_no)s or registry.batch_no = %(batch_no)s or root_registry.batch_no = %(batch_no)s or root_detail.batch_no = %(batch_no)s or root_pri.batch_no = %(batch_no)s)")
		values["batch_no"] = filters.batch_no
	if filters.get("tag_no"):
		conditions.append("(input.tag_no like %(tag_no)s or registry.parent_tag_no like %(tag_no)s or registry.root_tag_no like %(tag_no)s or root_registry.tag_no like %(tag_no)s)")
		values["tag_no"] = f"%{filters.tag_no}%"
	if filters.get("customer"):
		conditions.append("so.customer = %(customer)s")
		values["customer"] = filters.customer
	if filters.get("to_date"):
		conditions.append("coalesce(manufacture.posting_date, date(sc.modified)) <= %(to_date)s")
		values["to_date"] = filters.to_date
	return frappe.db.sql(
		f"""select
			input.tag_no as movement_tag_no,
			coalesce(root_registry.tag_no, registry.root_tag_no, registry.parent_tag_no, input.tag_no) as root_tag_no,
			timestamp(coalesce(manufacture.posting_date, date(sc.modified)),
				coalesce(manufacture.posting_time, time(sc.modified))) as receiving_datetime,
			coalesce(root_detail.custom_specification, root_pri.custom_specification, sc.specifications, '') as specification,
			coalesce(root_detail.custom_thickness, root_pri.custom_thickness) as thickness,
			coalesce(root_detail.custom_width, root_pri.custom_width) as width,
			coalesce(root_detail.custom_estimated_wt, root_pri.custom_estimated_wt, 0) as mill_tag_weight,
			coalesce(root_detail.batch_no, root_pri.batch_no, root_registry.batch_no, detail.batch_no, root_registry.tag_no, input.tag_no) as store_coil_no,
			-coalesce(nullif(input.actual_wt, 0), nullif(input.estimated_wt, 0), 0) as actual_qty,
			coalesce(manufacture.posting_date, date(sc.modified)) as posting_date,
			coalesce(manufacture.name, sc.name) as voucher_no,
			case when manufacture.name is not null then 'Stock Entry' else 'SS Coil' end as voucher_type,
			coalesce(detail.item_code, registry.item_code, input.class) as item_code,
			item.item_group,
			'Manufacture' as stock_entry_purpose,
			so.customer as customer,
			coalesce(so.custom_for_customer, root_detail.custom_for_customer, root_pri.custom_for_customer) as for_customer,
			coalesce(manufacture.posting_time, time(sc.modified)) as posting_time, sc.creation as creation,
			'INPUT' as coil_event_type
			from `tabCoil Input` input
			inner join `tabSS Coil` sc on sc.name = input.parent and input.parentfield = 'input_coil'
			inner join `tabSales Order` so on so.name = sc.order_no
			left join `tabSales Order Item` soi on soi.name = sc.sales_order_item
			left join `tabTag Registry` registry on registry.tag_no = input.tag_no
			left join `tabTag Registry` root_registry on root_registry.tag_no = coalesce(registry.root_tag_no, registry.parent_tag_no, registry.tag_no)
			left join `tabStock Entry Detail` detail on detail.custom_tag_no = input.tag_no and detail.is_finished_item = 0
			left join `tabStock Entry` manufacture on manufacture.name = detail.parent and manufacture.docstatus = 1 and manufacture.purpose = 'Manufacture'
			left join `tabItem` item on item.name = coalesce(detail.item_code, registry.item_code, input.class)
			left join `tabStock Entry` root_se on root_registry.source_doctype = 'Stock Entry' and root_se.name = root_registry.source_docname
			left join `tabPurchase Receipt` root_pr on root_registry.source_doctype = 'Purchase Receipt' and root_pr.name = root_registry.source_docname
			left join `tabStock Entry Detail` root_detail on root_registry.source_child_doctype = 'Stock Entry Detail' and root_detail.name = root_registry.source_child_name
			left join `tabPurchase Receipt Item` root_pri on root_registry.source_child_doctype = 'Purchase Receipt Item' and root_pri.name = root_registry.source_child_name
			where {' and '.join(conditions)}
			order by posting_date, input.tag_no""",
		values,
		as_dict=True,
	)


def _movement_order(row):
	priority = {"INPUT": 0, "OUTPUT": 1}.get(row.get("coil_event_type"), 0)
	return (str(row.posting_date or ""), str(row.get("posting_time") or ""), str(row.get("creation") or ""), row.voucher_no or "", priority, row.movement_tag_no or "")


def _is_scrap(row, filters):
	if filters.get("scrap_item") and row.item_code == filters.scrap_item:
		return True
	if filters.get("scrap_item_group") and row.item_group == filters.scrap_item_group:
		return True
	return "scrap" in (row.item_group or "").lower()
