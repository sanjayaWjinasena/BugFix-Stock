from odoo import api, fields, models

# NOTE (v0.0.118): the Many2one(s) payment_method / structure_name
# were MOVED to BugFix-Purchase v0.1.0.178.
# Their comodel is owned by a DOWNSTREAM module; declared here they were
# `_unknown` for the whole upgrade-mode registry build (see BugFix-Purchase
# models/upstream_link_fields.py). Do NOT re-add them here.


class XConsignmentLine(models.Model):
    """Studio-ported custom model consignment_line."""

    _name = "consignment_line"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Consignment Line"

    active = fields.Boolean()
    currency_id = fields.Many2one("res.currency", readonly=True)
    name = fields.Char()
    allocate_amount = fields.Float(
        compute="_compute_allocate_amount", store=True, readonly=True
    )
    amount = fields.Float(  # was Monetary (no currency_field)
        compute="_compute_amount", store=True, readonly=True
    )
    boolean_field_Gbd5Y = fields.Boolean(string="Valid Duty")
    accounting_company_id = fields.Many2one("res.company", string="Company")
    concessional_rate = fields.Boolean()
    consignment_header_id = fields.Many2one(
        "consignment_header", string="Consignment No", ondelete="restrict"
    )
    cost_allocation_method = fields.Selection(
        related="consignment_header_id.cost_allocation_method",
        store=True,
        readonly=True,
    )
    delivery_remainder = fields.Float(readonly=True)
    description = fields.Char(readonly=True, store=False)
    exchange_rate = fields.Float()
    header_charges_allocated = fields.Boolean(
        related="consignment_header_id.header_charges_allocated",
        store=True,
        readonly=True,
    )
    indent_no = fields.Char(readonly=True)
    invoice_qty = fields.Float(string="Invoice Qty.")
    many2many_field_ZvmKu = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_many2many_field_zvmku_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_tax_ex_cd_ids",
    )
    order_remainder = fields.Float(
        string="Consignment Remainder",
        compute="_compute_order_remainder",
        store=True,
        readonly=True,
    )
    original_delivery_remainder = fields.Float()
    product_id = fields.Many2one("product.product")
    accounting_purchase_id = fields.Many2one("purchase.order", string="Purchase Order")
    purchase_line_id = fields.Many2one("purchase.order.line", string="Purchase Line Id")
    received_qty = fields.Float(string="Received Qty.", readonly=True)
    sequence = fields.Integer()
    # Clear-DB: related to the header (its selection, not a list of its own).
    status = fields.Selection(
        related="consignment_header_id.status", store=True, readonly=True
    )
    stock_move_id = fields.Many2one("stock.move", string="Stock Move Id")
    tariff_code = fields.Many2one("tariffmaster", readonly=True, store=False)
    test1 = fields.Char(
        related="consignment_header_id.description", store=True, readonly=True
    )
    test2 = fields.Many2one(
        "consignment_header",
        related="consignment_header_id",
        store=True,
        readonly=True,
    )
    tot_charge = fields.Float()
    tot_charge_cd = fields.Float()
    tot_charge_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_charge_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_charge_cd_ids",
    )
    tot_charge_ex = fields.Float()
    tot_charge_ex_cd = fields.Float()
    tot_charge_ex_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_charge_ex_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_charge_ex_cd_ids",
    )
    tot_charge_ex_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_charge_ex_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_charge_ex_ids",
    )
    tot_charge_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_charge_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_charge_ids",
    )
    tot_duty = fields.Float()
    tot_duty_cd = fields.Float()
    tot_duty_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_duty_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_duty_cd_ids",
    )
    tot_duty_ex = fields.Float()
    tot_duty_ex_cd = fields.Float()
    tot_duty_ex_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_duty_ex_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_duty_ex_cd_ids",
    )
    tot_duty_ex_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_duty_ex_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_duty_ex_ids",
    )
    tot_duty_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_duty_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_duty_ids",
    )
    tot_tax = fields.Float()
    tot_tax_cd = fields.Float()
    tot_tax_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_tax_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_tax_cd_ids",
    )
    tot_tax_ex = fields.Float()
    tot_tax_ex_cd = fields.Float()
    tot_tax_ex_cd_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_tax_ex_cd_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_tax_ex_cd_ids",
    )
    tot_tax_ex_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_tax_ex_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_tax_ex_ids",
    )
    tot_tax_ids = fields.Many2many(
        "misc_charge_codes",
        "consignment_line_tot_tax_ids_rel",
        "consignment_line_id",
        "misc_charge_codes_id",
        string="tot_tax_ids",
    )
    unit_price = fields.Float()
    valid_charge = fields.Boolean()
    valid_charge_cd = fields.Boolean()
    valid_charge_ex = fields.Boolean()
    valid_charge_ex_cd = fields.Boolean()
    valid_duty = fields.Boolean()
    valid_duty_cd = fields.Boolean()
    valid_duty_ex = fields.Boolean()
    valid_duty_ex_cd = fields.Boolean()
    valid_tax = fields.Boolean()
    valid_tax_cd = fields.Boolean()
    valid_tax_ex = fields.Boolean()
    valid_tax_ex_cd = fields.Boolean()
    volume = fields.Float()
    warehouse = fields.Many2one("stock.warehouse", readonly=True)
    weight = fields.Float()

    # Ported from the Clear-DB Studio computes (same formulas and depends). Without
    # them Amount, the cost-allocation base and the remainder stayed 0 (bug sheet
    # Imports #30, 2/Dec: consignment line Amount not calculated).
    @api.depends("invoice_qty", "unit_price")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.invoice_qty * rec.unit_price

    @api.depends("invoice_qty", "unit_price", "volume", "weight", "exchange_rate")
    def _compute_allocate_amount(self):
        for rec in self:
            if not rec.exchange_rate:
                rec.allocate_amount = 0.0
            elif rec.cost_allocation_method == "by_weight":
                rec.allocate_amount = rec.invoice_qty * rec.weight
            elif rec.cost_allocation_method == "by_volume":
                rec.allocate_amount = rec.invoice_qty * rec.volume
            else:  # by_current_cost_price and every other method
                rec.allocate_amount = (
                    rec.invoice_qty * rec.unit_price * rec.exchange_rate
                )

    # PO quantity minus what all consignments of that PO line already invoice
    # (only while the PO line is not fully received, as in Studio).
    @api.depends("invoice_qty", "received_qty", "purchase_line_id")
    def _compute_order_remainder(self):
        for rec in self:
            po_line = rec.purchase_line_id
            result = 0.0
            if po_line:
                consigned = 0.0
                if po_line.product_qty != po_line.qty_received:
                    consigned = sum(
                        self.search([("purchase_line_id", "=", po_line.id)]).mapped(
                            "invoice_qty"
                        )
                    )
                result = po_line.product_qty - consigned
            rec.order_remainder = result


class XConsignmentLineGap(models.Model):
    _inherit = "consignment_line"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name

    active = fields.Boolean()
    currency_id = fields.Many2one(comodel_name="res.currency", readonly=True)
    name = fields.Char()
