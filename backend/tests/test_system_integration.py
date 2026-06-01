"""
全系统集成测试 — 覆盖所有业务模块
涵盖: 认证、物料、仓库、入库、出库、库存、领料申请、
盘点、预警、台账、调拨、报废、退货、供应商、部门、
用户、采购、设备、维修包、报表、NC同步、审批

运行: cd backend && python tests/test_system_integration.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import httpx
import json
from datetime import datetime

BASE = "http://localhost:9786"
stats = {"pass": 0, "fail": 0, "skip": 0}
tests_run = []


def T(name, status="pass", detail=""):
    stats[status] += 1
    tag = {"pass": "[PASS]", "fail": "[FAIL]", "skip": "[SKIP]"}.get(status, "[?]")
    line = f"  {tag} {name}"
    if detail:
        line += f" - {detail}"
    print(line)
    tests_run.append((name, status, detail))
    return status == "pass"


def check(name, ok, detail=""):
    return T(name, "pass" if ok else "fail", detail)


def safe_json(r):
    try:
        return r.json()
    except Exception:
        return {}


# ── 登录 ──
print("=" * 60)
print("  [1] 认证模块")
print("=" * 60)
r = httpx.post(f"{BASE}/api/auth/login", json={"username": "admin", "password": "admin123"})
assert r.status_code == 200, "Login failed"
token = r.json()["data"]["access_token"]
h = {"Authorization": f"Bearer {token}"}
T("用户登录", "pass")

r = httpx.get(f"{BASE}/api/auth/me", headers=h)
check("获取当前用户", r.status_code == 200, safe_json(r).get("data", {}).get("username", ""))

r = httpx.post(f"{BASE}/api/auth/verify-password", json={"password": "admin123"}, headers=h)
check("验证密码正确", r.status_code == 200)

r = httpx.post(f"{BASE}/api/auth/verify-password", json={"password": "wrong"}, headers=h)
check("验证密码错误", safe_json(r).get("data", {}).get("valid") == False, f"valid=false")

r = httpx.get(f"{BASE}/api/auth/me")
check("未认证拒绝", r.status_code == 401)


# ── 物料管理 ──
print("\n" + "=" * 60)
print("  [2] 物料管理")
print("=" * 60)

# 物料分类
r = httpx.post(f"{BASE}/api/materials/categories", json={
    "name": f"测试分类-{datetime.now().strftime('%H%M%S')}",
    "code": f"TC{datetime.now().strftime('%H%M')}",
    "is_active": True,
}, headers=h)
cat_ok = r.status_code in (200, 201)
cat_id = safe_json(r).get("data", {}).get("id") if cat_ok else None
check("创建物料分类", cat_ok, f"id={cat_id}")

r = httpx.get(f"{BASE}/api/materials/categories", headers=h)
check("获取分类列表", r.status_code == 200)

# 创建物料
mat_payload = {
    "name": f"集成测试物料-{datetime.now().strftime('%H%M%S')}",
    "code": f"IT-{datetime.now().strftime('%H%M')}",
    "category_id": cat_id or 1,
    "specification": "A100",
    "model": "M100",
    "unit": "个",
    "safety_stock": 10,
    "criticality": "medium",
}
r = httpx.post(f"{BASE}/api/materials", json=mat_payload, headers=h)
mat_ok = r.status_code in (200, 201)
mat_id = safe_json(r).get("data", {}).get("id") if mat_ok else None
check("创建物料", mat_ok, f"id={mat_id}")

r = httpx.get(f"{BASE}/api/materials", params={"page": 1, "page_size": 10}, headers=h)
check("物料列表", r.status_code == 200)

if mat_id:
    r = httpx.get(f"{BASE}/api/materials/{mat_id}", headers=h)
    check("物料详情", r.status_code == 200)

    r = httpx.put(f"{BASE}/api/materials/{mat_id}", json={"criticality": "high"}, headers=h)
    check("更新物料关键度", r.status_code == 200)

    r = httpx.get(f"{BASE}/api/materials/{mat_id}", headers=h)
    check("验证关键度更新", safe_json(r).get("data", {}).get("criticality") == "high")

# 获取两个物料ID用于后续测试
r = httpx.get(f"{BASE}/api/materials", params={"page": 1, "page_size": 5}, headers=h)
all_mats = safe_json(r).get("data", {}).get("list", [])
mid1 = all_mats[0]["id"] if len(all_mats) > 0 else None
mid2 = all_mats[1]["id"] if len(all_mats) > 1 else None

# 搜索
if mat_payload.get("code"):
    r = httpx.get(f"{BASE}/api/materials", params={"search": mat_payload["code"]}, headers=h)
    check("物料搜索", r.status_code == 200 and safe_json(r).get("data", {}).get("total", 0) > 0)

# 按关键度筛选
r = httpx.get(f"{BASE}/api/materials", params={"criticality": "high"}, headers=h)
check("关键度筛选", r.status_code == 200)


# ── 仓库管理 ──
print("\n" + "=" * 60)
print("  [3] 仓库管理")
print("=" * 60)

r = httpx.post(f"{BASE}/api/warehouse", json={
    "name": f"测试仓库-{datetime.now().strftime('%H%M%S')}",
    "code": f"WH-{datetime.now().strftime('%H%M')}",
}, headers=h)
wh_ok = r.status_code in (200, 201)
wh_id = safe_json(r).get("data", {}).get("id") if wh_ok else None
# 获取已有仓库
r = httpx.get(f"{BASE}/api/warehouse/warehouses", params={"page": 1, "page_size": 10}, headers=h)
warehouses = safe_json(r).get("data", {}).get("list", []) or safe_json(r).get("list", [])
wh_id = wh_id or (warehouses[0]["id"] if warehouses else None)
check("仓库列表", r.status_code == 200, f"仓库数={len(warehouses)}")

# 库位管理
r = httpx.get(f"{BASE}/api/warehouse/locations", params={"warehouse_id": wh_id, "page": 1, "page_size": 10}, headers=h)
check("库位列表", r.status_code == 200)

# 物料分布
r = httpx.get(f"{BASE}/api/warehouse/material-distribution", params={"warehouse_id": wh_id}, headers=h)
check("物料分布", r.status_code == 200)


# ── 入库管理 ──
print("\n" + "=" * 60)
print("  [4] 入库管理")
print("=" * 60)

if mid1 and wh_id:
    inbound_payload = {
        "inbound_type": "purchase",
        "material_id": mid1,
        "material_name_text": all_mats[0].get("name", "测试物料"),
        "specification_text": "A100",
        "unit_text": "个",
        "quantity": 100,
        "warehouse_id": wh_id,
        "save_as_draft": True,
    }
    r = httpx.post(f"{BASE}/api/inbound-business/orders", json=inbound_payload, headers=h)
    inbound_ok = r.status_code in (200, 201)
    inbound_id = safe_json(r).get("data", {}).get("id")
    inbound_no = safe_json(r).get("data", {}).get("order_no") or safe_json(r).get("data", {}).get("inbound_no")
    check("创建入库单(草稿)", inbound_ok, f"id={inbound_id}")

    if inbound_id:
        # 提交
        r = httpx.post(f"{BASE}/api/inbound-business/orders/{inbound_id}/submit", headers=h)
        check("提交入库单", r.status_code == 200)

        # 收货审核
        r = httpx.post(f"{BASE}/api/inbound-business/orders/{inbound_id}/receiving-review",
                       json={"action": "approve", "comment": "审核通过"}, headers=h)
        check("收货审核", r.status_code == 200)

        # 执行入库
        r = httpx.post(f"{BASE}/api/inbound-business/orders/{inbound_id}/warehouse-confirm",
                       json={"comment": "已入库"}, headers=h)
        check("执行入库", r.status_code == 200)

    # 入库单列表
    r = httpx.get(f"{BASE}/api/inbound-business/orders", params={"page": 1, "page_size": 10}, headers=h)
    check("入库单列表", r.status_code == 200, f"total={safe_json(r).get('data',{}).get('total',0)}")


# ── 库存查询 ──
print("\n" + "=" * 60)
print("  [5] 库存管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/inventory/query", params={"page": 1, "page_size": 10}, headers=h)
check("库存查询", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory/summary", headers=h)
check("库存汇总", r.status_code == 200)

if mid1:
    r = httpx.get(f"{BASE}/api/inventory/material/{mid1}/stock-summary", headers=h)
    check("物料库存汇总", r.status_code == 200)


# ── 领料申请 ──
print("\n" + "=" * 60)
print("  [6] 领料申请")
print("=" * 60)

if mid1:
    req_payload = {"material_id": mid1, "quantity": 5, "reason": "集成测试"}
    r = httpx.post(f"{BASE}/api/requests/material-requests", json=req_payload, headers=h)
    req_ok = r.status_code in (200, 201)
    req_id = safe_json(r).get("data", {}).get("id")
    check("创建领料申请", req_ok, f"id={req_id}")

    if req_id:
        r = httpx.post(f"{BASE}/api/requests/material-requests/{req_id}/submit", headers=h)
        check("提交领料申请", r.status_code == 200)

    r = httpx.get(f"{BASE}/api/requests/material-requests", params={"page": 1, "page_size": 10}, headers=h)
    check("领料申请列表", r.status_code == 200)


# ── 出库管理 ──
print("\n" + "=" * 60)
print("  [7] 出库管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/outbound-business/orders", params={"page": 1, "page_size": 10}, headers=h)
check("出库单列表", r.status_code == 200)

if mid1:
    r = httpx.get(f"{BASE}/api/outbound-business/fifo-recommend",
                  params={"material_id": mid1, "quantity": 1}, headers=h)
    check("FIFO推荐", r.status_code in (200, 400))

    r = httpx.get(f"{BASE}/api/outbound-business/frequent-materials", params={"limit": 10}, headers=h)
    check("常用物料", r.status_code == 200)

    # 快捷领料
    r = httpx.post(f"{BASE}/api/outbound-business/quick-requisition", json={
        "items": [{"material_id": mid1, "quantity": 1}],
        "recipient_name": "测试",
    }, headers=h)
    check("快捷领料", r.status_code in (200, 400))


# ── 库存盘点 ──
print("\n" + "=" * 60)
print("  [8] 库存盘点")
print("=" * 60)

r = httpx.get(f"{BASE}/api/inventory-check/types", headers=h)
check("盘点类型枚举", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-check/statuses", headers=h)
check("盘点状态枚举", r.status_code == 200)

if wh_id:
    r = httpx.post(f"{BASE}/api/inventory-check/orders", json={
        "check_type": "full",
        "warehouse_id": wh_id,
        "check_date": datetime.now().strftime("%Y-%m-%d"),
        "remark": "集成测试盘点",
    }, headers=h)
    check_ok = r.status_code in (200, 201)
    check_id = safe_json(r).get("data", {}).get("id")
    check("创建盘点单", check_ok, f"id={check_id}")

    r = httpx.get(f"{BASE}/api/inventory-check/orders", params={"page": 1, "page_size": 10}, headers=h)
    check("盘点单列表", r.status_code == 200)


# ── 库存预警 ──
print("\n" + "=" * 60)
print("  [9] 库存预警")
print("=" * 60)

r = httpx.get(f"{BASE}/api/inventory-alert/configs", headers=h)
check("预警配置列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-alert/alert-types", headers=h)
check("预警类型枚举", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-alert/alert-levels", headers=h)
check("预警级别枚举", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-alert/alerts", params={"page": 1, "page_size": 10}, headers=h)
check("预警列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-alert/statistics", headers=h)
check("预警统计", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-alert/replenishment-suggestions", headers=h)
check("补货建议", r.status_code in (200, 404))

r = httpx.post(f"{BASE}/api/inventory-alert/generate", headers=h)
check("生成预警", r.status_code in (200, 201))

if mid1 and wh_id:
    r = httpx.post(f"{BASE}/api/inventory-alert/configs", json={
        "material_id": mid1, "warehouse_id": wh_id,
        "min_quantity": 5, "alert_level": "low", "is_enabled": True,
    }, headers=h)
    check("创建预警配置", r.status_code in (200, 201))


# ── 库存台账 ──
print("\n" + "=" * 60)
print("  [10] 库存台账")
print("=" * 60)

r = httpx.get(f"{BASE}/api/inventory-ledger/records", params={"page": 1, "page_size": 10}, headers=h)
check("台账记录列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-ledger/summary", headers=h)
check("台账汇总", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-ledger/ledger-types", headers=h)
check("台账类型枚举", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-ledger/ledger-statuses", headers=h)
check("台账状态枚举", r.status_code == 200)

r = httpx.get(f"{BASE}/api/inventory-ledger/doc-types", headers=h)
check("单据类型枚举", r.status_code == 200)

if mid1:
    r = httpx.get(f"{BASE}/api/inventory-ledger/material/{mid1}/trace", params={"page": 1, "page_size": 10}, headers=h)
    check("物料追溯", r.status_code == 200)

    r = httpx.get(f"{BASE}/api/inventory-ledger/trend",
                  params={"material_id": mid1, "start_date": "2026-01-01", "end_date": "2026-12-31", "group_by": "month"},
                  headers=h)
    check("库存趋势", r.status_code == 200)

# 消耗对比
r = httpx.get(f"{BASE}/api/inventory-ledger/consumption-comparison",
              params={"days": 30, "top_n": 5}, headers=h)
check("消耗对比", r.status_code == 200)


# ── 调拨管理 ──
print("\n" + "=" * 60)
print("  [11] 调拨管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/transfer/list", params={"page": 1, "page_size": 10}, headers=h)
check("调拨单列表", r.status_code == 200)

if wh_id and len(warehouses) > 1:
    to_wh = warehouses[1]["id"] if warehouses[1]["id"] != wh_id else warehouses[0]["id"]
    r = httpx.post(f"{BASE}/api/transfer", json={
        "from_warehouse_id": wh_id, "to_warehouse_id": to_wh,
        "reason": "集成测试调拨",
        "items": [{"material_id": mid1 or 1, "quantity": 1}],
    }, headers=h)
    tf_ok = r.status_code in (200, 201)
    tf_id = safe_json(r).get("data", {}).get("id") or safe_json(r).get("data", {}).get("transfer_id")
    check("创建调拨单", tf_ok, f"id={tf_id}")

    if tf_id:
        r = httpx.post(f"{BASE}/api/transfer/{tf_id}/submit", headers=h)
        check("提交调拨单", r.status_code == 200)


# ── 报废管理 ──
print("\n" + "=" * 60)
print("  [12] 报废管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/scrap/list", params={"page": 1, "page_size": 10}, headers=h)
check("报废单列表", r.status_code == 200)

if wh_id:
    r = httpx.post(f"{BASE}/api/scrap", json={
        "warehouse_id": wh_id,
        "scrap_date": datetime.now().strftime("%Y-%m-%d"),
        "reason": "集成测试报废",
        "items": [{"material_id": mid1 or 1, "quantity": 1, "unit_price": 0}],
    }, headers=h)
    sc_ok = r.status_code in (200, 201)
    sc_id = safe_json(r).get("data", {}).get("id")
    check("创建报废单", sc_ok, f"id={sc_id}")

    if sc_id:
        r = httpx.post(f"{BASE}/api/scrap/{sc_id}/submit", headers=h)
        check("提交报废单", r.status_code == 200)


# ── 退货管理 ──
print("\n" + "=" * 60)
print("  [13] 退货管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/return/list", params={"page": 1, "page_size": 10}, headers=h)
check("退货单列表", r.status_code == 200)

# 获取供应商
r = httpx.get(f"{BASE}/api/supplier/list", params={"page": 1, "page_size": 5}, headers=h)
suppliers = safe_json(r).get("data", {}).get("list", []) or safe_json(r).get("list", [])
sup_id = suppliers[0]["id"] if suppliers else None

if wh_id and sup_id:
    r = httpx.post(f"{BASE}/api/return", json={
        "supplier_id": sup_id, "warehouse_id": wh_id,
        "return_date": datetime.now().strftime("%Y-%m-%d"),
        "reason": "集成测试退货",
        "items": [{"material_id": mid1 or 1, "quantity": 1}],
    }, headers=h)
    ret_ok = r.status_code in (200, 201)
    ret_id = safe_json(r).get("data", {}).get("id")
    check("创建退货单", ret_ok, f"id={ret_id}")


# ── 供应商管理 ──
print("\n" + "=" * 60)
print("  [14] 供应商管理")
print("=" * 60)

sup_name = f"测试供应商-{datetime.now().strftime('%H%M%S')}"
r = httpx.post(f"{BASE}/api/supplier", json={
    "supplier_name": sup_name,
    "contact": "张三", "phone": "13800138000",
}, headers=h)
sup_ok = r.status_code in (200, 201)
sup_id2 = safe_json(r).get("data", {}).get("id")
check("创建供应商", sup_ok, f"id={sup_id2}")

if sup_id2:
    r = httpx.get(f"{BASE}/api/supplier/{sup_id2}", headers=h)
    check("供应商详情", r.status_code == 200)

    r = httpx.put(f"{BASE}/api/supplier/{sup_id2}", json={
        "supplier_name": sup_name,
        "contact": "李四",
    }, headers=h)
    check("更新供应商", r.status_code == 200)

r = httpx.get(f"{BASE}/api/supplier/list", params={"page": 1, "page_size": 10}, headers=h)
check("供应商列表", r.status_code == 200)

# 供应商评估
if sup_id2:
    r = httpx.post(f"{BASE}/api/supplier-evaluation/create", json={
        "supplier_id": sup_id2, "score": 85,
        "quality_score": 80, "delivery_score": 90,
        "price_score": 85, "service_score": 85,
        "evaluation_period": datetime.now().strftime("%Y-%m"),
    }, headers=h)
    check("创建供应商评估", r.status_code in (200, 201))

    r = httpx.get(f"{BASE}/api/supplier-evaluation/list", params={"page": 1, "page_size": 10}, headers=h)
    check("供应商评估列表", r.status_code == 200)

    r = httpx.get(f"{BASE}/api/supplier-evaluation/avg-score", params={"supplier_id": sup_id2}, headers=h)
    check("供应商平均分", r.status_code == 200)


# ── 部门管理 ──
print("\n" + "=" * 60)
print("  [15] 部门管理")
print("=" * 60)

r = httpx.post(f"{BASE}/api/department", json={
    "name": f"测试部门-{datetime.now().strftime('%H%M%S')}",
    "code": f"D{datetime.now().strftime('%H%M')}",
}, headers=h)
dep_ok = r.status_code in (200, 201)
dep_id = safe_json(r).get("data", {}).get("id")
check("创建部门", dep_ok, f"id={dep_id}")

if dep_id:
    r = httpx.put(f"{BASE}/api/department/{dep_id}", json={"leader": "王厂长"}, headers=h)
    check("更新部门", r.status_code == 200)

r = httpx.get(f"{BASE}/api/department/list", headers=h)
check("部门列表", r.status_code == 200)


# ── 用户管理 ──
print("\n" + "=" * 60)
print("  [16] 用户管理")
print("=" * 60)

r = httpx.get(f"{BASE}/api/users", params={"page": 1, "page_size": 10}, headers=h)
check("用户列表", r.status_code == 200, f"total={safe_json(r).get('data',{}).get('total',0)}")

r = httpx.get(f"{BASE}/api/users/roles", headers=h)
check("角色列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/users/permissions", headers=h)
check("权限列表", r.status_code == 200)


# ── 采购清单 ──
print("\n" + "=" * 60)
print("  [17] 采购清单")
print("=" * 60)

r = httpx.get(f"{BASE}/api/purchases", params={"page": 1, "page_size": 10}, headers=h)
check("采购列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/purchase-statuses", headers=h)
check("采购状态枚举", r.status_code == 200)

if mid1 and wh_id:
    r = httpx.post(f"{BASE}/api/purchases", json={
        "material_id": mid1,
        "material_name": all_mats[0].get("name", "物料A"),
        "material_spec": "A100",
        "material_unit": "个",
        "warehouse_id": wh_id,
        "quantity": 50,
        "remark": "集成测试采购",
    }, headers=h)
    pur_ok = r.status_code in (200, 201)
    pur_id = safe_json(r).get("data", {}).get("id")
    check("创建采购清单", pur_ok, f"id={pur_id}")


# ── 设备管理 ──
print("\n" + "=" * 60)
print("  [18] 设备管理")
print("=" * 60)

ts = datetime.now().strftime("%H%M%S")
r = httpx.post(f"{BASE}/api/equipment", json={
    "code": f"EQ-SYS-{ts}", "name": f"系统测试设备-{ts}",
    "model": "SYS-100", "location_desc": "测试车间",
}, headers=h)
eq_ok = r.status_code in (200, 201)
eq_id = safe_json(r).get("data", {}).get("id")
check("创建设备", eq_ok, f"id={eq_id}")

r = httpx.get(f"{BASE}/api/equipment", params={"page": 1, "page_size": 10}, headers=h)
check("设备列表", r.status_code == 200)

if eq_id and mid1:
    r = httpx.post(f"{BASE}/api/equipment/{eq_id}/spare-parts", json={
        "material_id": mid1, "quantity": 2,
    }, headers=h)
    check("添加备件", r.status_code in (200, 201))

    r = httpx.get(f"{BASE}/api/equipment/{eq_id}", headers=h)
    data = safe_json(r).get("data", {})
    parts = data.get("spare_parts", []) or data.get("items", [])
    check("设备详情含备件", r.status_code == 200 and len(parts) > 0, f"备件数={len(parts)}")


# ── 维修包管理 ──
print("\n" + "=" * 60)
print("  [19] 维修包管理")
print("=" * 60)

if mid1:
    r = httpx.post(f"{BASE}/api/repair-kits", json={
        "name": f"系统测试包-{ts}",
        "applicable_equipment": "测试设备",
        "items": [{"material_id": mid1, "quantity": 2}],
    }, headers=h)
    kit_ok = r.status_code == 201
    kit_id = safe_json(r).get("data", {}).get("id")
    check("创建维修包", kit_ok, f"id={kit_id}")

    if kit_id:
        r = httpx.get(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        check("维修包详情", r.status_code == 200)

        r = httpx.put(f"{BASE}/api/repair-kits/{kit_id}", json={
            "name": f"系统测试包-已编辑-{ts}",
        }, headers=h)
        check("编辑维修包", r.status_code == 200)

        r = httpx.delete(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        check("删除维修包", r.status_code == 200)

    r = httpx.get(f"{BASE}/api/repair-kits/list", params={"page": 1, "page_size": 10}, headers=h)
    check("维修包列表", r.status_code == 200)

    # 权限校验
    r = httpx.get(f"{BASE}/api/repair-kits/list")
    check("维修包-未认证拒绝", r.status_code == 401)


# ── 报表 ──
print("\n" + "=" * 60)
print("  [20] 报表分析")
print("=" * 60)

r = httpx.get(f"{BASE}/api/report/slow-moving", params={"days": 90}, headers=h)
check("呆滞物料报表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/report/turnover", params={"period_days": 30}, headers=h)
check("周转率报表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/report/inventory-age", headers=h)
check("库龄分析报表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/report/reconciliation", headers=h)
check("数据对账报表", r.status_code == 200)

if mid1:
    r = httpx.get(f"{BASE}/api/report/turnover/{mid1}", params={"period_days": 30}, headers=h)
    check("单物料周转率", r.status_code == 200)


# ── NC同步 ──
print("\n" + "=" * 60)
print("  [21] NC同步")
print("=" * 60)

r = httpx.get(f"{BASE}/api/nc/config", headers=h)
check("NC配置查询", r.status_code in (200, 404))

r = httpx.get(f"{BASE}/api/nc/sync-log", params={"page": 1, "page_size": 10}, headers=h)
check("NC同步日志", r.status_code == 200)

r = httpx.get(f"{BASE}/api/nc/sync-stats", headers=h)
check("NC同步统计", r.status_code == 200)


# ── 审批中心 ──
print("\n" + "=" * 60)
print("  [22] 审批中心")
print("=" * 60)

r = httpx.get(f"{BASE}/api/approval/list", params={"page": 1, "size": 10}, headers=h)
check("审批列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/approval/pending", params={"page": 1, "size": 10}, headers=h)
check("待审批列表", r.status_code == 200)

r = httpx.get(f"{BASE}/api/approval/my", params={"page": 1, "size": 10}, headers=h)
check("我的审批", r.status_code == 200)


# ── AI消耗预测 ──
print("\n" + "=" * 60)
print("  [23] AI消耗预测")
print("=" * 60)

r = httpx.get(f"{BASE}/api/inventory-ledger/ai-consumption-prediction",
              params={"days": 30, "top_n": 5, "use_ai": False}, headers=h)
if r.status_code == 200:
    d = safe_json(r).get("data", {})
    check("AI预测(统计模式)", "comparison" in d and "prediction" in d)
else:
    T("AI预测(统计模式)", "skip", safe_json(r).get("message", ""))


# ── 前端资源验证 ──
print("\n" + "=" * 60)
print("  [24] 前端资源验证")
print("=" * 60)

frontend_root = "D:/矿山智能仓储/warehouse-management-system/web-admin/src"
checks = [
    ("维修包列表页", f"{frontend_root}/views/repair_kit/RepairKitList.vue"),
    ("维修包创建页", f"{frontend_root}/views/repair_kit/RepairKitCreate.vue"),
    ("API服务", f"{frontend_root}/api/services.js"),
    ("路由配置", f"{frontend_root}/router/index.js"),
    ("权限配置", f"{frontend_root}/config/permissions.js"),
]
for label, path in checks:
    check(f"存在: {label}", os.path.exists(path))


# ════════════════════════════════════════════════════════════════
# 汇总
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("  [测试结果汇总]")
print("=" * 60)
total = stats["pass"] + stats["fail"] + stats["skip"]
print(f"  总计: {total}")
print(f"  通过: {stats['pass']}")
print(f"  失败: {stats['fail']}")
print(f"  跳过: {stats['skip']}")
print(f"  通过率: {stats['pass']/total*100:.1f}%")
print("=" * 60)

if stats["fail"] > 0:
    print("\n  失败项:")
    for name, status, detail in tests_run:
        if status == "fail":
            print(f"    [FAIL] {name} - {detail}")

sys.exit(0 if stats["fail"] == 0 else 1)
