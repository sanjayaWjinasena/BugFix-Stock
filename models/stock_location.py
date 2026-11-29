from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    color = fields.Integer()
    finished_good_location = fields.Boolean()
    # The three user m2m fields use the same tables / columns as Fix-repair's
    # declaration (models/stock_location.py there), which loads later and is what main /
    # ISO run on.
    many2many_field_7kpUe = fields.Many2many(
        "res.users",
        "stock_location_users_scope_7kpue_rel",
        "location_id",
        "user_id",
        string="Users (Cell Visibility)",
    )
    repair_factory_location = fields.Boolean()
    repair_return_location = fields.Boolean()
    return_receipt_location = fields.Many2one("stock.location")
    return_sequence = fields.Many2one("ir.sequence")
    temp_location = fields.Boolean()
    users_internal_transfer = fields.Many2many(
        "res.users",
        "stock_location_users_internal_transfer_rel",
        "location_id",
        "user_id",
        string="Users (Internal Transfer)",
    )
    users_stock_location = fields.Many2many(
        "res.users",
        "stock_location_users_stock_location_rel",
        "location_id",
        "user_id",
        string="Users (Stock Location)",
    )


class StockLocationGap(models.Model):
    _inherit = "stock.location"

    color = fields.Integer()
