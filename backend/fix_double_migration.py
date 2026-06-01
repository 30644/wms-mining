"""
Undo double timezone migration: subtract 8h from all double-migrated tables.
After this, data will be at correct local time (UTC+8).
Then insert migration marker.
"""
import sqlite3
import os

DB = r"D:\矿山智能仓储\warehouse-management-system\backend\warehouse.db"

# Backup
os.system(f'copy "{DB}" "{DB}.bak" >nul 2>&1')
print("Backup created")

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Same tables/columns as the migration (affected by double-migration)
tz_tables = {
    'scan_inbound_sessions': ['created_at', 'updated_at'],
    'inbound_orders': ['created_at', 'updated_at', 'procurement_reviewed_at',
                       'technical_reviewed_at', 'nc_sync_time', 'arrival_confirmed_at',
                       'inbound_reviewed_at', 'expected_arrival_date'],
    'outbound_order_items': ['created_at'],
    'inventory_transfers': ['created_at', 'nc_sync_time'],
    'transfer_orders': ['created_at', 'updated_at', 'nc_sync_time'],
    'transfer_order_items': ['created_at'],
    'scrap_orders': ['created_at', 'updated_at', 'nc_sync_time'],
    'scrap_order_items': ['created_at'],
    'return_orders': ['created_at', 'updated_at', 'nc_sync_time'],
    'return_order_items': ['created_at'],
    'inventory_check_orders': ['reviewed_at', 'created_at', 'updated_at'],
    'inventory_check_items': ['adjusted_at', 'created_at', 'updated_at'],
    'inventory_checks': ['created_at', 'updated_at'],
    'inventory': ['updated_at'],
    'inventory_ledger': ['created_at'],
    'inventory_snapshots': ['created_at'],
    'inventory_alerts': ['handled_at', 'created_at', 'updated_at'],
    'inventory_alert_configs': ['created_at', 'updated_at'],
    'locations': ['created_at', 'updated_at'],
    'warehouses': ['created_at', 'updated_at'],
    'shelves': ['created_at', 'updated_at'],
    'departments': ['created_at', 'updated_at'],
    'materials': ['created_at', 'updated_at'],
    'material_categories': ['created_at', 'updated_at'],
    'material_aliases': ['created_at'],
    'suppliers': ['created_at', 'updated_at'],
    'supplier_evaluations': ['created_at'],
    'users': ['last_login_at', 'created_at', 'updated_at'],
    'role_definitions': ['created_at'],
    'role_permissions': ['created_at'],
    'operation_logs': ['created_at'],
    'notifications': ['created_at'],
    'nc_sync_records': ['synced_at', 'created_at', 'updated_at'],
    'nc_configs': ['updated_at'],
    'repair_kits': ['created_at', 'updated_at'],
    'equipments': ['created_at', 'updated_at'],
    'equipment_spare_parts': ['created_at'],
    'procurement_requests': ['leader_reviewed_at', 'created_at', 'updated_at'],
}

total = 0
for table, cols in tz_tables.items():
    for col in cols:
        try:
            # Subtract 8 hours to undo the second (double) migration
            cur.execute(f'UPDATE "{table}" SET "{col}" = datetime("{col}", "-8 hours") WHERE "{col}" IS NOT NULL')
            total += cur.rowcount
        except Exception as e:
            print(f"  Skip {table}.{col}: {e}")

conn.commit()

# Insert migration marker
cur.execute("CREATE TABLE IF NOT EXISTS _migrations (name TEXT PRIMARY KEY, applied_at DATETIME)")
cur.execute("INSERT INTO _migrations (name, applied_at) VALUES ('utc_to_local', datetime('now', 'localtime'))")
conn.commit()

# Verify
cur.execute("SELECT created_at FROM inbound_orders WHERE created_at IS NOT NULL ORDER BY created_at DESC LIMIT 3")
print("inbound_orders samples:")
for r in cur.fetchall():
    print(f"  {r[0]}")

cur.execute("SELECT created_at FROM inventory_ledger WHERE created_at IS NOT NULL ORDER BY created_at DESC LIMIT 3")
print("inventory_ledger samples:")
for r in cur.fetchall():
    print(f"  {r[0]}")

conn.close()
print(f"\nFixed {total} rows (subtracted 8h to undo double-migration)")
print("Marker 'utc_to_local' inserted")
