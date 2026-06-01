#!/usr/bin/env python3
"""
初始化数据库和创建测试用户
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, get_db
from app.models import (
    Warehouse, Shelf, Location, MaterialCategory, Material, Inventory,
    User, RolePermission, Request, InboundOrder, OutboundOrder,
    InventoryCheck, OperationLog, NcSyncRecord, InventoryTransfer
)
from app.utils.auth import get_password_hash
from sqlalchemy.orm import Session

def init_database():
    """初始化数据库表"""
    print("正在创建数据库表...")
    print(f"数据库URL: {engine.url}")
    try:
        Base.metadata.create_all(bind=engine)
        print("数据库表创建完成")
    except Exception as e:
        print(f"创建表失败: {e}")
        raise

def create_test_users(db: Session):
    """创建测试用户"""
    print("正在创建测试用户...")

    # 删除现有用户
    db.query(User).delete()
    db.commit()

    # 创建超级管理员
    admin = User(
        username="admin",
        real_name="系统管理员",
        hashed_password=get_password_hash("adm123"),
        role="super_admin",
        department="IT部",
        is_active=True
    )
    db.add(admin)

    # 创建库管员
    warehouse_manager = User(
        username="warehouse",
        real_name="张库管",
        hashed_password=get_password_hash("war123"),
        role="warehouse_manager",
        department="仓储部",
        is_active=True
    )
    db.add(warehouse_manager)

    # 创建采购员
    procurement_user = User(
        username="procurement",
        real_name="李采购",
        hashed_password=get_password_hash("pur123"),
        role="procurement_officer",
        department="采购部",
        is_active=True
    )
    db.add(procurement_user)

    # 创建需求申请人
    requester = User(
        username="requester",
        real_name="刘申请",
        hashed_password=get_password_hash("req123"),
        role="requester",
        department="生产部",
        is_active=True
    )
    db.add(requester)

    # 创建审批人
    approver = User(
        username="approver",
        real_name="王审批",
        hashed_password=get_password_hash("app123"),
        role="approver",
        department="生产部",
        is_active=True
    )
    db.add(approver)

    # 创建查看员
    viewer = User(
        username="viewer",
        real_name="赵查看",
        hashed_password=get_password_hash("view123"),
        role="viewer",
        department="质检部",
        is_active=True
    )
    db.add(viewer)

    db.commit()
    print("测试用户创建完成")
    print("用户名/密码:")
    print("- admin/adm123 (超级管理员)")
    print("- warehouse/war123 (库管员)")
    print("- procurement/pur123 (采购员)")
    print("- requester/req123 (需求申请人)")
    print("- approver/app123 (审批人)")
    print("- viewer/view123 (查看员)")

if __name__ == "__main__":
    db = next(get_db())
    try:
        init_database()
        create_test_users(db)
        print("数据库初始化完成！")
    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
    finally:
        db.close()
