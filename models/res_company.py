"""Per-company records the stock server actions use, chosen in Settings.

They used to be found by name. Defined here because BugFix-Stock is the lowest module in
the chain that reads them (BugFix-Stock <- BugFix-Sales <- BugFix-Accounting <-
BugFix-Purchase <- Jinasena_Back_Date_Entries).
"""

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    vendor_despatch_journal_id = fields.Many2one(
        "account.journal",
        help="Journal of the vendor despatch and custom clearance entries made from "
        "consignments.",
    )
    material_request_location_id = fields.Many2one(
        "stock.location",
        string="Material Request Issue Location",
        domain="[('usage', '=', 'inventory')]",
        help="Destination of the transfers created from material requests.",
    )
    repair_return_picking_type_ids = fields.Many2many(
        "stock.picking.type",
        "res_company_repair_return_picking_type_rel",
        "company_id",
        "picking_type_id",
        string="Repair Return Operation Types",
        domain="[('code', '=', 'incoming')]",
        help="Incoming operation types used for repair returns; the one whose "
        "destination is the ticket's return receipt location is taken.",
    )
