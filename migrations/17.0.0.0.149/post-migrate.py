"""17.0.0.0.149: stock records chosen in Settings instead of found by name.

Fills the new company settings once, per company, with exactly what the old name lookups
found, so nothing changes for users after the upgrade:
- Vendor Despatch Journal: the journal named "Vendor Despatch" of that company;
- Material Request Issue Location: the inventory location "Virtual Locations/MJ" of that
  company or shared (the old search had no company filter);
- Repair Return Operation Types: incoming types named "Returns" for Jinasena (Pvt) Ltd.
  and "Receipts" for the other companies (the old code switched on company id 1).
A value that is already set is never changed. Every result is logged.
"""

import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def _pvt_ltd(env):
    return (
        env.ref(
            "seed_master_data_and_settings.company_jinasena_pvt_ltd",
            raise_if_not_found=False,
        )
        or env["res.company"].browse(1).exists()
    )


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {"active_test": False})
    pvt_ltd = _pvt_ltd(env)
    for company in env["res.company"].search([]):
        vals = {}
        if not company.vendor_despatch_journal_id:
            journal = env["account.journal"].search(
                [("name", "=", "Vendor Despatch"), ("company_id", "=", company.id)],
                limit=1,
            )
            if journal:
                vals["vendor_despatch_journal_id"] = journal.id
            _logger.info(
                "BugFix-Stock settings, %s: Vendor Despatch journal %s",
                company.name,
                journal.display_name or "NOT FOUND",
            )
        if not company.material_request_location_id:
            location = env["stock.location"].search(
                [
                    ("usage", "=", "inventory"),
                    ("complete_name", "=", "Virtual Locations/MJ"),
                    ("company_id", "in", [company.id, False]),
                ],
                order="company_id",
                limit=1,
            )
            if location:
                vals["material_request_location_id"] = location.id
            _logger.info(
                "BugFix-Stock settings, %s: material request location %s",
                company.name,
                location.complete_name or "NOT FOUND",
            )
        if not company.repair_return_picking_type_ids:
            name = "Returns" if company == pvt_ltd else "Receipts"
            types = env["stock.picking.type"].search(
                [
                    ("code", "=", "incoming"),
                    ("name", "=", name),
                    ("company_id", "=", company.id),
                ]
            )
            if types:
                vals["repair_return_picking_type_ids"] = [(6, 0, types.ids)]
            _logger.info(
                "BugFix-Stock settings, %s: repair return types (%s) %s found",
                company.name,
                name,
                len(types),
            )
        if vals:
            company.write(vals)
