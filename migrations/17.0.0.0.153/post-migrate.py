"""17.0.0.0.153 (bug sheet Imports rows 43-45): open backorders of import receipts
that were created with the previous shipment's Consignment No and Update
Consignment ticked (copied before 17.0.0.0.152) are set back to blank and not
updated, so the receiver selects this shipment's consignment. Each one gets a note."""

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    pickings = env["stock.picking"].search(
        [
            ("picking_type_code", "=", "incoming"),
            ("pr_type", "=", "Import"),
            ("state", "not in", ("done", "cancel")),
            ("backorder_id", "!=", False),
            ("consignment_no", "!=", False),
        ]
    )
    copied = pickings.filtered(
        lambda p: (
            p.consignment_no == p.backorder_id.consignment_no
            and p.backorder_id.state == "done"
        )
    )
    for picking in copied:
        old = picking.consignment_no.display_name
        picking.write({"consignment_no": False, "update_consignment": False})
        picking.message_post(
            body=(
                f"Consignment No {old} cleared: it was copied from {picking.backorder_id.name}, whose goods of that "
                "consignment are already received. Select this shipment's "
                "consignment, press Update Consignment, then Validate."
            )
        )
