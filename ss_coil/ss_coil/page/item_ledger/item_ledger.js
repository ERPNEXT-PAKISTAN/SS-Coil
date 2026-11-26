frappe.pages["item-ledger"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({ parent: wrapper, title: __("Item Ledger"), single_column: true });
	new ItemLedgerPage(wrapper);
	frappe.breadcrumbs.add({ module: "SS Coil", type: "Page", name: "item-ledger" });
};

class ItemLedgerPage {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.page = wrapper.page;
		this.$main = $(wrapper).find(".layout-main-section");
		this.filters = {};
		this.columns = [];
		this.rows = [];
		this.active_view = "ledger";
		this.render_shell();
		this.make_filters();
		this.bind_events();
		this.load();
	}

	render_shell() {
		this.$main.html(`
			<style>
				.item-ledger-page { --il-ink:#182b3a; --il-muted:#718096; --il-line:#e5ebf0; --il-blue:#176b87; color:var(--il-ink); }
				.item-ledger-page .il-hero { display:block; padding:12px 15px; border:1px solid #dce8ed; border-radius:14px; background:linear-gradient(115deg,#f0f8fa 0%,#fff 62%,#f5f8fc 100%); margin-bottom:14px; }
				.item-ledger-page .il-heading-row { display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:7px; }
				.item-ledger-page .il-eyebrow { color:var(--il-blue); font-size:11px; font-weight:700; letter-spacing:.12em; text-transform:uppercase; margin-bottom:5px; }
				.item-ledger-page .il-title { font-size:25px; font-weight:700; letter-spacing:-.03em; margin:0; }
				.item-ledger-page .il-subtitle { color:var(--il-muted); margin-top:6px; max-width:680px; }
				.item-ledger-page .il-hero-mark { display:flex; align-items:center; justify-content:center; width:32px; height:32px; border-radius:9px; background:#dceff3; color:var(--il-blue); flex:none; }
				.item-ledger-page .il-filters, .item-ledger-page .il-table-card { background:#fff; border:1px solid var(--il-line); border-radius:12px; box-shadow:0 2px 8px rgba(25,45,60,.035); }
				.item-ledger-page .il-filters { padding:0; margin:0; overflow:visible; background:transparent; border:0; box-shadow:none; }
				.item-ledger-page .il-section-head { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:6px; flex:none; }
				.item-ledger-page .il-section-title { font-size:14px; font-weight:700; margin:0; }
				.item-ledger-page .il-filter-row { display:block; }
				.item-ledger-page .il-filter-grid { display:grid; grid-template-columns:repeat(6,minmax(135px,1fr)); align-items:end; gap:10px 12px; }
				.item-ledger-page .il-filter-grid .il-filter-control { min-width:0; }
				.item-ledger-page .il-filter-grid .form-group { margin-bottom:0; }
				.item-ledger-page .il-filter-grid .control-label { color:#637282; font-size:11px; font-weight:600; margin-bottom:5px; }
				.item-ledger-page .il-filter-grid .form-control { border-radius:7px; height:32px; }
				.item-ledger-page .il-filter-actions { display:flex; gap:7px; align-items:end; padding-bottom:1px; min-height:59px; }
				.item-ledger-page .il-kpis { display:grid; grid-template-columns:repeat(4,minmax(130px,1fr)); gap:12px; margin-bottom:17px; }
				.item-ledger-page .il-kpi { border:1px solid var(--il-line); border-radius:11px; background:#fff; padding:13px 16px; }
				.item-ledger-page .il-kpi-label { color:var(--il-muted); font-size:11px; font-weight:600; text-transform:uppercase; letter-spacing:.06em; }
				.item-ledger-page .il-kpi-value { font-size:21px; font-weight:700; margin-top:5px; font-variant-numeric:tabular-nums; }
				.item-ledger-page .il-kpi.in .il-kpi-value { color:#178458; }
				.item-ledger-page .il-kpi.out .il-kpi-value { color:#c35645; }
				.item-ledger-page .il-table-card { overflow:hidden; }
				.item-ledger-page .il-table-head { display:flex; justify-content:space-between; align-items:center; gap:12px; padding:14px 17px; border-bottom:1px solid var(--il-line); }
				.item-ledger-page .il-tabs { display:flex; gap:5px; padding:8px 14px 0; border-bottom:1px solid var(--il-line); background:#fff; }
				.item-ledger-page .il-tab { border:0; border-bottom:2px solid transparent; background:transparent; color:var(--il-muted); padding:9px 12px 10px; font-size:12px; font-weight:600; }
				.item-ledger-page .il-tab.active { color:var(--il-blue); border-bottom-color:var(--il-blue); }
				.item-ledger-page .il-table-subtitle { color:var(--il-muted); font-size:12px; margin-top:3px; }
				.item-ledger-page .il-table-wrap { overflow:auto; max-height:calc(100vh - 330px); min-height:340px; }
				.item-ledger-page table { border-collapse:separate; border-spacing:0; min-width:1850px; width:100%; font-size:12px; }
				.item-ledger-page th { position:sticky; top:0; z-index:2; background:#f7f9fb; color:#536474; text-align:left; text-transform:uppercase; letter-spacing:.04em; font-size:10px; font-weight:700; white-space:nowrap; }
				.item-ledger-page th, .item-ledger-page td { padding:10px 11px; border-bottom:1px solid #edf1f4; }
				.item-ledger-page td { white-space:nowrap; font-variant-numeric:tabular-nums; }
				.item-ledger-page tbody tr:hover { background:#f7fbfc; }
				.item-ledger-page .il-tag { font-weight:700; color:#24546a; }
				.item-ledger-page .il-parent-link { color:#176b87; font-weight:700; text-decoration:none; }
				.item-ledger-page .il-parent-link:hover { text-decoration:underline; }
				.item-ledger-page .il-child-tag { color:#6c7b88; }
				.item-ledger-page .il-in { color:#178458; font-weight:600; }
				.item-ledger-page .il-out { color:#c35645; font-weight:600; }
				.item-ledger-page .il-voucher { color:#176b87; font-weight:600; }
				.item-ledger-page .il-empty { padding:54px 20px; text-align:center; color:var(--il-muted); }
				.item-ledger-page .il-empty strong { display:block; color:var(--il-ink); font-size:14px; margin-bottom:5px; }
				.item-ledger-page .il-status { color:var(--il-muted); font-size:12px; }
				@media(max-width:1100px) { .item-ledger-page .il-filter-grid { grid-template-columns:repeat(4,minmax(135px,1fr)); } }
				@media(max-width:760px) { .item-ledger-page .il-hero { padding:18px; } .item-ledger-page .il-filter-grid { grid-template-columns:repeat(2,minmax(135px,1fr)); } .item-ledger-page .il-kpis { grid-template-columns:repeat(2,minmax(120px,1fr)); } .item-ledger-page .il-table-wrap { max-height:none; } }
				@media print { .item-ledger-page .il-filters, .item-ledger-page .il-hero-mark, .item-ledger-page .il-export, .item-ledger-page .il-refresh { display:none!important; } .item-ledger-page .il-table-wrap { max-height:none; overflow:visible; } }
			</style>
			<div class="item-ledger-page">
				<section class="il-hero">
					<div class="il-heading-row"><h1 class="il-title">${__("Item Ledger")}</h1><span class="il-status il-filter-status"></span><div class="il-hero-mark">${frappe.utils.icon("list-ordered", "sm")}</div></div>
					<div class="il-filters"><div class="il-filter-grid"></div></div>
				</section>
				<section class="il-kpis">
					<div class="il-kpi"><div class="il-kpi-label">${__("Ledger entries")}</div><div class="il-kpi-value" data-kpi="entries">—</div></div>
					<div class="il-kpi in"><div class="il-kpi-label">${__("Total IN")}</div><div class="il-kpi-value" data-kpi="in">—</div></div>
					<div class="il-kpi out"><div class="il-kpi-label">${__("Total OUT")}</div><div class="il-kpi-value" data-kpi="out">—</div></div>
					<div class="il-kpi"><div class="il-kpi-label">${__("Latest balance")}</div><div class="il-kpi-value" data-kpi="balance">—</div></div>
				</section>
				<section class="il-table-card">
					<div class="il-tabs"><button class="il-tab active" data-view="ledger">${__("Movement Ledger")}</button><button class="il-tab" data-view="summary">${__("Parent Tag Summary")}</button></div>
					<div class="il-table-head"><div><h2 class="il-section-title">${__("Movement history")}</h2><div class="il-table-subtitle">${__("Sorted by posting date and time · Scroll horizontally to see all ledger details")}</div></div><div><button class="btn btn-default btn-sm il-export">${__("Export CSV")}</button> <button class="btn btn-default btn-sm il-refresh">${__("Refresh")}</button></div></div>
					<div class="il-table-wrap"><div class="il-empty"><strong>${__("Loading ledger…")}</strong></div></div>
				</section>
			</div>`);
	}

	make_filters() {
		const today = frappe.datetime.get_today();
		const defs = [
			{ fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company", reqd: 1, default: frappe.defaults.get_user_default("Company") },
			{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", reqd: 1, default: frappe.datetime.add_months(today, -1) },
			{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", reqd: 1, default: today },
			{ fieldname: "item_code", label: __("Item"), fieldtype: "Link", options: "Item" },
			{ fieldname: "item_group", label: __("Item Group"), fieldtype: "Link", options: "Item Group" },
			{ fieldname: "tag_no", label: __("Tag No"), fieldtype: "Data" },
			{ fieldname: "batch_no", label: __("Batch No"), fieldtype: "Link", options: "Batch" },
			{ fieldname: "warehouse", label: __("Warehouse"), fieldtype: "Link", options: "Warehouse" },
			{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
			{ fieldname: "scrap_item", label: __("Scrap Item"), fieldtype: "Link", options: "Item" },
			{ fieldname: "scrap_item_group", label: __("Scrap Item Group"), fieldtype: "Link", options: "Item Group" },
		];
		this.controls = {};
		for (const df of defs) {
			const parent = $(`<div class="il-filter-control"></div>`).appendTo(this.$main.find(".il-filter-grid"));
			const control = frappe.ui.form.make_control({ parent, df, render_input: true });
			control.refresh();
			if (df.default) control.set_value(df.default);
			this.controls[df.fieldname] = control;
		}
		const action = $(`<div class="il-filter-actions"><button class="btn btn-primary btn-sm il-apply">${__("Apply filters")}</button><button class="btn btn-default btn-sm il-clear">${__("Clear")}</button></div>`);
		this.$main.find(".il-filter-grid").append(action);
	}

	bind_events() {
		this.$main.on("click", ".il-apply", () => this.load());
		this.$main.on("click", ".il-refresh", () => this.load());
		this.$main.on("click", ".il-clear", () => {
			for (const [name, control] of Object.entries(this.controls)) control.set_value(["company", "from_date", "to_date"].includes(name) ? control.df.default || "" : "");
			this.load();
		});
		this.$main.on("click", ".il-export", () => this.export_csv());
		this.$main.on("click", ".il-tab", (event) => {
			this.active_view = $(event.currentTarget).data("view");
			this.$main.find(".il-tab").removeClass("active");
			$(event.currentTarget).addClass("active");
			this.render_data();
		});
		this.$main.on("click", ".il-parent-link", (event) => {
			event.preventDefault();
			this.show_child_tags($(event.currentTarget).data("parent-tag"));
		});
	}

	get_filters() {
		const filters = {};
		for (const [name, control] of Object.entries(this.controls)) {
			const value = control.get_value();
			if (value) filters[name] = value;
		}
		return filters;
	}

	load() {
		const filters = this.get_filters();
		if (!filters.company || !filters.from_date || !filters.to_date) {
			frappe.msgprint(__("Company, From Date and To Date are required."));
			return;
		}
		this.$main.find(".il-filter-status").text(__("Loading…"));
		this.$main.find(".il-table-wrap").html(`<div class="il-empty"><strong>${__("Loading ledger…")}</strong></div>`);
		frappe.call({
			method: "ss_coil.ss_coil.page.item_ledger.item_ledger.get_data",
			args: { filters },
			freeze: false,
			callback: (r) => {
				if (!r.message) return;
				this.columns = (r.message.columns || []).filter((column) => column.fieldname !== "store_coil_no");
				this.rows = r.message.data || [];
				this.render_data();
			},
			always: () => this.$main.find(".il-filter-status").text(__("Updated") + " · " + frappe.datetime.now_time()),
		});
	}

	render_data() {
		const total_in = this.rows.reduce((sum, row) => sum + flt(row.in_qty), 0);
		const total_out = this.rows.reduce((sum, row) => sum + flt(row.out_qty), 0);
		const last = this.rows[this.rows.length - 1];
		this.$main.find('[data-kpi="entries"]').text(format_number(this.rows.length));
		this.$main.find('[data-kpi="in"]').text(format_number(total_in, null, 3) + " kg");
		this.$main.find('[data-kpi="out"]').text(format_number(total_out, null, 3) + " kg");
		this.$main.find('[data-kpi="balance"]').text(format_number(last ? flt(last.balance) : 0, null, 3) + " kg");
		if (!this.rows.length) {
			this.$main.find(".il-table-wrap").html(`<div class="il-empty"><strong>${__("No movements found")}</strong>${__("Adjust the filters and try again.")}</div>`);
			return;
		}
		const is_summary = this.active_view === "summary";
		const columns = is_summary ? this.get_summary_columns() : this.columns;
		const rows = is_summary ? this.get_parent_summaries() : this.rows;
		this.$main.find(".il-table-head .il-section-title").text(is_summary ? __("Parent Tag Summary") : __("Movement history"));
		this.$main.find(".il-table-subtitle").text(is_summary
			? __("One row per parent tag · Received weight from Stock Entry · Outbound weight from Delivery Note / Invoice")
			: __("Sorted by posting date and time · Scroll horizontally to see all ledger details"));
		const header = columns.map((col) => `<th>${frappe.utils.escape_html(__(col.label || col.fieldname))}</th>`).join("");
		const body = rows.map((row) => `<tr>${columns.map((col) => this.render_cell(col, row)).join("")}</tr>`).join("");
		this.$main.find(".il-table-wrap").html(`<table><thead><tr>${header}</tr></thead><tbody>${body}</tbody></table>`);
	}

	get_summary_columns() {
		return [
			{ label: __("Parent Tag"), fieldname: "tag_no", fieldtype: "Data" },
			{ label: __("Child Tags"), fieldname: "child_tag_count", fieldtype: "Int" },
			{ label: __("Specification"), fieldname: "specification", fieldtype: "Data" },
			{ label: __("Thickness / MM"), fieldname: "thickness", fieldtype: "Float", precision: 3 },
			{ label: __("Width / MM"), fieldname: "width", fieldtype: "Float", precision: 3 },
			{ label: __("Mill Tag Weight"), fieldname: "mill_tag_weight", fieldtype: "Float", precision: 3 },
			{ label: __("Received via Stock Entry"), fieldname: "stock_entry_received", fieldtype: "Float", precision: 3 },
			{ label: __("Out via Delivery / Invoice"), fieldname: "delivered_weight", fieldtype: "Float", precision: 3 },
			{ label: __("Scrap KGs"), fieldname: "scrap_kgs", fieldtype: "Float", precision: 3 },
			{ label: __("Finish Good"), fieldname: "finish_good", fieldtype: "Float", precision: 3 },
			{ label: __("Balance"), fieldname: "balance", fieldtype: "Float", precision: 3 },
			{ label: __("Last Movement"), fieldname: "last_movement", fieldtype: "Datetime" },
			{ label: __("Customer"), fieldname: "customer", fieldtype: "Data" },
			{ label: __("For Customer"), fieldname: "for_customer", fieldtype: "Data" },
		];
	}

	get_parent_summaries() {
		const summaries = new Map();
		for (const row of this.rows) {
			const tag = row.tag_no || row.child_tag_no;
			if (!tag) continue;
			if (!summaries.has(tag)) {
				summaries.set(tag, {
					tag_no: tag, children: new Map(), specification: row.specification,
					thickness: row.thickness, width: row.width, mill_tag_weight: row.mill_tag_weight,
					stock_entry_received: 0, delivered_weight: 0, scrap_kgs: 0,
					finish_good: 0, balance: 0, last_movement: row.receiving_datetime,
					customer: row.customer, for_customer: row.for_customer,
				});
			}
			const summary = summaries.get(tag);
			if (row.child_tag_no) {
				if (!summary.children.has(row.child_tag_no)) {
					summary.children.set(row.child_tag_no, {
						tag_no: row.child_tag_no, specification: row.specification,
						received_weight: 0, delivered_weight: 0, scrap_kgs: 0, finish_good: 0,
						last_movement: row.receiving_datetime,
					});
				}
				const child = summary.children.get(row.child_tag_no);
				child.received_weight += row.voucher_type === "Stock Entry" ? flt(row.received_weight) : 0;
				child.delivered_weight += ["Delivery Note", "Sales Invoice"].includes(row.voucher_type) ? flt(row.out_qty) : 0;
				child.scrap_kgs += flt(row.scrap_kgs);
				child.finish_good += flt(row.finish_good);
				child.last_movement = row.receiving_datetime || child.last_movement;
			}
			summary.stock_entry_received += row.voucher_type === "Stock Entry" ? flt(row.received_weight) : 0;
			summary.delivered_weight += ["Delivery Note", "Sales Invoice"].includes(row.voucher_type) ? flt(row.out_qty) : 0;
			summary.scrap_kgs += flt(row.scrap_kgs);
			summary.finish_good += flt(row.finish_good);
			summary.balance = flt(row.balance);
			summary.last_movement = row.receiving_datetime || summary.last_movement;
		}
		return Array.from(summaries.values()).map((row) => ({ ...row, child_tag_count: row.children.size }));
	}

	render_cell(col, row) {
		const value = row[col.fieldname];
		let content = "";
		let cls = "";
		if (value !== null && value !== undefined && value !== "") {
			if (["Float", "Currency", "Int"].includes(col.fieldtype)) content = format_number(flt(value), null, col.precision || 3);
			else if (col.fieldtype === "Datetime") content = frappe.datetime.str_to_user(value);
			else content = frappe.utils.escape_html(String(value));
		}
		if (col.fieldname === "tag_no") cls = "il-tag";
		if (col.fieldname === "child_tag_no") cls = "il-child-tag";
		if (col.fieldname === "in_qty" && flt(value) > 0) cls = "il-in";
		if (col.fieldname === "out_qty" && flt(value) > 0) cls = "il-out";
		if (col.fieldname === "voucher_no" && value) {
			const href = `/app/${frappe.router.slug(row.voucher_type)}/${encodeURIComponent(value)}`;
			content = `<a class="il-voucher" href="${href}">${frappe.utils.escape_html(String(value))}</a>`;
		}
		if (col.fieldname === "tag_no" && this.active_view === "summary" && value) {
			content = `<a href="#" class="il-parent-link" data-parent-tag="${frappe.utils.escape_html(String(value))}">${frappe.utils.escape_html(String(value))}</a>`;
		}
		return `<td class="${cls}">${content}</td>`;
	}

	show_child_tags(parent_tag) {
		const parent = this.get_parent_summaries().find((row) => row.tag_no === parent_tag);
		const children = parent ? Array.from(parent.children.values()) : [];
		const fields = [
			{ label: __("Child Tag No."), fieldname: "tag_no", type: "text" },
			{ label: __("Specification"), fieldname: "specification", type: "text" },
			{ label: __("Received via Stock Entry"), fieldname: "received_weight", type: "number" },
			{ label: __("Out via Delivery / Invoice"), fieldname: "delivered_weight", type: "number" },
			{ label: __("Scrap KGs"), fieldname: "scrap_kgs", type: "number" },
			{ label: __("Finish Good"), fieldname: "finish_good", type: "number" },
			{ label: __("Last Movement"), fieldname: "last_movement", type: "datetime" },
		];
		const table = children.length
			? `<div style="overflow:auto;max-height:60vh"><table class="table table-bordered table-hover" style="min-width:1000px;margin:0"><thead><tr>${fields.map((field) => `<th style="position:sticky;top:0;background:#f7f9fb;white-space:nowrap">${frappe.utils.escape_html(field.label)}</th>`).join("")}</tr></thead><tbody>${children.map((child) => `<tr>${fields.map((field) => {
				const value = child[field.fieldname];
				if (field.type === "number") return `<td style="text-align:right">${format_number(flt(value), null, 3)}</td>`;
				if (field.type === "datetime") return `<td>${value ? frappe.utils.escape_html(frappe.datetime.str_to_user(value)) : ""}</td>`;
				return `<td>${value ? frappe.utils.escape_html(String(value)) : ""}</td>`;
			}).join("")}</tr>`).join("")}</tbody></table></div>`
			: `<div class="text-muted" style="padding:28px 10px;text-align:center">${__("No child tags found for this parent tag.")}</div>`;
		const dialog = new frappe.ui.Dialog({
			title: __("Child Tags · {0}", [parent_tag]),
			size: "extra-large",
			fields: [{ fieldtype: "HTML", fieldname: "child_table" }],
		});
		dialog.fields_dict.child_table.$wrapper.html(table);
		dialog.show();
	}

	export_csv() {
		if (!this.rows.length) return;
		const columns = this.active_view === "summary" ? this.get_summary_columns() : this.columns;
		const rows = this.active_view === "summary" ? this.get_parent_summaries() : this.rows;
		const quote = (value) => `"${String(value == null ? "" : value).replace(/"/g, '""')}"`;
		const lines = [columns.map((col) => quote(col.label)).join(",")];
		for (const row of rows) lines.push(columns.map((col) => quote(row[col.fieldname])).join(","));
		const blob = new Blob(["\ufeff" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
		const url = URL.createObjectURL(blob);
		const link = document.createElement("a");
		link.href = url;
		link.download = `item-${this.active_view === "summary" ? "parent-tag-summary" : "ledger"}-${frappe.datetime.get_today()}.csv`;
		link.click();
		URL.revokeObjectURL(url);
	}
}
