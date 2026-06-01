#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全业务功能测试数据生成脚本
覆盖：入库/出库/领料/采购/调拨/报废/退货/盘点/预警/库内转移/扫码/通知/日志/NC同步
用法:
  python seed_full_test_data.py          # 只生成缺失的数据
  python seed_full_test_data.py --force   # 清除旧数据后重新生成
"""
import sys, os, random
from decimal import Decimal
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import (
    User, Warehouse, Shelf, Location, MaterialCategory, Material, Supplier, Department,
    Inventory, InventoryLedger, InventoryAlertConfig, InventoryAlert,
    InboundOrder, OutboundOrder, OutboundOrderItem, Request, ProcurementRequest,
    TransferOrder, TransferOrderItem,
    ScrapOrder, ScrapOrderItem,
    ReturnOrder, ReturnOrderItem,
    InventoryCheckOrder, InventoryCheckItem,
    InventoryTransfer,
    ScanInboundSession,
    Notification, OperationLog, NcSyncRecord,
    RolePermission,
)
from sqlalchemy import text

random.seed(42)
FORCE = "--force" in sys.argv

# ========== 工具函数 ==========
def rbool(p=0.5): return random.random() < p
def rchoice(lst): return random.choice(lst)
def rint(a, b): return random.randint(a, b)
def rdays(max_days): return timedelta(days=random.randint(0, max_days))
def rhours(max_h=48): return timedelta(hours=random.randint(1, max_h))

def clear_table(db, model_or_name):
    """清除表数据（用于 --force 模式）"""
    if isinstance(model_or_name, str):
        db.execute(text(f"DELETE FROM {model_or_name}"))
    else:
        db.query(model_or_name).delete()

def count_table(db, model):
    try:
        return db.query(model).count()
    except Exception:
        return 0


# ========== 1. 供应商 ==========
SUPPLIERS_DATA = [
    ("北京矿机设备有限公司", "张经理", "010-88886666", "北京市朝阳区"),
    ("上海电气集团", "李销售", "021-66667777", "上海市闵行区"),
    ("广州五金机电市场", "王老板", "020-88889999", "广州市天河区"),
    ("河北钢铁配件厂", "刘厂长", "0310-55556666", "邯郸市复兴区"),
    ("云南选矿药剂厂", "杨经理", "0871-66665555", "昆明市官渡区"),
    ("山东劳保用品有限公司", "赵总", "0531-77778888", "济南市历下区"),
    ("四川轴承制造厂", "周厂长", "028-88885555", "成都市青白江区"),
]

def seed_suppliers(db):
    if count_table(db, Supplier) > 0 and not FORCE:
        print("  [SKIP] suppliers exist")
        return
    if FORCE: clear_table(db, Supplier)
    for i, (name, contact, phone, addr) in enumerate(SUPPLIERS_DATA):
        db.add(Supplier(id=i+1, supplier_name=name, contact=contact, phone=phone, address=addr, is_active=True))
    db.commit()
    print(f"  [OK] Created {len(SUPPLIERS_DATA)} suppliers")


# ========== 2. 部门 ==========
DEPARTMENTS_DATA = [
    (1, None, "大红柳滩矿区", "HQ", "矿区总部"),
    (2, 1, "采矿部", "MINING", "采矿生产部门"),
    (3, 1, "选矿部", "BENEFICATION", "选矿生产部门"),
    (4, 1, "管理部", "MANAGEMENT", "综合管理部门"),
    (5, 1, "采购部", "PURCHASE", "采购部门"),
    (6, 1, "仓储物流部", "WAREHOUSE", "仓储物流部门"),
    (7, 1, "技术部", "TECH", "技术保障部门"),
    (8, 1, "财务部", "FINANCE", "财务部门"),
    (9, 1, "质检部", "QC", "质量检验部门"),
    (10, 2, "采矿一车间", "MINING-1", "采矿一车间"),
    (11, 2, "采矿二车间", "MINING-2", "采矿二车间"),
    (12, 3, "选矿一车间", "BENE-1", "选矿一车间"),
    (13, 3, "选矿二车间", "BENE-2", "选矿二车间"),
]

def seed_departments(db):
    if count_table(db, Department) > 0 and not FORCE:
        print("  [SKIP] departments exist")
        return
    if FORCE: clear_table(db, Department)
    for i, (id_, parent, name, code, desc) in enumerate(DEPARTMENTS_DATA):
        db.add(Department(id=id_, parent_id=parent, name=name, code=code, sort=i))
    db.commit()
    print(f"  [OK] Created {len(DEPARTMENTS_DATA)} departments")


# ========== 3. 入库单 ==========
INBOUND_TYPES = ["procurement", "transfer_in", "return", "inventory_gain"]
INBOUND_STATUSES = ["draft", "pending_review", "approved", "completed", "rejected", "cancelled"]

def seed_inbound_orders(db):
    if count_table(db, InboundOrder) > 3 and not FORCE:
        print("  [SKIP] inbound orders exist")
        return
    if FORCE:
        clear_table(db, InboundOrder)
        clear_table(db, ScanInboundSession)

    mats = db.query(Material).all()
    locs = db.query(Location).all()
    users = db.query(User).all()
    sup_names = [s[0] for s in SUPPLIERS_DATA]
    now = datetime.utcnow()

    for i in range(30):
        mat = rchoice(mats)
        loc = rchoice(locs)
        op = rchoice(users)
        ib_type = rchoice(INBOUND_TYPES)
        qty = Decimal(str(rint(5, 500)))
        actual_qty = qty if rbool(0.8) else Decimal(str(rint(1, int(float(qty)))))
        days_ago = rint(0, 90)
        created = now - timedelta(days=days_ago)
        status = rchoice(INBOUND_STATUSES)

        order = InboundOrder(
            inbound_no=f"IN-{i+1:04d}",
            inbound_type=ib_type,
            material_id=mat.id,
            location_id=loc.id,
            quantity=qty,
            actual_quantity=actual_qty if status in ("approved", "completed") else None,
            supplier=rchoice(sup_names) if ib_type == "procurement" else "",
            batch_info=f"批次{202400+i}",
            procurement_order_no=f"PO-{i+1:04d}" if ib_type == "procurement" else None,
            reason=f"入库测试数据-{i+1}",
            status=status,
            warehouse_manager_id=op.id,
            arrival_confirmed_by=op.id if status in ("approved", "completed") else None,
            arrival_confirmed_at=created + timedelta(hours=2) if status in ("approved", "completed") else None,
            expected_arrival_date=created + timedelta(days=3),
            created_at=created,
            updated_at=created + timedelta(hours=1),
        )
        db.add(order)
    db.commit()
    print("  [OK] Created 30 inbound orders (covering all types & statuses)")


# ========== 4. 出库单 ==========
OUTBOUND_TYPES = ["requisition", "maintenance", "transfer_out", "inventory_loss"]
OUTBOUND_STATUSES = ["draft", "pending_approval", "approved", "completed", "cancelled"]

def seed_outbound_orders(db):
    if count_table(db, OutboundOrder) > 5 and not FORCE:
        print("  [SKIP] outbound orders exist")
        return
    if FORCE:
        clear_table(db, OutboundOrder)

    mats = db.query(Material).all()
    locs = db.query(Location).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(25):
        mat = rchoice(mats)
        loc = rchoice(locs)
        op = rchoice(users)
        qty = Decimal(str(rint(1, 50)))
        status = rchoice(OUTBOUND_STATUSES)
        days_ago = rint(0, 60)

        db.add(OutboundOrder(
            outbound_no=f"OUT-{i+1:04d}",
            outbound_type=rchoice(OUTBOUND_TYPES),
            material_id=mat.id,
            location_id=loc.id,
            quantity=qty,
            destination_warehouse=rchoice(["采矿区", "选矿厂", "机修车间", "冶炼厂"]),
            reason=f"出库测试-{i+1}",
            warehouse_manager_id=op.id,
            status=status,
            approver_id=op.id if status in ("approved", "completed") else None,
            approved_at=now - rdays(days_ago) + rhours(4) if status in ("approved", "completed") else None,
            created_at=now - rdays(days_ago),
        ))
    db.commit()

    # 为出库单生成对应的明细记录（兼容多物料模式）
    all_orders = db.query(OutboundOrder).all()
    for o in all_orders:
        db.add(OutboundOrderItem(
            order_id=o.id,
            material_id=o.material_id,
            location_id=o.location_id,
            quantity=o.quantity,
        ))
    db.commit()
    print("  [OK] Created 25 outbound orders (covering all types & statuses)")


# ========== 5. 领料申请 ==========
REQUEST_URGENCIES = ["normal", "urgent", "emergency"]
REQUEST_STATUSES = ["pending", "pending_leader_review", "pending_warehouse_review", "approved", "completed", "rejected"]

def seed_requests(db):
    if count_table(db, Request) > 0 and not FORCE:
        print("  [SKIP] requests exist")
        return
    if FORCE: clear_table(db, Request)

    mats = db.query(Material).all()
    users = db.query(User).all()
    # 筛选申请人类用户
    requesters = [u for u in users if u.role in ("employee", "team_leader", "department_leader")]
    approvers = [u for u in users if u.role in ("warehouse_manager", "department_leader")]
    now = datetime.utcnow()

    for i in range(20):
        mat = rchoice(mats)
        requester = rchoice(requesters) if requesters else rchoice(users)
        approver = rchoice(approvers) if approvers else rchoice(users)
        status = rchoice(REQUEST_STATUSES)
        days_ago = rint(0, 60)

        db.add(Request(
            request_no=f"REQ-{i+1:04d}",
            requester_id=requester.id,
            material_id=mat.id,
            quantity=Decimal(str(rint(1, 100))),
            reason=f"领料申请-{i+1}-用于生产",
            urgency_level=rchoice(REQUEST_URGENCIES),
            project_code=f"PROJ-{rint(2024001, 2024010)}",
            status=status,
            approver_id=approver.id if status in ("approved", "completed", "rejected") else None,
            approved_at=now - rdays(days_ago) + rhours(2) if status in ("approved", "completed") else None,
            approval_comment="同意" if status in ("approved", "completed") else ("驳回" if status == "rejected" else None),
            leader_reviewer_id=approver.id if status in ("pending_warehouse_review", "approved", "completed") else None,
            leader_reviewed_at=now - rdays(days_ago) + rhours(1) if status in ("pending_warehouse_review", "approved", "completed") else None,
            leader_comment="部门审核通过",
            warehouse_manager_id=approver.id if status in ("completed",) else None,
            outbound_at=now - rdays(days_ago) + rhours(6) if status == "completed" else None,
            created_at=now - rdays(days_ago),
        ))
    db.commit()
    print("  [OK] Created 20 requisition requests (full workflow)")


# ========== 6. 采购申请 ==========
PR_STATUSES = ["pending_leader_review", "pending_finance_review", "approved", "ordered", "completed", "rejected"]
PR_URGENCIES = ["normal", "urgent", "emergency"]

def seed_procurement_requests(db):
    if count_table(db, ProcurementRequest) > 3 and not FORCE:
        print("  [SKIP] procurement requests exist")
        return
    if FORCE: clear_table(db, ProcurementRequest)

    mats = db.query(Material).all()
    users = db.query(User).all()
    leaders = [u for u in users if u.role in ("warehouse_manager", "department_leader")]
    now = datetime.utcnow()

    for i in range(15):
        mat = rchoice(mats)
        req = rchoice(users)
        leader = rchoice(leaders) if leaders else rchoice(users)
        status = rchoice(PR_STATUSES)
        days_ago = rint(0, 45)

        db.add(ProcurementRequest(
            request_no=f"PR-{i+1:04d}",
            requester_id=req.id,
            material_id=mat.id,
            quantity=Decimal(str(rint(50, 1000))),
            reason=f"采购申请-{i+1}-{mat.name}",
            urgency_level=rchoice(PR_URGENCIES),
            status=status,
            leader_reviewer_id=leader.id if status in ("pending_finance_review", "approved", "ordered", "completed") else None,
            leader_reviewed_at=now - rdays(days_ago) + rhours(4) if status in ("pending_finance_review", "approved", "ordered", "completed") else None,
            leader_comment="领导审核通过" if status in ("pending_finance_review", "approved", "ordered", "completed") else None,
            procurement_officer_id=req.id if status in ("ordered", "completed") else None,
            procurement_status="ordered" if status in ("ordered", "completed") else "pending",
            expected_delivery_date=now + timedelta(days=rint(7, 30)) if status in ("approved", "ordered") else None,
            created_at=now - rdays(days_ago),
        ))
    db.commit()
    print("  [OK] Created 15 procurement requests")


# ========== 7. 调拨单 ==========
TRANSFER_STATUSES = ["draft", "pending_approval", "approved", "completed", "cancelled"]

def seed_transfer_orders(db):
    if count_table(db, TransferOrder) > 0 and not FORCE:
        print("  [SKIP] transfer orders exist")
        return
    if FORCE:
        clear_table(db, TransferOrderItem)
        clear_table(db, TransferOrder)

    warehouses = db.query(Warehouse).all()
    mats = db.query(Material).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(12):
        wh_from, wh_to = random.sample(warehouses, 2)
        creator = rchoice(users)
        status = rchoice(TRANSFER_STATUSES)
        days_ago = rint(0, 60)

        order = TransferOrder(
            transfer_no=f"TF-{i+1:04d}",
            from_warehouse_id=wh_from.id,
            to_warehouse_id=wh_to.id,
            reason=f"调拨测试-{i+1}-{wh_from.name}→{wh_to.name}",
            remark="常规库存调拨",
            status=status,
            created_by=creator.id,
            created_at=now - rdays(days_ago),
        )
        db.add(order)
        db.flush()

        # 每个调拨单 2-4 个物料
        for j in range(rint(2, 4)):
            mat = rchoice(mats)
            db.add(TransferOrderItem(
                order_id=order.id,
                material_id=mat.id,
                quantity=Decimal(str(rint(5, 100))),
            ))
    db.commit()
    print("  [OK] Created 12 transfer orders with items")


# ========== 8. 报废单 ==========
SCRAP_STATUSES = ["draft", "pending_approval", "approved", "completed", "cancelled"]

def seed_scrap_orders(db):
    if count_table(db, ScrapOrder) > 0 and not FORCE:
        print("  [SKIP] scrap orders exist")
        return
    if FORCE:
        clear_table(db, ScrapOrderItem)
        clear_table(db, ScrapOrder)

    warehouses = db.query(Warehouse).all()
    mats = db.query(Material).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(10):
        wh = rchoice(warehouses)
        creator = rchoice(users)
        status = rchoice(SCRAP_STATUSES)
        days_ago = rint(0, 60)
        total_amt = Decimal("0")

        order = ScrapOrder(
            scrap_no=f"SCRAP-{i+1:04d}",
            warehouse_id=wh.id,
            scrap_date=now - rdays(days_ago),
            reason=f"报废测试-{i+1}-设备损坏",
            remark="已鉴定不可修复",
            status=status,
            created_by=creator.id,
            created_at=now - rdays(days_ago),
        )
        db.add(order)
        db.flush()

        for j in range(rint(1, 3)):
            mat = rchoice(mats)
            qty = Decimal(str(rint(1, 10)))
            price = Decimal(str(rint(50, 5000)))
            total = qty * price
            total_amt += total
            db.add(ScrapOrderItem(
                order_id=order.id,
                material_id=mat.id,
                quantity=qty,
                unit_price=price,
                total_price=total,
            ))
        order.total_amount = total_amt
    db.commit()
    print("  [OK] Created 10 scrap orders with items")


# ========== 9. 退货单 ==========
RETURN_STATUSES = ["draft", "pending_approval", "approved", "completed", "cancelled"]

def seed_return_orders(db):
    if count_table(db, ReturnOrder) > 0 and not FORCE:
        print("  [SKIP] return orders exist")
        return
    if FORCE:
        clear_table(db, ReturnOrderItem)
        clear_table(db, ReturnOrder)

    suppliers = db.query(Supplier).all()
    warehouses = db.query(Warehouse).all()
    mats = db.query(Material).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(8):
        sup = rchoice(suppliers)
        wh = rchoice(warehouses)
        creator = rchoice(users)
        status = rchoice(RETURN_STATUSES)
        days_ago = rint(0, 60)

        order = ReturnOrder(
            return_no=f"RET-{i+1:04d}",
            supplier_id=sup.id,
            warehouse_id=wh.id,
            return_date=now - rdays(days_ago),
            reason=f"退货测试-{i+1}-质量问题",
            remark="供应商已确认",
            status=status,
            created_by=creator.id,
            created_at=now - rdays(days_ago),
        )
        db.add(order)
        db.flush()

        for j in range(rint(1, 3)):
            mat = rchoice(mats)
            db.add(ReturnOrderItem(
                order_id=order.id,
                material_id=mat.id,
                quantity=Decimal(str(rint(1, 20))),
            ))
    db.commit()
    print("  [OK] Created 8 return orders with items")


# ========== 10. 库内转移 ==========
def seed_inventory_transfers(db):
    if count_table(db, InventoryTransfer) > 0 and not FORCE:
        print("  [SKIP] inventory transfers exist")
        return
    if FORCE: clear_table(db, InventoryTransfer)

    locs = db.query(Location).all()
    mats = db.query(Material).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(15):
        from_loc, to_loc = random.sample(locs, 2)
        mat = rchoice(mats)
        db.add(InventoryTransfer(
            transfer_no=f"INV-TF-{i+1:04d}",
            material_id=mat.id,
            from_location_id=from_loc.id,
            to_location_id=to_loc.id,
            quantity=Decimal(str(rint(5, 50))),
            reason=f"库内转移测试-{i+1}",
            warehouse_manager_id=rchoice(users).id,
            created_at=now - rdays(rint(0, 90)),
        ))
    db.commit()
    print("  [OK] Created 15 inventory (location-to-location) transfers")


# ========== 11. 盘点单 ==========
CHECK_TYPES = ["full", "partial"]
CHECK_STATUSES = ["draft", "submitted", "approved", "completed"]

def seed_inventory_checks(db):
    if count_table(db, InventoryCheckOrder) > 3 and not FORCE:
        print("  [SKIP] check orders exist")
        return
    if FORCE:
        clear_table(db, InventoryCheckItem)
        clear_table(db, InventoryCheckOrder)

    warehouses = db.query(Warehouse).all()
    users = db.query(User).all()
    invs = db.query(Inventory).all()
    now = datetime.utcnow()

    for i in range(10):
        wh = rchoice(warehouses)
        creator = rchoice(users)
        check_type = rchoice(CHECK_TYPES)
        status = i < 6 and "completed" or rchoice(CHECK_STATUSES)
        days_ago = rint(0, 60)

        total_exp = Decimal("0")
        total_act = Decimal("0")
        total_profit = Decimal("0")
        total_loss = Decimal("0")

        order = InventoryCheckOrder(
            check_no=f"CHK-{i+1:04d}",
            check_type=check_type,
            warehouse_id=wh.id,
            check_date=now - rdays(days_ago),
            status=status,
            creator_id=creator.id,
            reviewer_id=creator.id if status in ("approved", "completed") else None,
            reviewed_at=now - rdays(days_ago) + rhours(8) if status in ("approved", "completed") else None,
            review_comment="审核通过" if status in ("approved", "completed") else None,
            remark=f"盘点测试-{i+1}",
            created_at=now - rdays(days_ago),
        )
        db.add(order)
        db.flush()

        # 盘点项
        selected_invs = random.sample(invs, min(rint(3, 8), len(invs)))
        for inv in selected_invs:
            diff = Decimal(str(random.choice([0, 0, 0, -1, -2, 1, 2, 3])))
            actual = max(Decimal("0"), inv.quantity + diff)
            exp_qty = inv.quantity
            total_exp += exp_qty
            total_act += actual
            if actual > exp_qty: total_profit += actual - exp_qty
            if actual < exp_qty: total_loss += exp_qty - actual

            db.add(InventoryCheckItem(
                check_order_id=order.id,
                material_id=inv.material_id,
                location_id=inv.location_id or 1,
                expected_quantity=exp_qty,
                actual_quantity=actual,
                difference=actual - exp_qty,
                difference_reason="" if diff == 0 else (r"存放位置偏移" if diff > 0 else r"损耗未记录"),
                status="completed" if diff == 0 else "adjusted",
            ))

        order.expected_total = total_exp
        order.actual_total = total_act
        order.profit_total = total_profit
        order.loss_total = total_loss
        order.total_items = len(selected_invs)
    db.commit()
    print("  [OK] Created 10 inventory checks with items")


# ========== 12. 库存预警 ==========
def seed_alerts(db):
    # 预警配置
    if count_table(db, InventoryAlertConfig) == 0 or FORCE:
        if FORCE: clear_table(db, InventoryAlertConfig)
        mats = db.query(Material).all()
        for mat in mats[:15]:
            db.add(InventoryAlertConfig(
                material_id=mat.id,
                min_quantity=Decimal(str(rint(10, 50))),
                max_quantity=Decimal(str(rint(500, 2000))),
                is_enabled=True,
                alert_level=rchoice(["info", "warning", "critical"]),
                remark=f"{mat.name} 预警配置",
            ))
        db.commit()
        print("  [OK] Created 15 alert configs")

    # 预警记录
    if count_table(db, InventoryAlert) == 0 or FORCE:
        if FORCE: clear_table(db, InventoryAlert)
        invs = db.query(Inventory).filter(Inventory.quantity < 50).all()
        for idx, inv in enumerate(invs[:12]):
            loc = db.query(Location).filter(Location.id == inv.location_id).first()
            db.add(InventoryAlert(
                alert_no=f"ALERT-{idx+1:04d}",
                material_id=inv.material_id,
                location_id=inv.location_id,
                warehouse_id=loc.warehouse_id if loc else 1,
                current_quantity=inv.quantity,
                threshold_min=Decimal("30"),
                threshold_max=Decimal("1000"),
                alert_type=rchoice(["low_stock", "overstock", "expiry"]),
                alert_level=rchoice(["info", "warning", "critical"]),
                status=rchoice(["pending", "active", "resolved"]),
                handler_id=None,
                creator_id=1,
                remark="低于安全库存",
                created_at=datetime.utcnow() - rdays(rint(0, 15)),
            ))
        db.commit()
        print("  [OK] Created 12 inventory alerts")


# ========== 13. 库存台账 ==========
LEDGER_TYPES = [
    ("inbound", "入库"),
    ("outbound", "出库"),
    ("transfer_out", "调拨出库"),
    ("transfer_in", "调拨入库"),
    ("scrap", "报废出库"),
    ("return", "退货出库"),
    ("adjustment", "库存调整"),
    ("check_profit", "盘盈"),
    ("check_loss", "盘亏"),
]

def seed_inventory_ledger(db):
    if count_table(db, InventoryLedger) > 10 and not FORCE:
        print("  [SKIP] ledger entries exist")
        return
    if FORCE: clear_table(db, InventoryLedger)

    invs = db.query(Inventory).all()
    mats = {m.id: m for m in db.query(Material).all()}
    locs = {l.id: l for l in db.query(Location).all()}
    users = db.query(User).all()
    now = datetime.utcnow()

    # 先查当前最大ID
    max_id = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM inventory_ledger")).scalar()
    entries = []

    for inv in invs[:30]:
        mat = mats.get(inv.material_id)
        loc = locs.get(inv.location_id)
        if not mat or not loc:
            continue
        qty = float(inv.quantity)
        if qty <= 0:
            continue
        wh_id = loc.warehouse_id
        unit = mat.unit or "件"
        base_qty = Decimal(str(round(qty, 2)))

        # 初始入库
        max_id += 1
        entries.append(InventoryLedger(
            id=max_id,
            ledger_no=f"LEDGER-INIT-{max_id:05d}",
            material_id=inv.material_id, location_id=inv.location_id,
            warehouse_id=wh_id, business_type="inbound", business_id=0,
            business_no=f"INIT-{max_id:05d}",
            change_quantity=base_qty,
            before_quantity=Decimal("0"), after_quantity=base_qty,
            unit=unit, operator_id=rchoice(users).id,
            status="confirmed", remark="初始化库存",
            created_at=now - timedelta(days=90),
        ))

        # 随机出库
        for _ in range(rint(1, 3)):
            out_qty = Decimal(str(round(qty * random.uniform(0.05, 0.15), 1)))
            if out_qty <= 0 or out_qty >= base_qty:
                continue
            bt = rchoice(LEDGER_TYPES)
            max_id += 1
            entries.append(InventoryLedger(
                id=max_id,
                ledger_no=f"LEDGER-{max_id:05d}",
                material_id=inv.material_id, location_id=inv.location_id,
                warehouse_id=wh_id, business_type=bt[0], business_id=max_id,
                business_no=f"BUS-{max_id:05d}",
                change_quantity=-out_qty,
                before_quantity=base_qty, after_quantity=base_qty - out_qty,
                unit=unit, operator_id=rchoice(users).id,
                status="confirmed", remark=bt[1],
                created_at=now - rdays(rint(1, 60)),
            ))
            base_qty -= out_qty

    # 批量插入
    for e in entries:
        db.add(e)
    db.commit()
    print(f"  [OK] Created {len(entries)} ledger entries")


# ========== 14. 扫码入库会话 ==========
def seed_scan_sessions(db):
    if count_table(db, ScanInboundSession) > 0 and not FORCE:
        print("  [SKIP] scan sessions exist")
        return
    if FORCE: clear_table(db, ScanInboundSession)

    warehouses = db.query(Warehouse).all()
    users = db.query(User).all()
    now = datetime.utcnow()

    for i in range(5):
        wh = rchoice(warehouses)
        op = rchoice(users)
        status = rchoice(["active", "submitted", "cancelled"])
        db.add(ScanInboundSession(
            session_no=f"SCAN-{i+1:04d}",
            warehouse_id=wh.id,
            operator_id=op.id,
            total_items=rint(2, 8),
            status=status,
            created_at=now - rdays(rint(0, 30)),
        ))
    db.commit()
    print("  [OK] Created 5 scan inbound sessions")


# ========== 15. 通知 ==========
NOTIFICATION_TYPES = [
    ("system", "系统通知"),
    ("review", "审核通知"),
    ("execute", "执行通知"),
]

def seed_notifications(db):
    if count_table(db, Notification) > 0 and not FORCE:
        print("  [SKIP] notifications exist")
        return
    if FORCE: clear_table(db, Notification)

    users = db.query(User).all()
    now = datetime.utcnow()

    notifications_data = [
        # (用户角色, 标题, 内容, 类型, 是否已读, 天数前)
        ("warehouse_manager", "新入库单待审核", f"入库单 IN-{rint(10,99)} 待审核确认", "review", False, 0),
        ("warehouse_manager", "领料申请待审批", f"领料申请 REQ-{rint(10,99)} 待审批", "review", False, 0),
        ("warehouse_operator", "新出库任务", f"出库单 OUT-{rint(10,99)} 待执行出库", "execute", False, 0),
        ("receiving_inspector", "到货验收通知", f"入库单 IN-{rint(10,99)} 待到货验收", "review", False, 0),
        ("employee", "领料申请已审批", f"您的领料申请 REQ-{rint(10,99)} 已通过", "system", True, 2),
        ("warehouse_manager", "库存预警通知", "部分物料库存低于安全库存", "system", False, 0),
        ("procurement_officer", "采购申请待处理", f"采购申请 PR-{rint(10,99)} 待处理", "review", False, 0),
        ("finance", "采购申请待财务审核", f"采购申请 PR-{rint(10,99)} 待财务审核", "review", False, 0),
        ("team_leader", "领料申请已出库", f"领料申请 REQ-{rint(10,99)} 已完成出库", "system", True, 5),
        ("warehouse_manager", "盘点任务分配", f"盘点单 CHK-{rint(1,99)} 待执行盘点", "execute", False, 0),
        ("warehouse_operator", "调拨任务通知", f"调拨单 TF-{rint(10,99)} 待执行", "execute", False, 0),
        ("warehouse_manager", "退货单待审核", f"退货单 RET-{rint(10,99)} 待审核", "review", False, 1),
        ("super_admin", "系统维护通知", f"系统将于本周六凌晨2:00-4:00进行维护", "system", False, 0),
        ("warehouse_manager", "报废单待审核", f"报废单 SCRAP-{rint(10,99)} 待审核", "review", False, 0),
        ("employee", "领料申请已驳回", f"您提交的领料申请 REQ-{rint(10,99)} 被驳回", "system", True, 3),
    ]

    for role, title, content, ntype, is_read, days_ago in notifications_data:
        # 分配给合适的用户
        target_users = [u for u in users if u.role == role]
        if not target_users:
            continue
        target = rchoice(target_users)
        db.add(Notification(
            user_id=target.id,
            title=title,
            content=content,
            type=ntype,
            is_read=is_read,
            created_at=now - timedelta(days=days_ago, hours=rint(0, 12)),
        ))

    # 额外一些随机通知
    for i in range(20):
        target = rchoice(users)
        db.add(Notification(
            user_id=target.id,
            title=rchoice(["系统消息", "审批提醒", "库存提醒", "任务通知"]),
            content=f"测试通知 #{i+1} - {rchoice(['请及时处理', '有新任务', '已完成', '待确认'])}",
            type=rchoice(["system", "review", "execute"]),
            is_read=rbool(0.6),
            created_at=now - rdays(rint(0, 10)),
        ))

    db.commit()
    print("  [OK] Created notifications for all roles")


# ========== 16. 操作日志 ==========
LOG_ACTIONS = ["create", "update", "delete", "submit", "approve", "reject", "confirm", "cancel", "execute", "export", "sync", "print"]
LOG_MODULES = ["auth", "inbound", "outbound", "request", "procurement", "transfer", "scrap", "return", "inventory", "check", "alert", "material", "warehouse", "supplier", "system", "report", "nc"]

def seed_operation_logs(db):
    if count_table(db, OperationLog) > 20 and not FORCE:
        print("  [SKIP] operation logs exist")
        return
    if FORCE: clear_table(db, OperationLog)

    users = db.query(User).all()
    max_oid = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM operation_logs")).scalar()

    for i in range(80):
        max_oid += 1
        module = rchoice(LOG_MODULES)
        action = rchoice(LOG_ACTIONS)
        db.add(OperationLog(
            id=max_oid,
            user_id=rchoice(users).id,
            action=action,
            module=module,
            related_id=rint(1, 200),
            related_no=f"{module.upper()}-{i+1:04d}",
            details={"desc": f"操作{i+1}", "module": module, "action": action},
            ip_address=f"192.168.1.{rint(1, 254)}",
            created_at=datetime.utcnow() - rdays(rint(0, 45)) - rhours(rint(0, 8)),
        ))
    db.commit()
    print("  [OK] Created 80 operation logs (all modules)")


# ========== 17. NC同步记录 ==========
NC_TYPES = ["inbound", "outbound", "material", "request"]

def seed_nc_records(db):
    if count_table(db, NcSyncRecord) > 5 and not FORCE:
        print("  [SKIP] NC sync records exist")
        return
    if FORCE: clear_table(db, NcSyncRecord)

    for i in range(20):
        sync_type = rchoice(NC_TYPES)
        nc_code = f"NC-{rint(10000, 99999)}"
        db.add(NcSyncRecord(
            sync_type=sync_type,
            business_no=f"BUS-{i+1:04d}",
            business_id=rint(1, 200),
            nc_code=nc_code if rbool(0.7) else None,
            sync_status=rchoice(["success", "failed", "pending", "syncing"]),
            attempt_count=rint(0, 3),
            error_message="" if rbool(0.75) else "连接超时",
            synced_at=datetime.utcnow() - rdays(rint(0, 20)) if rbool(0.8) else None,
        ))
    db.commit()
    print("  [OK] Created 20 NC sync records")


# ========== 主函数 ==========
def main():
    db = SessionLocal()
    try:
        print("=" * 60)
        print("  全业务功能测试数据生成脚本")
        print("=" * 60)
        if FORCE:
            print("  [MODE] 强制重建模式")
        print()

        sections = [
            ("供应商", seed_suppliers),
            ("部门", seed_departments),
            ("入库单", seed_inbound_orders),
            ("出库单", seed_outbound_orders),
            ("领料申请", seed_requests),
            ("采购申请", seed_procurement_requests),
            ("调拨单", seed_transfer_orders),
            ("报废单", seed_scrap_orders),
            ("退货单", seed_return_orders),
            ("库内转移", seed_inventory_transfers),
            ("库存盘点", seed_inventory_checks),
            ("库存预警", seed_alerts),
            ("库存台账", seed_inventory_ledger),
            ("扫码入库会话", seed_scan_sessions),
            ("通知", seed_notifications),
            ("操作日志", seed_operation_logs),
            ("NC同步记录", seed_nc_records),
        ]

        for name, func in sections:
            print(f"\n--- {name} ---")
            try:
                func(db)
            except Exception as e:
                db.rollback()
                print(f"  [WARN] {name} 生成失败: {e}")
                import traceback
                traceback.print_exc()

        # 最终统计
        print("\n" + "=" * 60)
        print("  最终数据统计")
        print("=" * 60)
        tables = [
            ("users", User), ("departments", Department), ("suppliers", Supplier),
            ("warehouses", Warehouse), ("shelves", Shelf), ("locations", Location),
            ("material_categories", MaterialCategory), ("materials", Material),
            ("inventory", Inventory), ("inventory_ledger", InventoryLedger),
            ("inbound_orders", InboundOrder), ("outbound_orders", OutboundOrder), ("outbound_order_items", OutboundOrderItem),
            ("requests", Request), ("procurement_requests", ProcurementRequest),
            ("transfer_orders", TransferOrder), ("transfer_order_items", TransferOrderItem),
            ("scrap_orders", ScrapOrder), ("scrap_order_items", ScrapOrderItem),
            ("return_orders", ReturnOrder), ("return_order_items", ReturnOrderItem),
            ("inventory_checks", InventoryCheckOrder), ("inventory_check_items", InventoryCheckItem),
            ("inventory_transfers", InventoryTransfer),
            ("inventory_alert_configs", InventoryAlertConfig),
            ("inventory_alerts", InventoryAlert),
            ("scan_inbound_sessions", ScanInboundSession),
            ("notifications", Notification),
            ("operation_logs", OperationLog),
            ("nc_sync_records", NcSyncRecord),
            ("role_permissions", RolePermission),
        ]
        for name, model in tables:
            try:
                cnt = count_table(db, model)
                print(f"  {name}: {cnt}")
            except Exception:
                print(f"  {name}: <error>")

        print("\n  [OK] 全业务测试数据生成完成！")

    except Exception as e:
        db.rollback()
        print(f"\n  [FAIL] 脚本执行失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
