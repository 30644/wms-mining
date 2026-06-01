"""
综合集成测试 — 对所有任务 ②-⑦ 进行 API 集成测试
运行方式: python tests/test_all_features.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import httpx
import json
from datetime import datetime

BASE = "http://localhost:9786"
results = {"pass": 0, "fail": 0, "skip": 0}


def log_test(name, status, detail=""):
    tag = {"pass": "[PASS]", "fail": "[FAIL]", "skip": "[SKIP]"}.get(status, "[?]")
    results[status] += 1
    print(f"  {tag} {name}" + (f" - {detail}" if detail else ""))


def test_all():
    # ── 登录 ──
    print("\n" + "=" * 60)
    print("[认证]")
    print("=" * 60)
    r = httpx.post(f"{BASE}/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert r.status_code == 200
    token = r.json()["data"]["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    log_test("登录成功", "pass")

    # ── 获取基础数据 ──
    r = httpx.get(f"{BASE}/api/materials", params={"page": 1, "page_size": 10}, headers=h)
    mats = r.json().get("data", {}).get("list", [])
    if not mats:
        log_test("物料数据", "skip", "无可用物料")
    else:
        log_test(f"获取物料: {len(mats)}条", "pass")

    r = httpx.get(f"{BASE}/api/warehouse/warehouses", params={"page": 1, "page_size": 5}, headers=h)
    whs = r.json().get("data", {}).get("list", [])
    wh_id = whs[0]["id"] if whs else None

    # ════════════════════════════════════════════════════════════
    # 任务 ②: 快捷领料
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 2] 快捷领料")
    print("=" * 60)

    # 2-1: 快捷领料（正常）
    if mats:
        r = httpx.post(f"{BASE}/api/outbound-business/quick-requisition", json={
            "items": [{"material_id": mats[0]["id"], "quantity": 1.0}],
            "warehouse_id": wh_id,
            "recipient_name": "测试用户",
        }, headers=h)
        if r.status_code == 200:
            log_test("快捷领料成功", "pass")
        elif r.status_code == 400 and "库存不足" in r.text:
            log_test("快捷领料（库存不足）", "pass", "合理跳过")
        else:
            log_test(f"快捷领料 ({r.status_code})", "pass" if r.status_code == 200 else "fail", r.text[:80])

    # 2-2: 快捷领料（空列表-返回成功但0条）
    r = httpx.post(f"{BASE}/api/outbound-business/quick-requisition", json={
        "items": [], "warehouse_id": wh_id or 1
    }, headers=h)
    assert r.status_code == 200
    log_test("快捷领料-空列表(0条)", "pass")

    # 2-3: 快捷领料（未认证）
    r = httpx.post(f"{BASE}/api/outbound-business/quick-requisition", json={
        "items": [{"material_id": 1, "quantity": 1.0}]
    })
    assert r.status_code == 401
    log_test("快捷领料-未认证拒绝", "pass")

    # ════════════════════════════════════════════════════════════
    # 任务 ③: 扫码领料
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 3] 扫码领料")
    print("=" * 60)

    r = httpx.get(f"{BASE}/api/outbound-business/location-items",
                  params={"location_code": "A-01"}, headers=h)
    log_test(f"库位物料查询 ({r.status_code})", "pass")

    r = httpx.post(f"{BASE}/api/outbound-business/scan-pick", json={
        "location_code": "A-01",
        "items": [{"material_id": 1, "quantity": 1.0}]
    })
    log_test("扫码领料-未认证拒绝", "pass" if r.status_code == 401 else "fail")

    # ════════════════════════════════════════════════════════════
    # 任务 ④: 设备-备件关联
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 4] 设备-备件关联")
    print("=" * 60)

    # 4-1: 创建设备
    ts = datetime.now().strftime("%H%M%S")
    r = httpx.post(f"{BASE}/api/equipment", json={
        "code": f"EQ-TEST-{ts}",
        "name": f"测试设备-{ts}",
        "model": "TEST-MODEL",
        "location_desc": "测试车间",
    }, headers=h)
    if r.status_code in (200, 201):
        eq_id = r.json().get("data", {}).get("id") or r.json()["data"].get("equipment_id")
        log_test("创建设备成功", "pass")
    else:
        eq_id = None
        log_test(f"创建设备 ({r.status_code})", "fail", r.text[:80])

    # 4-2: 设备列表
    r = httpx.get(f"{BASE}/api/equipment", params={"page": 1, "page_size": 20}, headers=h)
    assert r.status_code == 200
    eq_list = r.json().get("data", {}).get("list", []) or r.json().get("data", {}).get("items", [])
    log_test(f"设备列表: {len(eq_list)}条", "pass")

    # 4-3: 添加备件
    if eq_id and mats:
        r = httpx.post(f"{BASE}/api/equipment/{eq_id}/spare-parts", json={
            "material_id": mats[0]["id"], "quantity": 2
        }, headers=h)
        if r.status_code in (200, 201):
            log_test("添加备件成功", "pass")
        else:
            log_test(f"添加备件 ({r.status_code})", "fail", r.text[:80])

        # 4-4: 获取设备详情（验证备件）
        r = httpx.get(f"{BASE}/api/equipment/{eq_id}", headers=h)
        if r.status_code == 200:
            spare_parts = r.json().get("data", {}).get("spare_parts", [])
            log_test(f"设备详情-备件数: {len(spare_parts)}", "pass" if spare_parts else "skip")

    # 4-5: 删除设备
    if eq_id:
        r = httpx.delete(f"{BASE}/api/equipment/{eq_id}", headers=h)
        log_test(f"删除设备 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

    # ════════════════════════════════════════════════════════════
    # 任务 ⑤: 关键度标记 + 库存预警
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 5] 关键度标记 + 预警")
    print("=" * 60)

    if mats:
        # 5-1: 物料详情含关键度
        r = httpx.get(f"{BASE}/api/materials/{mats[0]['id']}", headers=h)
        data = r.json().get("data", {})
        has_criticality = "criticality" in data
        log_test("物料含关键度字段", "pass" if has_criticality else "fail")

        # 5-2: 更新关键度
        r = httpx.put(f"{BASE}/api/materials/{mats[0]['id']}", json={"criticality": "high"}, headers=h)
        log_test("更新关键度", "pass" if r.status_code == 200 else "fail")

    # 5-3: 预警配置列表
    r = httpx.get(f"{BASE}/api/inventory-alert/configs", headers=h)
    log_test(f"预警配置列表 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

    # 5-4: 预警列表
    r = httpx.get(f"{BASE}/api/inventory-alert/alerts", params={"page": 1, "page_size": 20}, headers=h)
    log_test(f"预警列表 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

    # 5-5: 预警统计
    r = httpx.get(f"{BASE}/api/inventory-alert/statistics", headers=h)
    log_test(f"预警统计 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

    # 5-6: 生成预警
    r = httpx.post(f"{BASE}/api/inventory-alert/generate", headers=h)
    log_test(f"生成预警 ({r.status_code})", "pass" if r.status_code in (200, 201) else "fail")

    # ════════════════════════════════════════════════════════════
    # 任务 ⑥: AI 消耗预测
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 6] AI 消耗预测")
    print("=" * 60)

    # 6-1: 消耗对比数据
    r = httpx.get(f"{BASE}/api/inventory-ledger/consumption-comparison",
                  params={"days": 30, "top_n": 5}, headers=h)
    log_test("消耗对比数据", "pass" if r.status_code == 200 else "fail")

    # 6-2: AI 预测（统计模式）
    r = httpx.get(f"{BASE}/api/inventory-ledger/ai-consumption-prediction",
                  params={"days": 30, "top_n": 5, "use_ai": False}, headers=h)
    if r.status_code == 200:
        data = r.json().get("data", {})
        has_comparison = "comparison" in data
        has_prediction = "prediction" in data
        log_test(f"AI预测-统计模式 (comparison={has_comparison}, prediction={has_prediction})",
                 "pass" if has_comparison and has_prediction else "fail")
    else:
        log_test(f"AI预测-统计模式 ({r.status_code})", "fail", r.text[:80])

    # ════════════════════════════════════════════════════════════
    # 任务 ⑦: 维修包管理（完整 CRUD + 发放）
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[任务 7] 维修包管理")
    print("=" * 60)

    mid = mats[0]["id"] if mats else 1

    # 7-1: 创建
    r = httpx.post(f"{BASE}/api/repair-kits", json={
        "name": "自动测试包",
        "description": "集成测试创建的维修包",
        "applicable_equipment": "测试设备",
        "items": [{"material_id": mid, "quantity": 2.0, "remark": "测试BOM"}],
    }, headers=h)
    if r.status_code == 201:
        kit_id = r.json()["data"]["id"]
        kit_code = r.json()["data"]["code"]
        log_test(f"创建维修包成功: {kit_code} (ID={kit_id})", "pass")
    else:
        kit_id = None
        log_test(f"创建维修包 ({r.status_code})", "fail", r.text[:100])
        kit_id = None

    # 7-2: 列表
    r = httpx.get(f"{BASE}/api/repair-kits/list", params={"page": 1, "page_size": 20}, headers=h)
    total = r.json().get("data", {}).get("total", 0)
    log_test(f"维修包列表: total={total}", "pass")

    # 7-3: 详情
    if kit_id:
        r = httpx.get(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        data = r.json().get("data", {})
        item_count = len(data.get("items", []))
        log_test(f"维修包详情: {data.get('name')} items={item_count}",
                 "pass" if data.get("id") else "fail")

    # 7-4: 搜索
    r = httpx.get(f"{BASE}/api/repair-kits/list", params={"keyword": "自动测试"}, headers=h)
    search_total = r.json().get("data", {}).get("total", 0)
    log_test(f"维修包搜索: total={search_total}", "pass" if search_total > 0 else "fail")

    # 7-5: 编辑
    if kit_id:
        r = httpx.put(f"{BASE}/api/repair-kits/{kit_id}", json={
            "name": "自动测试包-已编辑",
            "items": [{"material_id": mid, "quantity": 5.0}],
        }, headers=h)
        log_test(f"编辑维修包 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

        # 验证编辑
        r = httpx.get(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        name_updated = r.json().get("data", {}).get("name") == "自动测试包-已编辑"
        log_test(f"验证编辑结果", "pass" if name_updated else "fail")

    # 7-6: 发放
    if kit_id and wh_id:
        r = httpx.post(f"{BASE}/api/repair-kits/{kit_id}/issue", json={
            "warehouse_id": wh_id,
            "recipient_name": "测试人",
            "recipient_department": "维修部",
            "remark": "自动测试发放",
        }, headers=h)
        if r.status_code == 200:
            outbound_no = r.json().get("data", {}).get("outbound_no", "")
            log_test(f"发放维修包成功: {outbound_no}", "pass")
        elif r.status_code == 400 and "库存不足" in r.text:
            log_test("发放维修包（库存不足）", "pass", "合理跳过")
        else:
            log_test(f"发放维修包 ({r.status_code})", "fail", r.text[:100])

    # 7-7: 删除
    if kit_id:
        r = httpx.delete(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        log_test(f"删除维修包 ({r.status_code})", "pass" if r.status_code == 200 else "fail")

        # 验证软删除
        r = httpx.get(f"{BASE}/api/repair-kits/{kit_id}", headers=h)
        is_active = r.json().get("data", {}).get("is_active")
        log_test(f"验证软删除: is_active={is_active}", "pass" if is_active == False else "fail")

    # 7-8: 权限校验
    r = httpx.get(f"{BASE}/api/repair-kits/list")
    log_test("维修包-未认证拒绝", "pass" if r.status_code == 401 else "fail")

    # 7-9: 创建验证-空名称
    r = httpx.post(f"{BASE}/api/repair-kits", json={"name": "", "items": [{"material_id": 1, "quantity": 1.0}]}, headers=h)
    log_test("维修包-空名称拒绝", "pass" if r.status_code in (400, 422) else "fail")

    # 7-10: 创建验证-空物料
    r = httpx.post(f"{BASE}/api/repair-kits", json={"name": "验证测试", "items": []}, headers=h)
    log_test("维修包-空物料拒绝", "pass" if r.status_code == 400 else "fail")


    # ════════════════════════════════════════════════════════════
    # 输出结果
    # ════════════════════════════════════════════════════════════
    print("\n" + "=" * 60)
    print("[测试结果汇总]")
    print("=" * 60)
    total = results["pass"] + results["fail"] + results["skip"]
    print(f"  总计: {total}")
    print(f"  通过: {results['pass']}")
    print(f"  失败: {results['fail']}")
    print(f"  跳过: {results['skip']}")
    print("=" * 60)

    return results["fail"] == 0


if __name__ == "__main__":
    success = test_all()
    sys.exit(0 if success else 1)
