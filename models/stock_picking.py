from odoo import _, api, fields, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    analytic_account = fields.Many2one(
        "account.analytic.account", string="Analytic Account", readonly=True
    )
    budget_created = fields.Boolean(readonly=True)
    cancelled = fields.Boolean(readonly=True)
    cash_full_payment_made = fields.Boolean(readonly=True, store=False)
    # Bug sheet Imports row 43: a backorder receipt is the next shipment, so it does
    # not take over the consignment of the shipment received before (it gets its
    # own consignment: Copy PO Lines offers the balance). The Studio automation
    # "IMP - Update Consignment - Partial GRN" cleared these on create; it was
    # inactive, so backorders were received under the first consignment.
    consignment_no = fields.Many2one("consignment_header", copy=False)
    created_from_help_ticket = fields.Many2one(
        "helpdesk.ticket", string="Created from Help Ticket"
    )
    created_from_material_request_no = fields.Many2one(
        "material_request", string="Created from Material Request No"
    )
    # Bug sheet Imports row 28: related to the consignment (stored, readonly) as on
    # Clear-DB/KG; the port had dropped related=, so receipts never showed the
    # consignment's Custom Clearance No.
    custom_clearance_no = fields.Char(
        string="Custom Clearance No",
        related="consignment_no.custom_clearance_no",
        store=True,
        readonly=True,
    )
    factory_repair = fields.Boolean()
    fsm_task_done = fields.Boolean(string="FSM Task Done", readonly=True, store=False)
    fully_paid_so = fields.Boolean(string="Fully Paid SO", readonly=True, store=False)
    gl_account_status = fields.Selection(
        [("Pending", "Pending"), ("Updated", "Updated")], string="G/L Account Status"
    )
    helpdesk_ticket_id = fields.Many2one("helpdesk.ticket", string="Helpdesk Ticket Id")
    journal_type = fields.Many2one("journal_types")
    maintenance_request_ = fields.Many2one(
        "maintenance.request", string="Maintenance Request #"
    )
    # Clear-DB: related to the operation type (stored, readonly). The port had dropped
    # related=, so the Movement Journal flags stayed False and the Journal Type field
    # never showed on Movement Journal transfers.
    mj_in = fields.Boolean(
        string="MJ IN",
        related="picking_type_id.mj_in",
        store=True,
        readonly=True,
    )
    mj_out = fields.Boolean(
        string="MJ OUT",
        related="picking_type_id.mj_out",
        store=True,
        readonly=True,
    )
    movement_journal = fields.Boolean(
        string="Movement Journal",
        related="picking_type_id.movement_journal",
        store=True,
        readonly=True,
    )
    need_approval = fields.Boolean(readonly=True, store=False)
    offset_account_updated = fields.Boolean()
    picking_count = fields.Boolean()
    pr_type = fields.Selection(
        [("Local", "Local"), ("Import", "Import")], string="PR Type", readonly=True
    )
    quotation_type = fields.Selection(
        [("Sales", "Sales"), ("Project", "Project"), ("Repair", "Repair")],
        string="Quotation Type",
        readonly=True,
    )
    quotation_type_2 = fields.Selection(
        [("Sales", "Sales"), ("Project", "Project"), ("Repair", "Repair")],
        string="Quotation Type-2",
        readonly=True,
    )
    received_at_centre = fields.Boolean(string="Received at Centre")
    related_field_zZDiA = fields.Selection(
        [("Sales", "Sales"), ("Project", "Project"), ("Repair", "Repair")],
        string="New Related Field",
        readonly=True,
    )
    repair_payment_made = fields.Boolean(readonly=True, store=False)
    repair_return_location = fields.Boolean(readonly=True)
    return_receipt_location = fields.Many2one("stock.location", readonly=True)
    return_sequence = fields.Many2one("ir.sequence", readonly=True)
    sales_order = fields.Many2one("sale.order", string="Sales Order")
    sequence_code = fields.Char(
        string="Sequence Code",
        related="picking_type_id.sequence_code",
        store=True,
        readonly=True,
    )
    supplier_invoice_number = fields.Char()
    supplier_invoice_number_1 = fields.Char(
        string="Supplier Invoice Number", readonly=True
    )
    task_status = fields.Boolean(readonly=True, store=False)
    ticket_sales_order = fields.Many2one(
        "sale.order", string="Ticket Sales Order", readonly=True, store=False
    )
    transfer_approval = fields.Boolean()
    transfer_approved = fields.Boolean()
    transfer_rejected = fields.Boolean()
    transfer_request_sent = fields.Boolean()
    ttt = fields.Boolean(string="TTT")
    type_of_operation = fields.Selection(
        string="Type of Operation",
        readonly=True,
        related="picking_type_id.code",
        store=True,
    )
    update_consignment = fields.Boolean(copy=False)
    user_location_validation = fields.Boolean(readonly=True, store=False)
    user_location_validation_2 = fields.Boolean()
    valid_factory_repair = fields.Boolean(readonly=True, store=False)
    valid_transfer_lines = fields.Boolean(readonly=True, store=False)
    validation = fields.Char()
    xxx = fields.Boolean(string="XXX")
    # Smart button counts; computed in BugFix-Accounting, which defines the
    # account.move link fields and loads after this module.
    create_from_transfer_1__account_move_count = fields.Integer(
        string="Create From Transfer count", store=False
    )
    created_from_transfer__account_move_count = fields.Integer(
        string="Created From Transfer count", store=False
    )

    def _get_view(self, view_id=None, view_type="form", **options):
        # Bug sheet Inventory row 9 (26/Oct): "Type of Operation" comes from the
        # operation type and must not be changed on a transfer. Both fields that show it
        # (picking_type_code and type_of_operation, related to picking_type_id.code)
        # were editable on the form, and saving a change would rewrite the operation
        # type itself.
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == "form":
            for fld in arch.xpath(
                "//field[@name='picking_type_code' or @name='type_of_operation']"
            ):
                fld.set("readonly", "1")
        return arch, view

    # ------------------------------------------------------------------ consignment
    # Bug sheet Imports row 40: a receipt of an import PO is received per consignment.
    # Choosing the Consignment No sets each line's quantity to the consignment's Invoice
    # Qty.; lines that are not in the consignment are set to 0 so they go to a
    # backorder. Before, only the Update Consignment button did this (and left the other
    # lines as they were), and Validate did not require it.

    def _jin_consignment_lines_by_move(self):
        """{move: its consignment line (empty when the move is not in the
        consignment)} for the open moves, matched as the Update Consignment button
        matches them: same purchase order line and product, Invoice Qty. not above the
        demand."""
        self.ensure_one()
        lines = self.env["consignment_line"]
        result = {}
        if not self.consignment_no:
            return result
        for move in self.move_ids_without_package:
            if move.state in ("done", "cancel"):
                continue
            line = lines
            if move.purchase_line_id:
                line = lines.search(
                    [
                        ("consignment_header_id", "=", self.consignment_no.id),
                        ("accounting_purchase_id", "=", self.purchase_id.id),
                        ("product_id", "=", move.product_id.id),
                        ("invoice_qty", "<=", move.product_uom_qty),
                        ("purchase_line_id", "=", move.purchase_line_id.id),
                        # Bug sheet Imports row 44: a consignment line already
                        # received (by a done receipt) is not received again
                        "|",
                        ("stock_move_id", "=", False),
                        ("stock_move_id.state", "not in", ("done", "cancel")),
                    ],
                    limit=1,
                )
            result[move] = line
        return result

    def _jin_apply_consignment_quantities(self):
        """Quantity = the consignment line's Invoice Qty. (picked); 0 and not picked
        for moves without a consignment line. Returns {move: consignment line}."""
        self.ensure_one()
        matched = self._jin_consignment_lines_by_move()
        for move, line in matched.items():
            if line:
                vals = {"quantity": line.invoice_qty, "picked": True}
            else:
                vals = {"quantity": 0.0, "picked": False}
            if isinstance(move.id, models.NewId):
                move.update(vals)  # form onchange: saved with the receipt
            else:
                move.write(vals)
        return matched

    @api.onchange("consignment_no")
    def _onchange_consignment_no_quantities(self):
        for picking in self:
            if picking.pr_type != "Import" or picking.state in ("done", "cancel"):
                continue
            matched = picking._jin_apply_consignment_quantities()
            if picking.consignment_no and matched and not any(matched.values()):
                # Bug sheet Imports row 40: a consignment of another purchase order (or
                # with other products / larger quantities) matches no line; say so
                # instead of silently setting every line to 0.
                return {
                    "warning": {
                        "title": _("Consignment does not match this receipt"),
                        "message": _(
                            "Consignment %(consignment)s has no line for purchase "
                            "order %(order)s with these products (Invoice Qty. not "
                            "above the demand), so every line was set to 0. Choose "
                            "this purchase order's consignment.",
                            consignment=picking.consignment_no.display_name,
                            order=picking.purchase_id.display_name or "-",
                        ),
                    }
                }

    def _jin_needs_consignment_update(self):
        """An import receipt not updated with its consignment (also one with no
        Consignment No yet, e.g. the backorder of a partly received import)."""
        self.ensure_one()
        return (
            self.pr_type == "Import"
            and self.picking_type_code == "incoming"
            and not self.update_consignment
            and not self.return_id
        )

    def button_validate(self):
        pending = self.filtered(lambda p: p._jin_needs_consignment_update())
        no_consignment = pending.filtered(lambda p: not p.consignment_no)
        if no_consignment:
            raise UserError(
                _(
                    "%(receipts)s: select the Consignment No of this shipment, press "
                    "Update Consignment, then Validate. For the balance of a partly "
                    "received purchase order, create a new consignment and add the "
                    "balance with Copy PO Lines.",
                    receipts=", ".join(no_consignment.mapped("name")),
                )
            )
        if pending:
            raise UserError(
                _(
                    "%(receipts)s: press Update Consignment, then Validate. An import "
                    "receipt with a Consignment No receives the quantities of "
                    "consignment %(consignments)s (its Invoice Qty.), and Update "
                    "Consignment has not been pressed yet.",
                    receipts=", ".join(pending.mapped("name")),
                    consignments=", ".join(pending.consignment_no.mapped("name")),
                )
            )
        return super().button_validate()

    def _action_done(self):
        res = super()._action_done()
        for picking in self.filtered(
            lambda p: p.state == "done" and p.movement_journal
        ):
            picking._apply_movement_journal_offset_account()
        return res

    def _apply_movement_journal_offset_account(self):
        """Post the valuation of a Movement IN/OUT to the offset account of the Journal
        Type (replaces the interim Received / Delivered account line)."""
        self.ensure_one()
        offset = self.journal_type.offset_account
        if not offset or not (self.mj_in or self.mj_out):
            return
        for move in self.move_ids:
            categ = move.product_id.categ_id
            interim = (
                categ.property_stock_account_output_categ_id
                if self.mj_out
                else categ.property_stock_account_input_categ_id
            )
            if not interim or interim == offset:
                continue
            account_moves = move.stock_valuation_layer_ids.account_move_id
            lines = account_moves.line_ids.filtered(lambda l: l.account_id == interim)
            if lines:
                lines.write({"account_id": offset.id})
        self.write(
            {
                "offset_account_updated": True,
                "gl_account_status": "Updated",
            }
        )
