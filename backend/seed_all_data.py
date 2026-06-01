#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive seed script: populate all tables with test data.
"""
import sys, os, random
from decimal import Decimal
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import (
    Inventory, InventoryLedger, Material, MaterialCategory,
    Location, Warehouse, User, Supplier,
    InboundOrder, OutboundOrder,
    TransferOrder, TransferOrderItem,
    ScrapOrder, ScrapOrderItem,
    ReturnOrder, ReturnOrderItem,
    InventoryCheckOrder, InventoryCheckItem,
    InventoryAlertConfig, InventoryAlert,
    OperationLog, NcSyncRecord,
    ProcurementRequest,
    RolePermission,
)
from sqlalchemy import text

random.seed(42)

EXTRA_CATEGORIES = [
    {"id": 6, "name": "[TEST_DATA]劳保用品", "code": "LABOUR_PROTECTION", "desc": "劳保防护用品"},
    {"id": 7, "name": "[TEST_DATA]办公用品", "code": "OFFICE_SUPPLIES", "desc": "日常办公物资"},
]

OPERATOR_IDS = [1, 7, 8, 9, 10, 15, 16]
WAREHOUSE_IDS = []  # populated at runtime

def rbool(prob=0.5):
    return random.random() < prob


def seed_missing_categories(db):
    for cat in EXTRA_CATEGORIES:
        existing = db.query(MaterialCategory).filter(MaterialCategory.id == cat["id"]).first()
        if not existing:
            db.add(MaterialCategory(id=cat["id"], name=cat["name"], code=cat["code"],
                                    description=cat["desc"], is_active=True))
            print(f"  [OK] Created category {cat['id']}: {cat['name']}")
    db.commit()


def seed_ledger(db):
    if db.query(InventoryLedger).count() > 0:
        print("  - ledger entries exist, skipping")
        return
    inventories = db.query(Inventory).all()
    created = 0
    max_id = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM inventory_ledger")).scalar()
    for inv in inventories:
        qty = float(inv.quantity)
        loc = db.query(Location).filter(Location.id == inv.location_id).first()
        mat = db.query(Material).filter(Material.id == inv.material_id).first()
        wh_id = loc.warehouse_id if loc else 1
        unit = mat.unit if mat else "件"
        max_id += 1
        db.add(InventoryLedger(
            id=max_id,
            ledger_no=f"SEED-LEDGER-IN-{max_id:04d}",
            material_id=inv.material_id, location_id=inv.location_id,
            warehouse_id=wh_id, business_type="inbound", business_id=0,
            business_no=f"SEED-IN-{created+1:04d}",
            change_quantity=Decimal(str(qty)),
            before_quantity=Decimal("0"), after_quantity=Decimal(str(qty)),
            unit=unit, operator_id=random.choice(OPERATOR_IDS),
            status="confirmed", remark="初始入库",
        ))
        created += 1
        out_qty = round(qty * random.uniform(0.05, 0.15), 1)
        if out_qty > 0 and out_qty < qty:
            max_id += 1
            db.add(InventoryLedger(
                id=max_id,
                ledger_no=f"SEED-LEDGER-OUT-{max_id:04d}",
                material_id=inv.material_id, location_id=inv.location_id,
                warehouse_id=wh_id, business_type="outbound", business_id=0,
                business_no=f"SEED-OUT-{created+1:04d}",
                change_quantity=Decimal(str(-out_qty)),
                before_quantity=Decimal(str(qty)), after_quantity=Decimal(str(qty - out_qty)),
                unit=unit, operator_id=random.choice(OPERATOR_IDS),
                status="confirmed", remark="出库消耗",
            ))
            created += 1
    db.commit()
    print(f"  [OK] Created {created} ledger entries")


def seed_outbound(db):
    if db.query(OutboundOrder).count() > 0:
        print("  - outbound orders exist, skipping")
        return
    locs = db.query(Location).all()
    mats = db.query(Material).all()
    for i in range(20):
        loc = random.choice(locs)
        mat = random.choice(mats)
        db.add(OutboundOrder(
            outbound_no=f"SEED-OUT-{i+1:04d}",
            outbound_type=random.choice(["requisition", "maintenance", "scrap"]),
            material_id=mat.id, location_id=loc.id,
            quantity=Decimal(str(random.randint(1, 30))),
            destination_warehouse=random.choice(["采矿区", "选矿厂", "机修车间"]),
            reason=f"种子出库单{i+1}",
            warehouse_manager_id=random.choice(OPERATOR_IDS),
            status=random.choice(["pending_approval", "approved", "completed", "cancelled"]),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 60)),
        ))
    db.commit()
    print("  [OK] Created 20 outbound orders")


def seed_checks(db):
    if db.query(InventoryCheckOrder).count() > 0:
        print("  - check orders exist, skipping")
        return
    for i in range(8):
        wh_id = random.choice(WAREHOUSE_IDS)
        check = InventoryCheckOrder(
            check_no=f"SEED-CHK-{i+1:04d}",
            warehouse_id=wh_id,
            check_type=random.choice(["full", "partial"]),
            status=random.choice(["draft", "submitted", "approved", "completed"]),
            creator_id=random.choice(OPERATOR_IDS),
            check_date=datetime.utcnow() - timedelta(days=random.randint(0, 45)),
            remark=f"种子盘点单{i+1}",
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 45)),
        )
        db.add(check)
        db.flush()
        locs = db.query(Location).filter(Location.warehouse_id == wh_id).limit(6).all()
        for loc in locs:
            invs = db.query(Inventory).filter(Inventory.location_id == loc.id).limit(3).all()
            for inv in invs:
                diff = random.choice([0, 0, 0, 0, -1, 1, 2])
                actual = inv.quantity + Decimal(str(diff))
                db.add(InventoryCheckItem(
                    check_order_id=check.id,
                    material_id=inv.material_id, location_id=loc.id,
                    expected_quantity=inv.quantity,
                    actual_quantity=actual,
                    difference=actual - inv.quantity,
                    status="completed" if diff == 0 else "adjusted",
                ))
    db.commit()
    print("  [OK] Created 8 check orders")


def seed_alerts(db):
    if db.query(InventoryAlertConfig).count() == 0:
        for m in db.query(Material).limit(10).all():
            db.add(InventoryAlertConfig(
                material_id=m.id,
                min_quantity=Decimal(str(random.randint(10, 100))),
                max_quantity=Decimal(str(random.randint(500, 2000))),
                is_enabled=True, remark=f"{m.name}预警配置",
            ))
        db.commit()
        print("  [OK] Created 10 alert configs")
    else:
        print("  - alert configs exist, skipping")

    if db.query(InventoryAlert).count() == 0:
        invs = db.query(Inventory).filter(Inventory.quantity < 30).limit(10).all()
        for idx, inv in enumerate(invs):
            loc = db.query(Location).filter(Location.id == inv.location_id).first()
            db.add(InventoryAlert(
                alert_no=f"SEED-ALT-{idx+1:04d}",
                material_id=inv.material_id, location_id=inv.location_id,
                warehouse_id=loc.warehouse_id if loc else 1,
                alert_type="low_stock", alert_level="warning",
                current_quantity=inv.quantity,
                threshold_min=Decimal("50"),
                status="active", remark="库存低于预警线",
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 10)),
            ))
        db.commit()
        print("  [OK] Created low-stock alerts")
    else:
        print("  - alerts exist, skipping")


def seed_logs(db):
    if db.query(OperationLog).count() > 0:
        print("  - operation logs exist, skipping")
        return
    actions = ["create", "update", "delete", "submit", "approve", "confirm", "cancel"]
    modules = ["inbound", "outbound", "inventory", "material", "warehouse", "system", "check", "transfer"]
    max_oid = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM operation_logs")).scalar()
    for i in range(50):
        max_oid += 1
        db.add(OperationLog(
            id=max_oid,
            user_id=random.choice(OPERATOR_IDS),
            action=random.choice(actions),
            module=random.choice(modules),
            related_id=random.randint(1, 100),
            details={"desc": f"种子操作日志{i+1}"},
            ip_address=f"192.168.1.{random.randint(1, 255)}",
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23)),
        ))
    db.commit()
    print("  [OK] Created 50 operation logs")


def seed_nc(db):
    if db.query(NcSyncRecord).count() > 0:
        print("  - NC sync records exist, skipping")
        return
    for i in range(15):
        db.add(NcSyncRecord(
            sync_type=random.choice(["outbound", "inbound"]),
            business_no=f"SEED-SYNC-{i+1:04d}",
            business_id=random.randint(1, 100),
            nc_code=f"NC-{random.randint(10000, 99999)}",
            sync_status=random.choice(["success", "failed", "pending"]),
            attempt_count=random.randint(0, 3),
            error_message="" if rbool(0.7) else "连接超时",
            synced_at=datetime.utcnow() - timedelta(days=random.randint(0, 15)),
        ))
    db.commit()
    print("  [OK] Created 15 NC sync records")


def seed_procurement(db):
    if db.query(ProcurementRequest).count() > 0:
        print("  - procurement requests exist, skipping")
        return
    mats = db.query(Material).all()
    for i in range(12):
        mat = random.choice(mats)
        db.add(ProcurementRequest(
            request_no=f"SEED-PR-{i+1:04d}",
            requester_id=random.choice(OPERATOR_IDS),
            material_id=mat.id,
            quantity=Decimal(str(random.randint(10, 200))),
            reason=f"种子采购申请{i+1}-{mat.name}",
            urgency_level=random.choice(["normal", "urgent", "emergency"]),
            status=random.choice(["pending_leader_review", "pending_finance_review", "approved", "ordered", "completed"]),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
        ))
    db.commit()
    print("  [OK] Created 12 procurement requests")


def seed_role_permissions(db):
    """为所有角色插入 RolePermission 记录，确保 require_permission 可查询"""
    from app.models import RolePermission
    from app.utils.business_tools import PermissionService

    if db.query(RolePermission).count() > 0:
        print("  - role_permissions exist, skipping")
        return

    count = 0
    for role, perms in PermissionService.ROLE_PERMISSIONS.items():
        if role == "super_admin":
            continue  # super_admin 通过代码逻辑绕过
        for perm in perms:
            existing = db.query(RolePermission).filter(
                RolePermission.role == role,
                RolePermission.permission == perm
            ).first()
            if not existing:
                db.add(RolePermission(
                    role=role,
                    permission=perm,
                    description=PermissionService.PERMISSIONS.get(perm, "")
                ))
                count += 1
    db.commit()
    print(f"  [OK] Seeded {count} role_permission records")


def seed_snapshots(db):
    try:
        db.execute(text("SELECT COUNT(*) FROM inventory_snapshots")).scalar()
    except Exception:
        print("  - inventory_snapshots table missing, skipping")
        return
    if db.execute(text("SELECT COUNT(*) FROM inventory_snapshots")).scalar() > 0:
        print("  - snapshots exist, skipping")
        return
    invs = db.query(Inventory).limit(20).all()
    max_sid = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM inventory_snapshots")).scalar()
    for inv in invs:
        for days_ago in [30, 20, 10]:
            max_sid += 1
            snap_time = datetime.utcnow() - timedelta(days=days_ago)
            qty = float(inv.quantity) * random.uniform(0.7, 1.1)
            loc = db.query(Location).filter(Location.id == inv.location_id).first()
            db.execute(text(
                "INSERT INTO inventory_snapshots (id, snapshot_no, material_id, location_id, warehouse_id, quantity, snapshot_date, created_at) "
                "VALUES (:id, :sn, :mat_id, :loc_id, :wh_id, :qty, :snap_date, :created)"
            ), {
                "id": max_sid, "sn": f"SNAP-{max_sid:04d}",
                "mat_id": inv.material_id, "loc_id": inv.location_id,
                "wh_id": loc.warehouse_id if loc else 1,
                "qty": round(qty, 1),
                "snap_date": snap_time.date(), "created": snap_time,
            })
    db.commit()
    print("  [OK] Created inventory snapshots")


def main():
    db = SessionLocal()
    try:
        global WAREHOUSE_IDS
        WAREHOUSE_IDS = [w.id for w in db.query(Warehouse).all()]

        print("=== Comprehensive Test Data Seeder ===\n")

        print("--- Fixing Missing Categories ---")
        seed_missing_categories(db)

        print("\n--- Inventory Ledger ---")
        seed_ledger(db)

        print("\n--- Outbound Orders ---")
        seed_outbound(db)

        print("\n--- Inventory Checks ---")
        seed_checks(db)

        print("\n--- Alert Configs & Alerts ---")
        seed_alerts(db)

        print("\n--- Operation Logs ---")
        seed_logs(db)

        print("\n--- NC Sync Records ---")
        seed_nc(db)

        print("\n--- Procurement Requests ---")
        seed_procurement(db)

        print("\n--- Role Permissions ---")
        seed_role_permissions(db)

        print("\n--- Inventory Snapshots ---")
        seed_snapshots(db)

        print("\n=== Final Table Counts ===")
        tables = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")).fetchall()
        for t in tables:
            try:
                cnt = db.execute(text(f'SELECT COUNT(*) FROM "{t[0]}"')).scalar()
                print(f"  {t[0]}: {cnt}")
            except Exception:
                pass
        print("\n  [OK] All seed data complete!")
    except Exception as e:
        db.rollback()
        print(f"\n  [FAIL] Seed failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
