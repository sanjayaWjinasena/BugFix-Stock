from odoo import api, fields, models

# NOTE (v0.0.118): the Many2one(s) delivery_term / structure_name were
# MOVED to BugFix-Purchase v0.1.0.178.
# Their comodel is owned by a DOWNSTREAM module; declared here they were
# `_unknown` for the whole upgrade-mode registry build (see BugFix-Purchase
# models/upstream_link_fields.py). Do NOT re-add them here.


class XConsignmentHeader(models.Model):
    """Studio-ported custom model consignment_header."""

    _name = "consignment_header"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Consignment Header"

    active = fields.Boolean()
    color = fields.Integer()
    name = fields.Char(string="Invoice Reference")
    account_charge = fields.Many2one("account.account")
    account_duty = fields.Many2one("account.account")
    account_tax = fields.Many2one("account.account")
    allocate_header_charges = fields.Boolean()
    bill_of_lading = fields.Binary(string="Bill of Lading")
    bill_of_lading_filename = fields.Char(
        string="Filename for Bill of Lading"
    )
    cargo_arrival_notice = fields.Binary()
    cargo_arrival_notice_filename = fields.Char(
        string="Filename for Cargo Arrival Notice"
    )
    accounting_company_id = fields.Many2one("res.company", string="Company")
    con_validated = fields.Boolean(string="Con. Validated")
    confirm_invoice = fields.Boolean()
    consignment_line_ids = fields.One2many(
        "consignment_line",
        "consignment_header_id",
        string="Consignment Line Ids",
    )
    consolidated = fields.Boolean()
    consolidation_confirmed = fields.Boolean()
    container_no = fields.Char()
    cost_allocation_method = fields.Selection(
        [
            ("equal", "Equal"),
            ("by_quantity", "By Quantity"),
            ("by_current_cost_price", "By Current Cost"),
            ("by_weight", "By Weight"),
            ("by_volume", "By Volume"),
        ],
    )
    create_header_charges = fields.Boolean()
    accounting_currency_id = fields.Many2one("res.currency", string="Currency")
    custom_clearance = fields.Boolean()
    custom_clearance_exchange_rate = fields.Float()
    custom_clearance_no = fields.Char()
    custom_cleared_date = fields.Date()
    description = fields.Char()
    header_charges_allocated = fields.Boolean()
    accounting_invoice_date = fields.Date(string="Supplier's Invoice Date (Bill Date)")
    lines_copied = fields.Boolean()
    offset_account = fields.Many2one("account.account")
    packing_list = fields.Binary()
    packing_list_filename = fields.Char(
        string="Filename for Packing List"
    )
    sequence = fields.Integer()
    shipment_start_date = fields.Date()
    shipping_mode = fields.Selection(
        [("Air", "Air"), ("Sea", "Sea"), ("Road", "Road"), ("Courier", "Courier")],
    )
    status = fields.Selection(
        [
            ("Draft", "Draft"),
            ("Consignment", "Confirmed"),
            ("Consolidated", "Consolidated"),
            ("In Transit", "In Transit"),
            ("Under Custom Clearance", "Under Custom Clearance"),
            ("Done", "Done"),
            ("TP Invoice", "TP Invoice"),
        ],
    )
    status_bar = fields.Selection(
        [
            ("Draft", "Draft"),
            ("Consignment", "Confirmed"),
            ("Consolidated", "Consolidated"),
            ("In Transit", "In Transit"),
            ("Under Custom Clearance", "Under Custom Clearance"),
            ("Done", "Done"),
            ("TP Invoice", "TP Invoice"),
        ],
    )
    supplier_document = fields.Binary(string="Purchase Invoice")
    supplier_document_filename = fields.Char(
        string="Filename for Purchase Invoice"
    )
    supplier_id = fields.Many2one("res.partner", string="Vendor")
    supplier_invoice_number = fields.Char(
        string="Supplier's Invoice No (Bill Reference)"
    )
    total_allocate_amount = fields.Float(
        compute="_compute_total_allocate_amount", store=True, readonly=True
    )
    total_amount = fields.Float(
        compute="_compute_total_amount", store=True, readonly=True
    )
    total_amount_cost_allocation_method = fields.Float(
        compute="_compute_total_amount_cost_allocation_method",
        store=True,
        readonly=True,
    )
    vend_dispatch_status = fields.Text(string="Vend. Dispatch Status")
    vendor_dispatch = fields.Boolean()
    vendor_dispatch_exchange_rate = fields.Float()
    voucher_date = fields.Date(string="Vendor Dispatch Voucher Date")
    con_no__x_tp_invoice_header_count = fields.Integer(
        string="Created From Consignment No count",
        store=False,
        compute="_compute_smart_button_counts",
    )
    consignment_id__x_consignment_charge_h_count = fields.Integer(
        string="Consignment Id count",
        store=False,
        compute="_compute_smart_button_counts",
    )
    consignment_id__x_consignment_charge_l_count = fields.Integer(
        string="Consignment Id count",
        store=False,
        compute="_compute_smart_button_counts",
    )
    created_from_consignment_1__account_move_count = fields.Integer(
        string="Created From Consignment count",
        store=False,
        compute="_compute_smart_button_counts",
    )
    created_from_consignment__account_move_count = fields.Integer(
        string="Created From Consignment count",
        store=False,
        compute="_compute_smart_button_counts",
    )

    # Totals ported from the Clear-DB Studio computes (same depends): they stayed 0
    # because the port declared them as plain fields (bug sheet Imports #30).
    @api.depends(
        "consignment_line_ids",
        "consignment_line_ids.unit_price",
        "consignment_line_ids.volume",
        "consignment_line_ids.weight",
        "consignment_line_ids.allocate_amount",
        "consignment_line_ids.amount",
    )
    def _compute_total_allocate_amount(self):
        for rec in self:
            rec.total_allocate_amount = sum(
                rec.consignment_line_ids.mapped("allocate_amount")
            )

    @api.depends(
        "consignment_line_ids",
        "consignment_line_ids.unit_price",
        "consignment_line_ids.amount",
    )
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(rec.consignment_line_ids.mapped("amount"))

    @api.depends("consignment_line_ids", "cost_allocation_method")
    def _compute_total_amount_cost_allocation_method(self):
        for rec in self:
            if rec.cost_allocation_method == "by_weight":
                basis = "weight"
            elif rec.cost_allocation_method == "by_volume":
                basis = "volume"
            else:
                basis = "amount"
            rec.total_amount_cost_allocation_method = sum(
                rec.consignment_line_ids.mapped(basis)
            )

    # Smart-button counts ported from the Clear-DB Studio computes (a read_group on the
    # linked model). Without them every count was 0 and the Vendor Despatch / Header
    # Charges / Line Charges / Custom Clearance buttons stayed hidden (bug sheet
    # Imports #33). account.move.created_from_consignment(_1) and tp_invoice_header
    # come from BugFix-Accounting, which this module does not depend on: they are
    # counted only when present.
    _smart_button_counts = (
        ("con_no__x_tp_invoice_header_count", "tp_invoice_header", "con_no"),
        (
            "consignment_id__x_consignment_charge_h_count",
            "consignment_charge_h",
            "consignment_id",
        ),
        (
            "consignment_id__x_consignment_charge_l_count",
            "consignment_charge_l",
            "consignment_id",
        ),
        (
            "created_from_consignment_1__account_move_count",
            "account.move",
            "created_from_consignment_1",
        ),
        (
            "created_from_consignment__account_move_count",
            "account.move",
            "created_from_consignment",
        ),
    )

    def _compute_smart_button_counts(self):
        for count_field, model, link in self._smart_button_counts:
            counts = {}
            if self.ids and model in self.env and link in self.env[model]._fields:
                groups = self.env[model]._read_group(
                    [(link, "in", self.ids)], [link], ["__count"]
                )
                counts = {record.id: count for record, count in groups}
            for rec in self:
                rec[count_field] = counts.get(rec.id, 0)


class XConsignmentHeaderGap(models.Model):
    _inherit = "consignment_header"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name

    active = fields.Boolean()
    color = fields.Integer()
    name = fields.Char(string="Invoice Reference")
