#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Seed basic data: users, warehouses, shelves, locations, materials, categories.
Run BEFORE seed_all_data.py
"""
import sys, os
from decimal import Decimal
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import (
    User, Warehouse, Shelf, Location, MaterialCategory, Material,
)
from app.utils.auth import get_password_hash
from app.config import SYSTEM_ROLES

db = SessionLocal()

def seed_users():
    if db.query(User).count() > 0:
        print("  [SKIP] users exist")
        return
    users_data = [
        {"username": "admin", "password": "Admin@123456", "real_name": "系统管理员", "department": "管理部", "role": "super_admin", "is_active": True},
        {"username": "admin1", "password": "Admin123456", "real_name": "管理员1", "department": "管理部", "role": "super_admin", "is_active": True},
        {"username": "leader1", "password": "Admin123456", "real_name": "王领导", "department": "管理部", "role": "warehouse_manager", "is_active": True},
        {"username": "leader2", "password": "Admin123456", "real_name": "张领导", "department": "管理部", "role": "warehouse_manager", "is_active": True},
        {"username": "operator1", "password": "Admin123456", "real_name": "李库管", "department": "仓储物流部", "role": "warehouse_operator", "is_active": True},
        {"username": "operator2", "password": "Admin123456", "real_name": "赵库管", "department": "仓储物流部", "role": "warehouse_operator", "is_active": True},
        {"username": "buyer1", "password": "Admin123456", "real_name": "刘采购", "department": "采购部", "role": "procurement_officer", "is_active": True},
        {"username": "buyer2", "password": "Admin123456", "real_name": "陈采购", "department": "采购部", "role": "procurement_officer", "is_active": True},
        {"username": "tech1", "password": "Admin123456", "real_name": "周技术", "department": "技术部", "role": "technical_officer", "is_active": True},
        {"username": "tech2", "password": "Admin123456", "real_name": "吴技术", "department": "技术部", "role": "technical_officer", "is_active": True},
        {"username": "finance1", "password": "Admin123456", "real_name": "郑财务", "department": "财务部", "role": "finance", "is_active": True},
        {"username": "finance2", "password": "Admin123456", "real_name": "冯财务", "department": "财务部", "role": "finance", "is_active": True},
        {"username": "inspector1", "password": "Admin123456", "real_name": "蒋审核", "department": "质检部", "role": "receiving_inspector", "is_active": True},
        {"username": "teamlead1", "password": "Admin123456", "real_name": "沈班长", "department": "采矿部", "role": "team_leader", "is_active": True},
        {"username": "teamlead2", "password": "Admin123456", "real_name": "韩班长", "department": "选矿部", "role": "team_leader", "is_active": True},
        {"username": "emp1", "password": "Admin123456", "real_name": "杨员工", "department": "采矿部", "role": "employee", "is_active": True},
        {"username": "emp2", "password": "Admin123456", "real_name": "朱员工", "department": "选矿部", "role": "employee", "is_active": True},
        {"username": "emp3", "password": "Admin123456", "real_name": "马员工", "department": "采矿部", "role": "employee", "is_active": True},
        {"username": "deptleader1", "password": "Admin123456", "real_name": "林部长", "department": "采矿部", "role": "department_leader", "is_active": True},
        {"username": "deptleader2", "password": "Admin123456", "real_name": "徐部长", "department": "选矿部", "role": "department_leader", "is_active": True},
        {"username": "viewer1", "password": "Admin123456", "real_name": "胡查看", "department": "管理部", "role": "viewer", "is_active": True},
    ]
    for u in users_data:
        db.add(User(
            username=u["username"],
            hashed_password=get_password_hash(u["password"]),
            real_name=u["real_name"],
            department=u["department"],
            role=u["role"],
            is_active=u["is_active"],
        ))
    db.commit()
    print(f"  [OK] Created {len(users_data)} users")

def seed_production_users():
    """为生产部门添加测试用户（独立执行，不缺省会跳过已有用户）"""
    production_users = [
        # 破碎部
        {"username": "ps_emp", "password": "Admin123456", "real_name": "破碎小张", "department": "破碎", "role": "employee", "is_active": True},
        {"username": "ps_lead", "password": "Admin123456", "real_name": "破碎班长王", "department": "破碎", "role": "team_leader", "is_active": True},
        {"username": "ps_dept", "password": "Admin123456", "real_name": "破碎主任刘", "department": "破碎", "role": "department_leader", "is_active": True},
        # 重介部
        {"username": "zj_emp", "password": "Admin123456", "real_name": "重介小李", "department": "重介", "role": "employee", "is_active": True},
        {"username": "zj_lead", "password": "Admin123456", "real_name": "重介班长赵", "department": "重介", "role": "team_leader", "is_active": True},
        {"username": "zj_dept", "password": "Admin123456", "real_name": "重介主任陈", "department": "重介", "role": "department_leader", "is_active": True},
        # 磨浮部
        {"username": "mf_emp", "password": "Admin123456", "real_name": "磨浮小周", "department": "磨浮", "role": "employee", "is_active": True},
        {"username": "mf_lead", "password": "Admin123456", "real_name": "磨浮班长吴", "department": "磨浮", "role": "team_leader", "is_active": True},
        {"username": "mf_dept", "password": "Admin123456", "real_name": "磨浮主任郑", "department": "磨浮", "role": "department_leader", "is_active": True},
        # 脱水部
        {"username": "ts_emp", "password": "Admin123456", "real_name": "脱水小钱", "department": "脱水", "role": "employee", "is_active": True},
        {"username": "ts_lead", "password": "Admin123456", "real_name": "脱水班长孙", "department": "脱水", "role": "team_leader", "is_active": True},
        {"username": "ts_dept", "password": "Admin123456", "real_name": "脱水库主任李", "department": "脱水", "role": "department_leader", "is_active": True},
        # 非生产部门（无班长，只有班员+部门主任）
        {"username": "jx_emp", "password": "Admin123456", "real_name": "机修老黄", "department": "机修部", "role": "employee", "is_active": True},
        {"username": "jx_dept", "password": "Admin123456", "real_name": "机修主任马", "department": "机修部", "role": "department_leader", "is_active": True},
        {"username": "lab_emp", "password": "Admin123456", "real_name": "化验小杨", "department": "化验室", "role": "employee", "is_active": True},
        {"username": "lab_dept", "password": "Admin123456", "real_name": "化验主任徐", "department": "化验室", "role": "department_leader", "is_active": True},
    ]
    added = 0
    for u in production_users:
        exists = db.query(User).filter(User.username == u["username"]).first()
        if exists:
            continue
        db.add(User(
            username=u["username"],
            hashed_password=get_password_hash(u["password"]),
            real_name=u["real_name"],
            department=u["department"],
            role=u["role"],
            is_active=u["is_active"],
        ))
        added += 1
    db.commit()
    if added > 0:
        print(f"  [OK] Added {added} production department users")
    else:
        print("  [SKIP] production users already exist")

def seed_warehouses():
    if db.query(Warehouse).count() > 0:
        print("  [SKIP] warehouses exist")
        return
    warehouses = [
        {"name": "1号主仓库", "code": "WH-01", "location": "矿区东区"},
        {"name": "2号辅料库", "code": "WH-02", "location": "矿区西区"},
        {"name": "3号备件库", "code": "WH-03", "location": "维修车间旁"},
        {"name": "4号露天堆场", "code": "WH-04", "location": "矿区北门"},
    ]
    for w in warehouses:
        db.add(Warehouse(name=w["name"], code=w["code"], location=w["location"]))
    db.commit()
    print(f"  [OK] Created {len(warehouses)} warehouses")

def seed_shelves_locations():
    if db.query(Shelf).count() > 0:
        print("  [SKIP] shelves exist")
        return
    warehouses = db.query(Warehouse).all()
    for wh in warehouses:
        for row in ['A', 'B', 'C', 'D']:
            shelf = Shelf(warehouse_id=wh.id, code=f"{wh.code}-{row}")
            db.add(shelf)
            db.flush()
            for col in range(1, 7):
                loc = Location(
                    warehouse_id=wh.id, shelf_id=shelf.id,
                    code=f"{shelf.code}-{col:02d}",
                    level=1, position=chr(64+col),
                    is_active=True,
                )
                db.add(loc)
    db.commit()
    shelves = db.query(Shelf).count()
    locs = db.query(Location).count()
    print(f"  [OK] Created {shelves} shelves, {locs} locations")

MATERIAL_CATEGORIES = [
    {"name": "采矿设备配件", "code": "MINING_PARTS"},
    {"name": "选矿药剂", "code": "BENEFICATION_CHEM"},
    {"name": "电气元件", "code": "ELECTRICAL"},
    {"name": "五金工具", "code": "HARDWARE_TOOLS"},
    {"name": "安全劳保用品", "code": "SAFETY_GEAR"},
]

MATERIALS = [
    ("破碎机衬板", "MT-001", "采矿设备配件", "M8高锰钢", "件"),
    ("传送带托辊", "MT-002", "采矿设备配件", "Φ108×375", "个"),
    ("球磨机钢球", "MT-003", "采矿设备配件", "Φ60mm", "吨"),
    ("颚式破碎机牙板", "MT-004", "采矿设备配件", "PE600×900", "套"),
    ("振动筛筛网", "MT-005", "采矿设备配件", "8mm网格", "张"),
    ("黄药", "MT-006", "选矿药剂", "25kg/袋", "千克"),
    ("二号油", "MT-007", "选矿药剂", "170kg/桶", "千克"),
    ("硫酸铜", "MT-008", "选矿药剂", "50kg/袋", "千克"),
    ("碳酸钠", "MT-009", "选矿药剂", "40kg/袋", "千克"),
    ("羧甲基纤维素", "MT-010", "选矿药剂", "20kg/袋", "千克"),
    ("交流接触器", "MT-011", "电气元件", "CJX2-3210 380V", "个"),
    ("热继电器", "MT-012", "电气元件", "JR36-63 40-63A", "个"),
    ("塑壳断路器", "MT-013", "电气元件", "NM1-250S/3300 250A", "个"),
    ("电缆线", "MT-014", "电气元件", "YJV 3×95+1×50", "米"),
    ("变频器", "MT-015", "电气元件", "ACS880-01-087A-3", "台"),
    ("活扳手", "MT-016", "五金工具", "12寸 碳钢", "把"),
    ("梅花扳手", "MT-017", "五金工具", "17-19mm", "把"),
    ("内六角扳手套装", "MT-018", "五金工具", "1.5-10mm 9件套", "套"),
    ("手拉葫芦", "MT-019", "五金工具", "3吨 3米", "台"),
    ("千斤顶", "MT-020", "五金工具", "液压 20吨", "台"),
    ("安全帽", "MT-021", "安全劳保用品", "ABS 红色", "顶"),
    ("防护手套", "MT-022", "安全劳保用品", "丁腈橡胶", "双"),
    ("防尘口罩", "MT-023", "安全劳保用品", "N95 折叠式", "个"),
    ("安全绳", "MT-024", "安全劳保用品", "Φ16mm×20m", "根"),
    ("防护面罩", "MT-025", "安全劳保用品", "聚碳酸酯", "个"),
]

def seed_categories():
    if db.query(MaterialCategory).count() > 0:
        print("  [SKIP] categories exist")
        return
    for cat in MATERIAL_CATEGORIES:
        db.add(MaterialCategory(name=cat["name"], code=cat["code"], is_active=True))
    db.commit()
    print(f"  [OK] Created {len(MATERIAL_CATEGORIES)} categories")

def seed_materials():
    if db.query(Material).count() > 0:
        print("  [SKIP] materials exist")
        return
    cat_map = {cat.name: cat.id for cat in db.query(MaterialCategory).all()}
    for name, code, cat_name, spec, unit in MATERIALS:
        db.add(Material(
            name=name, code=code,
            category_id=cat_map.get(cat_name, 1),
            specification=spec, unit=unit,
            is_active=True,
        ))
    db.commit()
    print(f"  [OK] Created {len(MATERIALS)} materials")

def main():
    print("=== Basic Data Seeder ===\n")
    print("--- Users ---")
    seed_users()
    seed_production_users()
    print("--- Warehouses ---")
    seed_warehouses()
    print("--- Shelves & Locations ---")
    seed_shelves_locations()
    print("--- Categories ---")
    seed_categories()
    print("--- Materials ---")
    seed_materials()
    print("\n  [OK] Basic data seeded!")

if __name__ == "__main__":
    main()
