#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建示例库存数据用于演示现存量展示功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Inventory, Material, Location
from sqlalchemy import func
import random
from decimal import Decimal

def create_sample_inventory():
    """创建示例库存数据"""
    db = SessionLocal()
    try:
        print("="*60)
        print("创建示例库存数据")
        print("="*60)
        
        # 获取现有的物料和库位
        materials = db.query(Material).filter(Material.is_active == True).all()
        locations = db.query(Location).filter(Location.is_active == True).all()
        
        print(f"\n找到物料数: {len(materials)}")
        print(f"找到库位数: {len(locations)}")
        
        if not materials or not locations:
            print("❌ 物料或库位不足，请先运行 init_test_data.py")
            return
        
        # 创建库存记录
        count = 0
        for material in materials[:10]:  # 为前10个物料创建库存
            # 为每个物料在随机的3个库位上创建库存
            selected_locations = random.sample(locations, min(3, len(locations)))
            
            for location in selected_locations:
                # 检查是否已存在
                existing = db.query(Inventory).filter(
                    Inventory.material_id == material.id,
                    Inventory.location_id == location.id
                ).first()
                
                if not existing:
                    quantity = Decimal(str(random.randint(50, 500)))
                    inventory = Inventory(
                        material_id=material.id,
                        location_id=location.id,
                        quantity=quantity
                    )
                    db.add(inventory)
                    count += 1
                    print(f"  ✓ {material.name} -> {location.code}: {quantity}")
        
        db.commit()
        print(f"\n✓ 成功创建 {count} 条库存记录")
        
        # 统计总库存
        total = db.query(func.sum(Inventory.quantity)).scalar() or 0
        print(f"✓ 总现存量: {total}")
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_inventory()
