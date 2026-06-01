#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Seed inventory test data with realistic quantities across warehouses and locations.
"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Warehouse, Material, Location, Inventory, InventoryLedger, MaterialCategory, User
from decimal import Decimal
from datetime import datetime
import random

random.seed(42)

# Realistic inventory data per warehouse
INVENTORY_DATA = {
    "WH1": {  # Main Warehouse - mining equipment
        "FZ-001": [(1, 1, 15.0), (1, 2, 8.0), (2, 1, 12.0)],  # (level, pos_LR, qty)
        "CL-004": [(1, 1, 5.0), (2, 2, 3.0)],
        "AQ-006": [(2, 1, 50.0), (3, 2, 30.0)],
        "YY-009": [(1, 1, 200.0), (2, 1, 150.0)],
        "DX-012": [(3, 1, 500.0)],
    },
    "WH2": {  # Parts Warehouse - transport equipment
        "CL-004": [(1, 1, 10.0), (2, 2, 7.0)],
        "YY-009": [(1, 2, 100.0)],
        "DX-012": [(2, 1, 300.0), (3, 2, 200.0)],
    },
    "WH3": {  # Safety Warehouse
        "AQ-006": [(1, 1, 200.0), (1, 2, 150.0), (2, 1, 100.0)],
        "FZ-001": [(3, 1, 5.0)],
    },
    "WH4": {  # Emergency Warehouse
        "AQ-006": [(1, 1, 80.0)],
        "YY-009": [(1, 2, 50.0)],
        "DX-012": [(1, 1, 100.0)],
        "FZ-001": [(2, 1, 3.0)],
        "CL-004": [(2, 2, 2.0)],
    },
}


def seed_inventory_data():
    db = SessionLocal()
    try:
        print("=== Seeding Inventory Test Data ===")

        # Check if inventory data already exists
        existing = db.query(Inventory).count()
        if existing > 0:
            print(f"  - {existing} inventory records exist, skipping")
            return

        warehouses = {w.code: w for w in db.query(Warehouse).all()}
        materials = {m.code: m for m in db.query(Material).all()}

        # Get all locations keyed by warehouse code
        locations = db.query(Location).all()
        loc_map = {}
        for loc in locations:
            wh = loc.code.split("-")[0]
            if wh not in loc_map:
                loc_map[wh] = []
            loc_map[wh].append(loc)

        # Get admin user for operator reference
        admin = db.query(User).filter(User.username == "admin").first()
        operator_id = admin.id if admin else 1

        count = 0
        ledger_count = 0

        for wh_code, materials_data in INVENTORY_DATA.items():
            wh = warehouses.get(wh_code)
            if not wh:
                continue

            for mat_code, placements in materials_data.items():
                mat = materials.get(mat_code)
                if not mat:
                    continue

                available_locs = loc_map.get(wh_code, [])
                if not available_locs:
                    continue

                for level, pos, qty in placements:
                    # Find matching location
                    loc_code = f"{wh_code}-A{level:02d}-{level}-{'L' if pos == 1 else 'R'}"
                    loc = next((l for l in available_locs if l.code == loc_code), None)
                    if not loc:
                        continue

                    # Create inventory record
                    inv = Inventory(
                        material_id=mat.id,
                        location_id=loc.id,
                        quantity=Decimal(str(qty)),
                    )
                    db.add(inv)
                    db.flush()

                    # Create a corresponding inbound ledger entry
                    ledger = InventoryLedger(
                        ledger_no=f"INIT{count+1:04d}",
                        material_id=mat.id,
                        location_id=loc.id,
                        warehouse_id=wh.id,
                        business_type="inbound",
                        business_id=0,
                        business_no=f"INIT-SEED-{count+1:04d}",
                        change_quantity=Decimal(str(qty)),
                        before_quantity=Decimal("0"),
                        after_quantity=Decimal(str(qty)),
                        unit=mat.unit,
                        operator_id=operator_id,
                        status="confirmed",
                        remark="Initial inventory seed data",
                    )
                    db.add(ledger)
                    count += 1
                    ledger_count += 1

        db.commit()
        print(f"  [OK] Created {count} inventory records")
        print(f"  [OK] Created {ledger_count} ledger entries")

        # Print summary
        print("\n=== Inventory Summary ===")
        wh_inv = db.query(Inventory, Location, Material, Warehouse)\
            .join(Location, Inventory.location_id == Location.id)\
            .join(Material, Inventory.material_id == Material.id)\
            .join(Warehouse, Location.warehouse_id == Warehouse.id)\
            .all()

        summary = {}
        for inv, loc, mat, wh in wh_inv:
            wh_name = wh.name
            cat_name = mat.category.name if mat.category else "Unknown"
            if wh_name not in summary:
                summary[wh_name] = {"count": 0, "total_qty": 0, "materials": {}}
            summary[wh_name]["count"] += 1
            summary[wh_name]["total_qty"] += float(inv.quantity)
            if cat_name not in summary[wh_name]["materials"]:
                summary[wh_name]["materials"][cat_name] = 0
            summary[wh_name]["materials"][cat_name] += float(inv.quantity)

        for wh_name, data in summary.items():
            print(f"  {wh_name}: {data['count']} items, {data['total_qty']:.0f} total")
            for cat, qty in data["materials"].items():
                print(f"    - {cat}: {qty:.0f}")

        print("\n  [OK] Inventory seed complete!")

    except Exception as e:
        db.rollback()
        print(f"  [FAIL] Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_inventory_data()
