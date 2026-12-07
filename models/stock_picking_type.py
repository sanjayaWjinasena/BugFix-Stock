from odoo import api, fields, models


class StockPickingType(models.Model):
    _inherit = "stock.picking.type"

    mj_in = fields.Boolean(string="MJ IN")
    mj_out = fields.Boolean(string="MJ OUT")
    movement_journal = fields.Boolean()

    # Inventory > Overview card: show the dropdown menu only on operation types where it
    # is wanted. Pre-filled from the type itself (internal transfers and Movement
    # Journal IN/OUT types) and editable per operation type, so no names or record ids
    # are hard-coded. (main 17.0.0.0.135 called it jin_show_overview_menu; renamed by
    # migrations/17.0.0.0.140.)
    show_overview_menu = fields.Boolean(
        string="Show menu on Overview card",
        compute="_compute_show_overview_menu",
        store=True,
        readonly=False,
        help="Show the dropdown menu on this operation type's card in "
        "Inventory > Overview.",
    )

    @api.depends("code", "mj_in", "mj_out", "movement_journal")
    def _compute_show_overview_menu(self):
        for picking_type in self:
            picking_type.show_overview_menu = (
                picking_type.code == "internal"
                or picking_type.movement_journal
                or picking_type.mj_in
                or picking_type.mj_out
            )
