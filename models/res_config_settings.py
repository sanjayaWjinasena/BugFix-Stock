from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    vendor_despatch_journal_id = fields.Many2one(
        related="company_id.vendor_despatch_journal_id", readonly=False
    )
    material_request_location_id = fields.Many2one(
        related="company_id.material_request_location_id", readonly=False
    )
    repair_return_picking_type_ids = fields.Many2many(
        related="company_id.repair_return_picking_type_ids", readonly=False
    )
