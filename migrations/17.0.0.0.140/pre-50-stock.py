"""17.0.0.0.140, before the module's columns are set up. Idempotent.

1. main 17.0.0.0.135 added stock.picking.type.jin_show_overview_menu; the field is
   show_overview_menu here (naming rule: plain names). Rename the column, the field
   record and its xmlid so the values users set on main are kept.
2. stock.location user m2m fields: earlier versions of this module declared the tables
   stock_location_x_studio_*_rel (columns stock_id / res_users_id). Fix-repair
   declares the same fields with stock_location_users_*_rel (location_id / user_id)
   and loads later, so those are the live tables. Rows of a leftover table are merged
   into the live table (or the table is renamed when the live one does not exist),
   then its bookkeeping is updated.

Why this folder also holds the rename scripts (pre-01 .. pre-30): main is at
17.0.0.0.135, so on a database upgraded from main the 17.0.0.0.134 / .135 folders do
not run. They are copied unchanged; each checks its marker and returns when another
module already did the work.
"""

import logging

_logger = logging.getLogger(__name__)

M2M = (
    (
        "stock_location_x_studio_many2many_field_7kpUe_rel",
        "stock_location_users_scope_7kpue_rel",
    ),
    (
        "stock_location_x_studio_users_internal_transfer_rel",
        "stock_location_users_internal_transfer_rel",
    ),
    (
        "stock_location_x_studio_users_stock_location_rel",
        "stock_location_users_stock_location_rel",
    ),
)


def _table_exists(cr, table):
    cr.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_name = %s",
        (table.lower(),),
    )
    return bool(cr.fetchone())


def _column_exists(cr, table, column):
    cr.execute(
        "SELECT 1 FROM information_schema.columns"
        " WHERE table_name = %s AND column_name = %s",
        (table, column),
    )
    return bool(cr.fetchone())


def _rename_overview_field(cr):
    old, new = "jin_show_overview_menu", "show_overview_menu"
    if _column_exists(cr, "stock_picking_type", old) and not _column_exists(
        cr, "stock_picking_type", new
    ):
        cr.execute(
            f'ALTER TABLE stock_picking_type RENAME COLUMN "{old}" TO "{new}"'
        )
        _logger.info("BugFix-Stock: stock_picking_type.%s renamed to %s", old, new)
    cr.execute(
        "SELECT 1 FROM ir_model_fields"
        " WHERE model = 'stock.picking.type' AND name = %s",
        (new,),
    )
    if not cr.fetchone():
        cr.execute(
            "UPDATE ir_model_fields SET name = %s"
            " WHERE model = 'stock.picking.type' AND name = %s",
            (new, old),
        )
    cr.execute(
        "UPDATE ir_model_data SET name = %s"
        " WHERE module = 'BugFix-Stock' AND name = %s"
        " AND NOT EXISTS (SELECT 1 FROM ir_model_data"
        " WHERE module = 'BugFix-Stock' AND name = %s)",
        (
            f"field_stock_picking_type__{new}",
            f"field_stock_picking_type__{old}",
            f"field_stock_picking_type__{new}",
        ),
    )


def _merge_m2m(cr):
    for old, new in M2M:
        if not _table_exists(cr, old):
            continue
        if _table_exists(cr, new):
            cr.execute(
                f'INSERT INTO "{new}" (location_id, user_id)'
                f' SELECT stock_id, res_users_id FROM "{old}" ON CONFLICT DO NOTHING'
            )
            _logger.info(
                "BugFix-Stock: %s rows merged from %s into %s", cr.rowcount, old, new
            )
            cr.execute(f'DROP TABLE "{old}"')
        else:
            cr.execute(f'ALTER TABLE "{old}" RENAME TO "{new}"')
            cr.execute(f'ALTER TABLE "{new}" RENAME COLUMN stock_id TO location_id')
            cr.execute(f'ALTER TABLE "{new}" RENAME COLUMN res_users_id TO user_id')
            _logger.info("BugFix-Stock: %s renamed to %s", old, new)
        cr.execute("DELETE FROM ir_model_relation WHERE name = %s", (old,))
        cr.execute(
            "UPDATE ir_model_fields SET relation_table = %s, column1 = 'location_id',"
            " column2 = 'user_id'"
            " WHERE model = 'stock.location' AND relation_table = %s",
            (new, old),
        )


def migrate(cr, version):
    if not version:
        return
    _rename_overview_field(cr)
    _merge_m2m(cr)
