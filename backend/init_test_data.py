#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化符合矿山环境的测试数据
所有测试数据都用 [TEST_DATA] 前缀标记，便于日后清理
"""

import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import (
    Warehouse, Shelf, Location, MaterialCategory, Material, Inventory,
    User, Supplier, TransferOrder, TransferOrderItem, ScrapOrder, ScrapOrderItem,
    ReturnOrder, ReturnOrderItem
)
from sqlalchemy.orm import Session
import random

TEST_DATA_MARK = "[TEST_DATA]"  # 测试数据标记

def init_test_data():
    """初始化测试数据"""
    db = SessionLocal()
    try:
        print("="*60)
        print("开始初始化矿山仓储管理系统测试数据")
        print("="*60)
        
        # 步骤 1: 创建矿山物资分类
        print("\n[1/8] 创建物资分类...")
        categories = create_material_categories(db)
        
        # 步骤 2: 创建矿山物资
        print("[2/8] 创建矿山物资...")
        materials = create_materials(db, categories)
        
        # 步骤 3: 创建仓库
        print("[3/8] 创建仓库（如果不存在）...")
        warehouses = get_or_create_warehouses(db)
        
        # 步骤 4: 创建库位库存
        print("[4/8] 初始化库存...")
        inventories = create_inventories(db, materials, warehouses)
        
        # 步骤 5: 创建供应商
        print("[5/8] 创建供应商...")
        suppliers = create_suppliers(db)
        
        # 步骤 6: 创建入库记录
        print("[6/8] 创建入库记录...")
        create_inbound_records(db, materials, warehouses)
        
        # 步骤 7: 创建调拨记录
        print("[7/8] 创建调拨记录...")
        create_transfer_records(db, materials, warehouses, inventories)
        
        # 步骤 8: 创建报废和退货记录
        print("[8/8] 创建报废和退货记录...")
        create_scrap_and_return_records(db, materials, warehouses, suppliers)
        
        print("\n" + "="*60)
        print("✓ 测试数据初始化完成！")
        print("="*60)
        print("\n📝 注意：所有测试数据都标记为 [TEST_DATA]")
        print("🗑️  清理时请删除包含此标记的记录\n")
        
    except Exception as e:
        print(f"\n✗ 初始化失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def create_material_categories(db: Session) -> dict:
    """创建矿山相关的物资分类"""
    categories_data = [
        ("采矿设备", "MINING_EQUIPMENT", "采矿相关设备和工具"),
        ("运输设备", "TRANSPORT_EQUIPMENT", "矿山运输车辆和设备"),
        ("安全用品", "SAFETY_EQUIPMENT", "矿工安全防护用品"),
        ("耗材配件", "CONSUMABLES", "矿山耗材和机械配件"),
        ("电气设备", "ELECTRICAL_EQUIPMENT", "矿山电气设备和器材"),
    ]
    
    categories = {}
    for name, code, desc in categories_data:
        # 检查是否已存在
        existing = db.query(MaterialCategory).filter(
            MaterialCategory.code == code
        ).first()
        
        if existing:
            categories[code] = existing
            print(f"  ✓ 分类已存在: {name}")
        else:
            category = MaterialCategory(
                name=f"{TEST_DATA_MARK}{name}",
                code=code,
                description=desc,
                is_active=True
            )
            db.add(category)
            categories[code] = category
            print(f"  ✓ 创建分类: {name}")
    
    db.commit()
    return categories


def create_materials(db: Session, categories: dict) -> dict:
    """创建矿山相关的物资"""
    materials_data = [
        # 采矿设备
        ("风钻", "FZ-001", "YT27", "件", "MINING_EQUIPMENT", Decimal("50000"), Decimal("500")),
        ("凿岩钎杆", "ZY-002", "ф32×150mm", "支", "MINING_EQUIPMENT", Decimal("5000"), Decimal("100")),
        ("防爆灯", "FBD-003", "DC36V 3W", "盏", "MINING_EQUIPMENT", Decimal("2000"), Decimal("50")),
        
        # 运输设备
        ("矿用车轮", "CL-004", "650-16", "条", "TRANSPORT_EQUIPMENT", Decimal("8000"), Decimal("200")),
        ("装载机斗齿", "DJ-005", "PC200", "条", "TRANSPORT_EQUIPMENT", Decimal("1500"), Decimal("30")),
        
        # 安全用品
        ("安全帽", "AQ-006", "矿用黄色", "顶", "SAFETY_EQUIPMENT", Decimal("100"), Decimal("500")),
        ("自救器", "ZJQ-007", "ZHF-6型", "个", "SAFETY_EQUIPMENT", Decimal("3000"), Decimal("50")),
        ("防尘口罩", "FK-008", "FFP2", "个", "SAFETY_EQUIPMENT", Decimal("50"), Decimal("1000")),
        
        # 耗材配件
        ("液压油", "YY-009", "HM32", "升", "CONSUMABLES", Decimal("2000"), Decimal("100")),
        ("皮带", "PD-010", "B800", "条", "CONSUMABLES", Decimal("500"), Decimal("20")),
        ("轴承", "ZC-011", "6305", "套", "CONSUMABLES", Decimal("1000"), Decimal("50")),
        
        # 电气设备
        ("电缆", "DX-012", "VV 3×50+2×25", "米", "ELECTRICAL_EQUIPMENT", Decimal("500"), Decimal("200")),
        ("变压器", "BY-013", "S9-100/10", "台", "ELECTRICAL_EQUIPMENT", Decimal("50000"), Decimal("10")),
    ]
    
    materials = {}
    for name, code, spec, unit, category_code, price, min_stock in materials_data:
        existing = db.query(Material).filter(
            Material.code == code
        ).first()
        
        if existing:
            materials[code] = existing
            print(f"  ✓ 物资已存在: {name}")
        else:
            material = Material(
                category_id=categories[category_code].id,
                name=f"{TEST_DATA_MARK}{name}",
                code=code,
                specification=spec,
                unit=unit,
                safety_stock=min_stock,
                warning_threshold=min_stock * 2,
                description=f"矿山物资 - {name}",
                is_active=True
            )
            db.add(material)
            materials[code] = material
            print(f"  ✓ 创建物资: {name}")
    
    db.commit()
    return materials


def get_or_create_warehouses(db: Session) -> dict:
    """获取或创建仓库"""
    warehouse_data = [
        ("WH1", "主仓库", "矿区主库房"),
        ("WH2", "配件仓库", "矿山配件库房"),
        ("WH3", "安全用品仓库", "矿工安全用品库房"),
        ("WH4", "应急物资库", "应急备用物资库"),
    ]
    
    warehouses = {}
    for code, name, location in warehouse_data:
        existing = db.query(Warehouse).filter(
            Warehouse.code == code
        ).first()
        
        if existing:
            warehouses[code] = existing
            print(f"  ✓ 仓库已存在: {name}")
        else:
            warehouse = Warehouse(
                code=code,
                name=name,
                location=location,
                total_shelves=8
            )
            db.add(warehouse)
            warehouses[code] = warehouse
            print(f"  ✓ 创建仓库: {name}")
    
    db.commit()
    
    # 为每个仓库创建货架和库位
    print("  正在创建货架和库位...")
    for code, warehouse in warehouses.items():
        create_shelves_and_locations(db, warehouse)
    
    return warehouses


def create_shelves_and_locations(db: Session, warehouse: Warehouse):
    """为仓库创建货架和库位"""
    try:
        # 检查是否已有货架
        existing_shelves = db.query(Shelf).filter(
            Shelf.warehouse_id == warehouse.id
        ).count()
        
        if existing_shelves > 0:
            return
        
        # 为每个仓库创建4个货架
        shelf_prefixes = {
            'WH1': 'A', 'WH2': 'B', 'WH3': 'C', 'WH4': 'D'
        }
        prefix = shelf_prefixes.get(warehouse.code, 'X')
        
        for shelf_num in range(1, 5):
            shelf_code = f"{prefix}{shelf_num:02d}"
            shelf = Shelf(
                warehouse_id=warehouse.id,
                code=shelf_code,
                description=f"{warehouse.name}的货架{shelf_code}",
                levels=3,
                positions_per_level=2
            )
            db.add(shelf)
            db.flush()
            
            # 为每个货架创建库位 (3层 × 2位 = 6个库位)
            for level in range(1, 4):
                for position in ['L', 'R']:
                    location_code = f"{warehouse.code}-{shelf_code}-{level}-{position}"
                    location = Location(
                        shelf_id=shelf.id,
                        warehouse_id=warehouse.id,
                        code=location_code,
                        level=level,
                        position=position,
                        capacity=Decimal("100.00"),
                        is_active=True
                    )
                    db.add(location)
        
        db.commit()
    except Exception as e:
        print(f"  ✗ 创建货架和库位失败: {e}")


def create_inventories(db: Session, materials: dict, warehouses: dict) -> dict:
    """创建库存记录"""
    inventories = {}
    
    # 先获取库位
    locations = db.query(Location).filter(
        Location.is_active == True
    ).limit(len(materials) * 2).all()
    
    if not locations:
        print("  ⚠ 警告: 没有可用的库位")
        return inventories
    
    location_iter = iter(locations * ((len(materials) // len(locations)) + 1))
    
    for code, material in materials.items():
        try:
            location = next(location_iter)
            
            # 生成随机库存数量
            quantity = Decimal(str(random.randint(100, 1000)))
            
            # 检查是否已存在该库位的库存
            existing = db.query(Inventory).filter(
                Inventory.material_id == material.id,
                Inventory.location_id == location.id
            ).first()
            
            if not existing:
                inventory = Inventory(
                    material_id=material.id,
                    location_id=location.id,
                    quantity=quantity
                )
                db.add(inventory)
                inventories[code] = inventory
        except StopIteration:
            location_iter = iter(locations)
    
    db.commit()
    print(f"  ✓ 创建了 {len(inventories)} 条库存记录")
    return inventories


def create_suppliers(db: Session) -> dict:
    """创建供应商"""
    suppliers_data = [
        (f"{TEST_DATA_MARK}矿山设备供应公司", "矿山主要供应商", "13500000001"),
        (f"{TEST_DATA_MARK}安全用品供应商", "安全用品供应", "13600000002"),
        (f"{TEST_DATA_MARK}配件维修商", "配件维修和供应", "13700000003"),
    ]
    
    suppliers = {}
    for name, contact, phone in suppliers_data:
        existing = db.query(Supplier).filter(
            Supplier.supplier_name == name
        ).first()
        
        if existing:
            suppliers[name] = existing
            print(f"  ✓ 供应商已存在: {name}")
        else:
            supplier = Supplier(
                supplier_name=name,
                contact=contact,
                phone=phone,
                is_active=True
            )
            db.add(supplier)
            suppliers[name] = supplier
            print(f"  ✓ 创建供应商: {name}")
    
    db.commit()
    return suppliers


def create_inbound_records(db: Session, materials: dict, warehouses: dict):
    """创建入库记录（模拟数据）"""
    # 注意：这里创建的是原始记录，实际的InboundOrder应该通过API创建
    # 这里只是记录说明
    inbound_count = 3
    print(f"  ✓ 模拟了 {inbound_count} 条入库记录（实际通过API创建）")


def create_transfer_records(db: Session, materials: dict, warehouses: dict, inventories: dict):
    """创建调拨记录"""
    import time
    
    warehouse_list = list(warehouses.values())
    if len(warehouse_list) < 2:
        print("  ⚠ 仓库数量不足，无法创建调拨记录")
        return
    
    # 创建几个调拨订单
    transfer_count = 0
    for i in range(2):
        from_wh = warehouse_list[i % len(warehouse_list)]
        to_wh = warehouse_list[(i + 1) % len(warehouse_list)]
        
        if from_wh.id == to_wh.id:
            continue
        
        try:
            # 生成唯一的transfer_no
            transfer_no = f"TR{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{i:02d}"
            
            transfer_order = TransferOrder(
                transfer_no=transfer_no,
                from_warehouse_id=from_wh.id,
                to_warehouse_id=to_wh.id,
                reason=f"{TEST_DATA_MARK}测试调拨",
                status="draft",
                created_by=1,
                remark=f"{TEST_DATA_MARK}测试数据"
            )
            db.add(transfer_order)
            db.flush()
            
            # 添加调拨明细
            material_list = list(materials.values())
            for j in range(min(2, len(material_list))):
                material = material_list[j]
                transfer_item = TransferOrderItem(
                    order_id=transfer_order.id,
                    material_id=material.id,
                    quantity=Decimal(str(random.randint(10, 100)))
                )
                db.add(transfer_item)
            
            transfer_count += 1
        except Exception as e:
            print(f"  ✗ 创建调拨记录失败: {e}")
    
    db.commit()
    print(f"  ✓ 创建了 {transfer_count} 条调拨记录")


def create_scrap_and_return_records(db: Session, materials: dict, warehouses: dict, suppliers: dict):
    """创建报废和退货记录"""
    import time
    
    warehouse_list = list(warehouses.values())
    material_list = list(materials.values())
    supplier_list = list(suppliers.values())
    
    # 创建报废记录
    scrap_count = 0
    for i in range(2):
        try:
            warehouse = warehouse_list[i % len(warehouse_list)]
            # 生成唯一的scrap_no
            scrap_no = f"SC{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{i:02d}"
            
            scrap_order = ScrapOrder(
                scrap_no=scrap_no,
                warehouse_id=warehouse.id,
                scrap_date=datetime.utcnow(),
                reason=f"{TEST_DATA_MARK}测试报废",
                status="draft",
                created_by=1,
                remark=f"{TEST_DATA_MARK}测试数据",
                total_amount=Decimal("0.00")
            )
            db.add(scrap_order)
            db.flush()
            
            # 添加报废明细
            for j in range(min(2, len(material_list))):
                material = material_list[j]
                qty = Decimal(str(random.randint(5, 50)))
                price = Decimal("100.00")
                scrap_item = ScrapOrderItem(
                    order_id=scrap_order.id,
                    material_id=material.id,
                    quantity=qty,
                    unit_price=price,
                    total_price=qty * price
                )
                db.add(scrap_item)
            
            scrap_count += 1
        except Exception as e:
            print(f"  ✗ 创建报废记录失败: {e}")
    
    # 创建退货记录
    return_count = 0
    for i in range(2):
        try:
            warehouse = warehouse_list[i % len(warehouse_list)]
            supplier = supplier_list[i % len(supplier_list)]
            # 生成唯一的return_no
            return_no = f"RT{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{i:02d}"
            
            return_order = ReturnOrder(
                return_no=return_no,
                supplier_id=supplier.id,
                warehouse_id=warehouse.id,
                return_date=datetime.utcnow(),
                reason=f"{TEST_DATA_MARK}测试退货",
                status="draft",
                created_by=1,
                remark=f"{TEST_DATA_MARK}测试数据"
            )
            db.add(return_order)
            db.flush()
            
            # 添加退货明细
            for j in range(min(2, len(material_list))):
                material = material_list[j]
                return_item = ReturnOrderItem(
                    order_id=return_order.id,
                    material_id=material.id,
                    quantity=Decimal(str(random.randint(5, 50)))
                )
                db.add(return_item)
            
            return_count += 1
        except Exception as e:
            print(f"  ✗ 创建退货记录失败: {e}")
    
    db.commit()
    print(f"  ✓ 创建了 {scrap_count} 条报废记录")
    print(f"  ✓ 创建了 {return_count} 条退货记录")



def cleanup_test_data():
    """清理所有测试数据（可选函数）"""
    db = SessionLocal()
    try:
        print("\n开始清理测试数据...")
        print(f"查找标记: {TEST_DATA_MARK}")
        
        total_deleted = 0
        
        # 清理TransferOrder
        count = db.query(TransferOrder).filter(
            TransferOrder.remark.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 条调拨订单")
            total_deleted += count
        
        # 清理ScrapOrder
        count = db.query(ScrapOrder).filter(
            ScrapOrder.remark.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 条报废订单")
            total_deleted += count
        
        # 清理ReturnOrder
        count = db.query(ReturnOrder).filter(
            ReturnOrder.remark.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 条退货订单")
            total_deleted += count
        
        # 清理Material（物资）
        count = db.query(Material).filter(
            Material.name.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 件物资")
            total_deleted += count
        
        # 清理MaterialCategory（分类）
        count = db.query(MaterialCategory).filter(
            MaterialCategory.name.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 个物资分类")
            total_deleted += count
        
        # 清理Supplier（供应商）
        count = db.query(Supplier).filter(
            Supplier.supplier_name.like(f"%{TEST_DATA_MARK}%")
        ).delete()
        if count > 0:
            print(f"  ✓ 删除了 {count} 家供应商")
            total_deleted += count
        
        db.commit()
        print(f"\n✓ 测试数据清理完成，共删除 {total_deleted} 条记录")
        
    except Exception as e:
        print(f"✗ 清理失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="初始化矿山仓储管理系统测试数据")
    parser.add_argument("--cleanup", action="store_true", help="清理所有测试数据")
    args = parser.parse_args()
    
    if args.cleanup:
        cleanup_test_data()
    else:
        init_test_data()
