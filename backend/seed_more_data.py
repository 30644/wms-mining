#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Additional comprehensive seed data for tables that lack sufficient records.
Adds suppliers, transfers, checks, orders, and optional department/employee data.

Run this AFTER seed_all_data.py has completed.
"""
import sys
import os
import random
from decimal import Decimal
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine
from app.models import (
    Inventory, Material, MaterialCategory,
    Location, Warehouse, User, Supplier,
    InboundOrder, OutboundOrder, Request, ProcurementRequest,
    InventoryTransfer, InventoryCheck,
    Department,
)
from sqlalchemy import text

random.seed(123)


# =========================================================================
# 8. Departments
# =========================================================================

DEPARTMENTS_DATA = [
    {"name": "采矿部", "code": "MINING", "leader": "赵刚", "phone": "13800001001"},
    {"name": "选矿部", "code": "BENEFICIATION", "leader": "钱磊", "phone": "13800001002"},
    {"name": "设备维护部", "code": "MAINTENANCE", "leader": "孙伟", "phone": "13800001003"},
    {"name": "仓储物流部", "code": "WAREHOUSE", "leader": "李芳", "phone": "13800001004"},
    {"name": "采购部", "code": "PROCUREMENT", "leader": "周敏", "phone": "13800001005"},
    {"name": "财务部", "code": "FINANCE", "leader": "吴静", "phone": "13800001006"},
    {"name": "质量管理部", "code": "QA", "leader": "郑强", "phone": "13800001007"},
    {"name": "安全环保部", "code": "SAFETY", "leader": "王磊", "phone": "13800001008"},
]


def seed_departments(db):
    added = 0
    for d in DEPARTMENTS_DATA:
        existing = db.query(Department).filter(Department.code == d["code"]).first()
        if not existing:
            db.add(Department(
                name=d["name"], code=d["code"],
                leader=d["leader"], phone=d["phone"],
                sort=added, status="active",
            ))
            added += 1
    if added:
        db.commit()
        print(f"  [OK] Added {added} departments (total: {db.query(Department).count()})")
    else:
        print(f"  [SKIP] departments already seeded")


# =========================================================================
# Realistic Chinese mining / warehouse supplier names
# =========================================================================

REALISTIC_SUPPLIERS = [
    {
        "name": "邯郸市峰峰矿区物资供应有限公司",
        "contact": "张建国",
        "phone": "0310-5123456",
        "address": "河北省邯郸市峰峰矿区太行路66号",
    },
    {
        "name": "云南驰宏锌锗股份有限公司",
        "contact": "李志强",
        "phone": "0874-8967123",
        "address": "云南省曲靖市经济技术开发区",
    },
    {
        "name": "山西焦煤集团物资供应公司",
        "contact": "王永强",
        "phone": "0351-6521890",
        "address": "山西省太原市万柏林区新矿院路18号",
    },
    {
        "name": "安徽马钢矿业资源集团",
        "contact": "赵明辉",
        "phone": "0555-2876543",
        "address": "安徽省马鞍山市雨山区湖南路88号",
    },
    {
        "name": "江西铜业集团物资设备公司",
        "contact": "陈建平",
        "phone": "0701-3778901",
        "address": "江西省鹰潭市月湖区冶金大道15号",
    },
    {
        "name": "山东黄金矿业股份有限公司",
        "contact": "刘德海",
        "phone": "0535-6782345",
        "address": "山东省莱州市金城镇黄金大道1号",
    },
    {
        "name": "中国五矿集团唐山矿石供应公司",
        "contact": "孙志刚",
        "phone": "0315-3876543",
        "address": "河北省唐山市路北区建设南路76号",
    },
    {
        "name": "内蒙古伊泰煤炭股份有限公司",
        "contact": "高建华",
        "phone": "0477-8567123",
        "address": "内蒙古鄂尔多斯市东胜区伊泰大厦",
    },
    {
        "name": "湖南有色集团物资贸易公司",
        "contact": "周卫东",
        "phone": "0731-85678901",
        "address": "湖南省长沙市天心区劳动西路88号",
    },
    {
        "name": "洛阳钼业集团采购供应部",
        "contact": "马建国",
        "phone": "0379-68612345",
        "address": "河南省洛阳市栾川县城东新区钼都大道",
    },
]

# =========================================================================
# Helpers
# =========================================================================


def _random_users(db):
    """Return a list of active user IDs."""
    return [u.id for u in db.query(User).filter(User.is_active.is_(True)).all()]


def _users_by_role(db, *roles):
    """Return active user IDs filtered by role(s)."""
    return [
        u.id
        for u in db.query(User)
        .filter(User.is_active.is_(True), User.role.in_(roles))
        .all()
    ]


# =========================================================================
# 1. Suppliers  (currently 3, we want at least 13)
# =========================================================================

def seed_suppliers(db):
    existing = db.query(Supplier).count()
    if existing >= 13:
        print(f"  [SKIP] {existing} suppliers already exist (>=13)")
        return
    added = 0
    for s in REALISTIC_SUPPLIERS:
        if db.query(Supplier).filter(Supplier.supplier_name == s["name"]).first():
            continue
        db.add(Supplier(
            supplier_name=s["name"],
            contact=s["contact"],
            phone=s["phone"],
            address=s["address"],
            is_active=True,
        ))
        added += 1
    db.commit()
    print(f"  [OK] Added {added} suppliers (total: {db.query(Supplier).count()})")


# =========================================================================
# 2. Inventory Transfers  (currently 0, we want 6+)
# =========================================================================

TRANSFER_REASONS = [
    "库位调整-货物重新摆放",
    "生产领用-从备料区移至生产线",
    "质检合格-从待检区移至合格品区",
    "退货整理-从退货区移至待处理区",
    "仓库间调拨-补充库存",
    "季节性物资移库",
    "超期物资移库待处理",
    "批次合并-相同物料集中存放",
]


def seed_inventory_transfers(db):
    existing = db.query(InventoryTransfer).count()
    if existing >= 6:
        print(f"  [SKIP] {existing} inventory_transfers already exist (>=6)")
        return

    user_ids = _users_by_role(db, "warehouse_manager", "super_admin") or _random_users(db)
    materials = db.query(Material).all()
    locations = db.query(Location).all()

    if not materials or len(locations) < 2:
        print("  [SKIP] insufficient materials or locations for transfers")
        return

    # Use different source/target combos for variety
    transfer_defs = [
        # (material_idx, from_loc_idx, to_loc_idx, qty_override)
        (0, 0, 1, None),
        (1, 2, 3, None),
        (2, 4, 5, None),
        (0, 1, 4, None),
        (3, 3, 0, None),
        (4, 5, 2, None),
    ]

    added = 0
    now = datetime.utcnow()
    for idx, (mi, fi, ti, qty_override) in enumerate(transfer_defs):
        mi = mi % len(materials)
        fi = fi % len(locations)
        ti = ti % len(locations)
        if fi == ti:
            ti = (ti + 1) % len(locations)

        mat = materials[mi]
        from_loc = locations[fi]
        to_loc = locations[ti]

        # Try to find inventory at source location
        inv = db.query(Inventory).filter(
            Inventory.material_id == mat.id,
            Inventory.location_id == from_loc.id,
        ).first()

        if qty_override:
            qty = Decimal(str(qty_override))
        elif inv and inv.quantity > 0:
            factor = Decimal(str(round(random.uniform(0.1, 0.5), 2)))
            qty = (inv.quantity * factor).quantize(Decimal("0.1"))
            if qty <= 0:
                qty = Decimal(str(random.randint(5, 20)))
        else:
            qty = Decimal(str(random.randint(5, 20)))

        db.add(InventoryTransfer(
            transfer_no=f"EXT-TRANSFER-{idx + 1:04d}",
            material_id=mat.id,
            from_location_id=from_loc.id,
            to_location_id=to_loc.id,
            quantity=qty,
            reason=random.choice(TRANSFER_REASONS),
            warehouse_manager_id=random.choice(user_ids),
            created_at=now - timedelta(days=random.randint(0, 30)),
            is_synced_to_nc=random.random() < 0.4,
            nc_sync_time=(now - timedelta(days=random.randint(0, 5))) if random.random() < 0.3 else None,
            nc_order_no=f"NC-TR-{random.randint(10000, 99999)}" if random.random() < 0.3 else None,
        ))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} inventory transfers (total: {db.query(InventoryTransfer).count()})")


# =========================================================================
# 3. Inventory Checks (standalone table, currently 0)
# =========================================================================

def seed_inventory_checks(db):
    existing = db.query(InventoryCheck).count()
    if existing > 0:
        print(f"  [SKIP] {existing} inventory_checks already exist")
        return

    user_ids = _random_users(db)
    inventories = db.query(Inventory).filter(Inventory.quantity > 0).all()
    if not inventories:
        print("  [SKIP] no inventory records to create checks from")
        return

    now = datetime.utcnow()
    added = 0
    sample = random.sample(inventories, min(len(inventories), 20))

    for idx, inv in enumerate(sample):
        exp_qty = inv.quantity
        diff_val = random.choice([0, 0, 0, -1, 1, 2, -2, 3, -3])
        actual_qty = exp_qty + Decimal(str(diff_val))
        if actual_qty < 0:
            actual_qty = exp_qty
        diff = actual_qty - exp_qty

        if diff == 0:
            status = "completed"
            remark = random.choice(["", "账面一致", "准确无误"])
        elif abs(diff) <= 1:
            status = "adjusted"
            remark = random.choice(["", "微小差异已调整", "盘点差异已处理"])
        else:
            status = "confirmed"
            remark = random.choice(["差异较大已确认", "待进一步核查"])

        db.add(InventoryCheck(
            check_no=f"EXT-CHK-{idx + 1:04d}",
            check_date=now - timedelta(days=random.randint(0, 60)),
            material_id=inv.material_id,
            location_id=inv.location_id,
            expected_quantity=exp_qty,
            actual_quantity=actual_qty,
            difference=diff,
            checker_id=random.choice(user_ids),
            status=status,
            remark=remark,
            created_at=now - timedelta(days=random.randint(0, 60)),
        ))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} inventory checks (total: {db.query(InventoryCheck).count()})")


# =========================================================================
# 4. Outbound Orders (currently ~20, want 25+)
# =========================================================================

def seed_outbound_orders(db):
    existing = db.query(OutboundOrder).count()
    if existing >= 25:
        print(f"  [SKIP] {existing} outbound orders already exist (>=25)")
        return

    user_ids = _random_users(db)
    materials = db.query(Material).all()
    locations = db.query(Location).all()
    requests = db.query(Request).limit(10).all()

    if not materials or not locations:
        print("  [SKIP] insufficient reference data for outbound orders")
        return

    status_pool = ["pending_approval", "approved", "partially_shipped",
                   "completed", "cancelled"]
    type_pool = ["requisition", "maintenance", "scrap", "return_to_supplier", "transfer"]
    dest_pool = ["采矿区", "选矿厂", "机修车间", "冶炼厂", "研发中心", "尾矿库"]

    now = datetime.utcnow()
    added = 0
    to_add = 5

    for i in range(to_add):
        mat = random.choice(materials)
        loc = random.choice(locations)
        req = random.choice(requests) if requests and random.random() < 0.5 else None
        status = random.choice(status_pool)

        kwargs = {
            "outbound_no": f"EXT-OUT-{existing + i + 1:04d}",
            "outbound_type": random.choice(type_pool),
            "request_id": req.id if req else None,
            "material_id": mat.id,
            "location_id": loc.id,
            "quantity": Decimal(str(random.randint(1, 60))),
            "destination_warehouse": random.choice(dest_pool),
            "reason": f"补充出库-{mat.name}-{random.choice(['生产领用', '维修更换', '样品送检', '调拨出库'])}",
            "warehouse_manager_id": random.choice(user_ids),
            "status": status,
            "created_at": now - timedelta(days=random.randint(0, 30)),
            "is_synced_to_nc": random.random() < 0.4,
        }

        if status in ("approved", "completed", "partially_shipped"):
            kwargs["approver_id"] = random.choice(user_ids)
            kwargs["approved_at"] = now - timedelta(days=random.randint(1, 15))
            kwargs["approval_comment"] = random.choice(["审核通过", "同意出库", "已批准"])

        db.add(OutboundOrder(**kwargs))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} outbound orders (total: {db.query(OutboundOrder).count()})")


# =========================================================================
# 5. Procurement Requests (currently ~12, want 17+)
# =========================================================================

def seed_procurement_requests(db):
    existing = db.query(ProcurementRequest).count()
    if existing >= 17:
        print(f"  [SKIP] {existing} procurement requests already exist (>=17)")
        return

    user_ids = _random_users(db)
    leader_ids = _users_by_role(db, "team_leader", "super_admin") or user_ids
    procurement_ids = _users_by_role(db, "procurement_officer", "super_admin") or user_ids
    materials = db.query(Material).all()

    if not materials:
        print("  [SKIP] no materials found")
        return

    urgency_pool = ["normal", "urgent", "emergency"]

    # Each tuple: (status, has_leader_review, has_proc_officer)
    flow_defs = [
        ("pending_leader_review", False, False),
        ("pending_finance_review", True, False),
        ("approved", True, True),
        ("ordered", True, True),
        ("completed", True, True),
        ("rejected", True, False),
    ]

    now = datetime.utcnow()
    added = 0
    to_add = 5

    for i in range(to_add):
        mat = random.choice(materials)
        status, leader_reviewed, proc_assigned = random.choice(flow_defs)

        kwargs = {
            "request_no": f"EXT-PR-{existing + i + 1:04d}",
            "requester_id": random.choice(user_ids),
            "material_id": mat.id,
            "quantity": Decimal(str(random.randint(20, 500))),
            "reason": f"补充采购-{mat.name}-{random.choice(['库存不足', '生产急需', '计划采购', '安全库存补充'])}",
            "urgency_level": random.choice(urgency_pool),
            "status": status,
            "created_at": now - timedelta(days=random.randint(0, 30)),
        }

        if leader_reviewed:
            kwargs["leader_reviewer_id"] = random.choice(leader_ids)
            kwargs["leader_reviewed_at"] = now - timedelta(days=random.randint(1, 15))
            kwargs["leader_comment"] = random.choice(["同意采购", "审核通过", "请按需采购", "数量合理，批准"])

        if proc_assigned:
            kwargs["procurement_officer_id"] = random.choice(procurement_ids)
            kwargs["procurement_status"] = random.choice(["pending", "ordering", "ordered", "partial"])
            kwargs["procurement_comment"] = random.choice(["已安排采购", "正在询价比较", "已下订单", "部分到货"])
            kwargs["expected_delivery_date"] = now + timedelta(days=random.randint(7, 30))

        db.add(ProcurementRequest(**kwargs))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} procurement requests (total: {db.query(ProcurementRequest).count()})")


# =========================================================================
# 6. Material Requests (currently ~20, want 25+)
# =========================================================================

def seed_requests(db):
    existing = db.query(Request).count()
    if existing >= 25:
        print(f"  [SKIP] {existing} requests already exist (>=25)")
        return

    user_ids = _random_users(db)
    materials = db.query(Material).all()

    if not materials:
        print("  [SKIP] no materials found")
        return

    status_pool = ["pending", "approved", "completed", "rejected", "cancelled"]
    reason_pool = ["生产领料", "设备维修", "日常消耗", "项目用料", "紧急调拨"]

    now = datetime.utcnow()
    added = 0
    to_add = 5

    for i in range(to_add):
        mat = random.choice(materials)
        status = random.choice(status_pool)

        kwargs = {
            "request_no": f"EXT-REQ-{existing + i + 1:04d}",
            "requester_id": random.choice(user_ids),
            "material_id": mat.id,
            "quantity": Decimal(str(random.randint(1, 100))),
            "reason": f"{random.choice(reason_pool)}-{mat.name}",
            "status": status,
            "created_at": now - timedelta(days=random.randint(0, 30)),
        }

        if status in ("approved", "completed"):
            kwargs["approver_id"] = random.choice(user_ids)
            kwargs["approved_at"] = now - timedelta(days=random.randint(1, 15))
            kwargs["approval_comment"] = random.choice(["同意", "批准", "已审核通过"])

        kwargs["is_synced_to_nc"] = random.random() < 0.3
        if kwargs["is_synced_to_nc"]:
            kwargs["nc_sync_time"] = now - timedelta(days=random.randint(0, 5))

        db.add(Request(**kwargs))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} requests (total: {db.query(Request).count()})")


# =========================================================================
# 7. Inbound Orders (currently ~34, want 39+)
# =========================================================================

def seed_inbound_orders(db):
    existing = db.query(InboundOrder).count()
    if existing >= 39:
        print(f"  [SKIP] {existing} inbound orders already exist (>=39)")
        return

    user_ids = _random_users(db)
    materials = db.query(Material).all()
    locations = db.query(Location).all()
    suppliers = db.query(Supplier).all()

    if not materials or not locations:
        print("  [SKIP] insufficient reference data for inbound orders")
        return

    type_pool = ["procurement", "return", "transfer", "production", "donation"]

    # (status, has_proc_review, has_tech_review)
    flow_defs = [
        ("pending_procurement_review", False, False),
        ("pending_technical_review", True, False),
        ("approved", True, True),
        ("completed", True, True),
        ("cancelled", False, False),
    ]

    now = datetime.utcnow()
    added = 0
    to_add = 5

    for i in range(to_add):
        mat = random.choice(materials)
        loc = random.choice(locations)
        status, proc_review, tech_review = random.choice(flow_defs)
        supplier_name = random.choice(suppliers).supplier_name if suppliers else None

        kwargs = {
            "inbound_no": f"EXT-IN-{existing + i + 1:04d}",
            "inbound_type": random.choice(type_pool),
            "material_id": mat.id,
            "location_id": loc.id,
            "quantity": Decimal(str(random.randint(10, 500))),
            "supplier": supplier_name,
            "batch_info": f"BATCH-{datetime.utcnow().strftime('%Y%m')}-{random.randint(100, 999)}",
            "reason": f"补充入库-{mat.name}-{random.choice(['采购到货', '退货入库', '调拨入库', '生产完工入库'])}",
            "status": status,
            "warehouse_manager_id": random.choice(user_ids),
            "created_at": now - timedelta(days=random.randint(0, 30)),
        }

        if proc_review:
            kwargs["procurement_reviewer_id"] = random.choice(user_ids)
            kwargs["procurement_reviewed_at"] = now - timedelta(days=random.randint(1, 20))
            kwargs["procurement_comment"] = random.choice(["采购审核通过", "数量无误", "单据齐全，审核通过"])

        if tech_review:
            kwargs["technical_reviewer_id"] = random.choice(user_ids)
            kwargs["technical_reviewed_at"] = now - timedelta(days=random.randint(1, 15))
            kwargs["technical_comment"] = random.choice(["技术验收合格", "质检通过", "规格型号符合要求"])

        db.add(InboundOrder(**kwargs))
        added += 1

    db.commit()
    print(f"  [OK] Added {added} inbound orders (total: {db.query(InboundOrder).count()})")


# =========================================================================
# Main
# =========================================================================

def main():
    db = SessionLocal()
    try:
        print("=" * 60)
        print("  Additional Seed Data Script")
        print("=" * 60)

        print("\n--- 1. Suppliers ---")
        seed_suppliers(db)

        print("\n--- 2. Inventory Transfers ---")
        seed_inventory_transfers(db)

        print("\n--- 3. Inventory Checks (standalone) ---")
        seed_inventory_checks(db)

        print("\n--- 4. Outbound Orders ---")
        seed_outbound_orders(db)

        print("\n--- 5. Procurement Requests ---")
        seed_procurement_requests(db)

        print("\n--- 6. Material Requests ---")
        seed_requests(db)

        print("\n--- 7. Inbound Orders ---")
        seed_inbound_orders(db)

        print("\n--- 8. Departments ---")
        seed_departments(db)

        # Final summary
        print("\n" + "=" * 60)
        print("  Final Table Counts")
        print("=" * 60)
        tables = db.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        ).fetchall()
        for t in tables:
            try:
                cnt = db.execute(
                    text('SELECT COUNT(*) FROM "{}"'.format(t[0]))
                ).scalar()
                print(f"  {t[0]}: {cnt}")
            except Exception:
                pass
        print("\n  [OK] Additional seed data complete!")

    except Exception as e:
        db.rollback()
        print(f"\n  [FAIL] Seed failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
