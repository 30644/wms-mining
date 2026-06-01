#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scan-inbound test data initialization script
- DB migration: add scan_inbound_sessions table + InboundOrder columns
- Ensure base data: warehouses, locations, materials, users
- Create demo scan sessions and inbound orders
"""
import sys
import os
from datetime import datetime
from decimal import Decimal

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models import (
    Warehouse, Shelf, Location, MaterialCategory, Material,
    User, InboundOrder, ScanInboundSession
)
from app.utils.auth import get_password_hash
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session


def migrate_schema():
    """Migrate DB: add new table and columns"""
    print("\n=== DB Migration ===")

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    if 'scan_inbound_sessions' not in tables:
        print("Creating scan_inbound_sessions table...")
        ScanInboundSession.__table__.create(engine)
        print("  [OK] scan_inbound_sessions table created")
    else:
        print("  - scan_inbound_sessions table exists")

    if 'inbound_orders' in tables:
        columns = [col['name'] for col in inspector.get_columns('inbound_orders')]

        if 'source' not in columns:
            print("Adding column inbound_orders.source...")
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE inbound_orders ADD COLUMN source VARCHAR(20) DEFAULT 'manual'"))
                conn.commit()
            print("  [OK] source column added")
        else:
            print("  - source column exists")

        if 'scan_session_id' not in columns:
            print("Adding column inbound_orders.scan_session_id...")
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE inbound_orders ADD COLUMN scan_session_id INTEGER REFERENCES scan_inbound_sessions(id)"))
                conn.commit()
            print("  [OK] scan_session_id column added")
        else:
            print("  - scan_session_id column exists")

        # Add missing columns from model migration
        for col_name, col_def in [('inbound_type', "VARCHAR(50) DEFAULT 'procurement'"),
                                   ('source_warehouse', 'VARCHAR(50)'),
                                   ('reason', 'VARCHAR(200)'),
                                   ('updated_at', 'DATETIME')]:
            if col_name not in columns:
                print(f"Adding column inbound_orders.{col_name}...")
                with engine.connect() as conn:
                    conn.execute(text(f"ALTER TABLE inbound_orders ADD COLUMN {col_name} {col_def}"))
                    conn.commit()
                print(f"  [OK] {col_name} column added")
            else:
                print(f"  - {col_name} column exists")
    else:
        print("Creating inbound_orders table...")
        Base.metadata.create_all(bind=engine)

    # Backfill inbound_type for existing rows
    if 'inbound_orders' in tables:
        with engine.connect() as conn:
            conn.execute(text("UPDATE inbound_orders SET inbound_type = 'procurement' WHERE inbound_type IS NULL"))
            conn.commit()

    print("=== Migration done ===\n")


def ensure_base_data(db: Session):
    """Ensure base data exists"""
    print("\n=== Check base data ===")

    user_count = db.query(User).count()
    if user_count == 0:
        print("Creating test users...")
        users_data = [
            ("admin", "System Admin", "adm123", "super_admin", "IT"),
            ("warehouse", "Zhang Manager", "war123", "warehouse_manager", "Warehouse"),
            ("procurement", "Li Buyer", "pur123", "procurement_officer", "Procurement"),
            ("requester", "Liu Requester", "req123", "requester", "Production"),
            ("approver", "Wang Approver", "app123", "approver", "Production"),
            ("viewer", "Zhao Viewer", "view123", "viewer", "QA"),
        ]
        for username, real_name, password, role, dept in users_data:
            user = User(
                username=username,
                real_name=real_name,
                hashed_password=get_password_hash(password),
                role=role,
                department=dept,
                is_active=True
            )
            db.add(user)
        db.commit()
        print("  [OK] 6 test users created")
    else:
        print(f"  - {user_count} users exist")

    warehouse_count = db.query(Warehouse).count()
    if warehouse_count == 0:
        print("Creating warehouses...")
        for code, name, loc in [
            ("WH1", "Main Warehouse", "Mining area main"),
            ("WH2", "Parts Warehouse", "Parts storage"),
            ("WH3", "Safety Warehouse", "Safety equipment"),
            ("WH4", "Emergency Warehouse", "Emergency supplies"),
        ]:
            wh = Warehouse(code=code, name=name, location=loc, total_shelves=4)
            db.add(wh)
        db.commit()
        print("  [OK] 4 warehouses created")
    else:
        print(f"  - {warehouse_count} warehouses exist")

    location_count = db.query(Location).count()
    if location_count == 0:
        print("Creating shelves and locations...")
        warehouses = db.query(Warehouse).all()
        shelf_prefix = {'WH1': 'A', 'WH2': 'B', 'WH3': 'C', 'WH4': 'D'}
        for wh in warehouses:
            prefix = shelf_prefix.get(wh.code, 'X')
            for shelf_num in range(1, 5):
                shelf_code = f"{prefix}{shelf_num:02d}"
                shelf = Shelf(
                    warehouse_id=wh.id,
                    code=shelf_code,
                    description=f"{wh.name} shelf {shelf_code}",
                    levels=3,
                    positions_per_level=2
                )
                db.add(shelf)
                db.flush()
                for level in range(1, 4):
                    for pos in ['L', 'R']:
                        loc = Location(
                            shelf_id=shelf.id,
                            warehouse_id=wh.id,
                            code=f"{wh.code}-{shelf_code}-{level}-{pos}",
                            level=level,
                            position=pos,
                            capacity=Decimal("500.00"),
                            is_active=True
                        )
                        db.add(loc)
        db.commit()
        print("  [OK] Shelves and locations created")
    else:
        print(f"  - {location_count} locations exist")

    category_count = db.query(MaterialCategory).count()
    if category_count == 0:
        print("Creating material categories...")
        cats = [
            ("MINING_EQUIPMENT", "Mining Equipment"),
            ("TRANSPORT_EQUIPMENT", "Transport Equipment"),
            ("SAFETY_EQUIPMENT", "Safety Equipment"),
            ("CONSUMABLES", "Consumables"),
            ("ELECTRICAL_EQUIPMENT", "Electrical Equipment"),
        ]
        cat_map = {}
        for code, name in cats:
            c = MaterialCategory(code=code, name=name, is_active=True)
            db.add(c)
            db.flush()
            cat_map[code] = c.id

        print("Creating test materials...")
        for code, name, spec, unit, cat_code in [
            ("FZ-001", "Rock Drill", "YT27", "pc", "MINING_EQUIPMENT"),
            ("CL-004", "Mining Wheel", "650-16", "pc", "TRANSPORT_EQUIPMENT"),
            ("AQ-006", "Safety Helmet", "Yellow", "pc", "SAFETY_EQUIPMENT"),
            ("YY-009", "Hydraulic Oil", "HM32", "L", "CONSUMABLES"),
            ("DX-012", "Cable", "VV 3x50+2x25", "m", "ELECTRICAL_EQUIPMENT"),
        ]:
            m = Material(
                category_id=cat_map[cat_code],
                code=code, name=name, specification=spec,
                unit=unit, safety_stock=Decimal("10"),
                warning_threshold=Decimal("50"), is_active=True
            )
            db.add(m)
        db.commit()
        print("  [OK] Material categories and materials created")
    else:
        print(f"  - {category_count} categories exist")
        print(f"  - {db.query(Material).count()} materials exist")


def create_scan_demo_data(db: Session):
    """Create scan-inbound demo data"""
    print("\n=== Creating scan-inbound demo data ===")

    operator = db.query(User).filter(User.username == "warehouse").first()
    if not operator:
        operator = db.query(User).first()
    wh = db.query(Warehouse).filter(Warehouse.code == "WH1").first()
    material = db.query(Material).filter(Material.code == "FZ-001").first()
    location = db.query(Location).filter(Location.code.like("WH1-A01%")).first()

    if not all([operator, wh, material, location]):
        print("  [WARN] Insufficient base data, skipping demo data")
        return

    session_exists = db.query(ScanInboundSession).first()
    if session_exists:
        print(f"  - {db.query(ScanInboundSession).count()} scan sessions exist, skipping")
        return

    print("Creating sample scan sessions and inbound orders...")

    # Find max inbound_no to avoid UNIQUE constraint
    max_order = db.query(InboundOrder).order_by(InboundOrder.id.desc()).first()
    next_seq = (max_order.id + 1) if max_order else 1

    try:
        session1 = ScanInboundSession(
            session_no="SN20260514001",
            warehouse_id=wh.id,
            operator_id=operator.id,
            total_items=3,
            status="submitted",
            created_at=datetime.utcnow()
        )
        db.add(session1)
        db.flush()

        for mat_code, loc_code, qty in [
            ("FZ-001", "WH1-A01-1-L", 50),
            ("CL-004", "WH1-A01-1-R", 20),
            ("AQ-006", "WH1-A01-2-L", 100),
        ]:
            mat = db.query(Material).filter(Material.code == mat_code).first()
            m_loc = db.query(Location).filter(Location.code == loc_code).first()
            if mat and m_loc:
                order = InboundOrder(
                    inbound_no=f"SN{next_seq:05d}",
                    inbound_type="procurement",
                    material_id=mat.id,
                    location_id=m_loc.id,
                    quantity=Decimal(str(qty)),
                    supplier="Mining Supply Co.",
                    warehouse_manager_id=operator.id,
                    status="pending_procurement_review",
                    source="scan",
                    scan_session_id=session1.id,
                    created_at=datetime.utcnow()
                )
                db.add(order)
                next_seq += 1
        db.flush()
        session1.total_items = 3

        session2 = ScanInboundSession(
            session_no="SN20260514002",
            warehouse_id=wh.id,
            operator_id=operator.id,
            total_items=1,
            status="active",
            created_at=datetime.utcnow()
        )
        db.add(session2)
        db.flush()

        order2 = InboundOrder(
            inbound_no=f"SN{next_seq:05d}",
            inbound_type="procurement",
            material_id=material.id,
            location_id=location.id,
            quantity=Decimal("30"),
            supplier="Mining Supply Co.",
            batch_info="202605 batch",
            warehouse_manager_id=operator.id,
            status="pending_procurement_review",
            source="scan",
            scan_session_id=session2.id,
            created_at=datetime.utcnow()
        )
        db.add(order2)

        db.commit()
        print("  [OK] 2 scan sessions created")
        print("  [OK] 4 scan inbound orders created")
        print("\nDemo data summary:")
        print("  Session SN20260514001 (completed) - 3 items")
        print("    - Rock Drill(FZ-001) x50 -> WH1-A01-1-L")
        print("    - Mining Wheel(CL-004) x20 -> WH1-A01-1-R")
        print("    - Safety Helmet(AQ-006) x100 -> WH1-A01-2-L")
        print("  Session SN20260514002 (active) - 1 item (can continue)")
        print("    - Rock Drill(FZ-001) x30 -> WH1-A01-1-L")

    except Exception as e:
        db.rollback()
        print(f"  [FAIL] Create demo data failed: {e}")


def print_test_guide():
    """Print test guide"""
    print("\n" + "=" * 60)
    print(" Scan-Inbound Test Guide")
    print("=" * 60)

    print("\n[Accounts:]")
    print("  Admin:     admin / adm123")
    print("  Warehouse: warehouse / war123")
    print("  Buyer:     procurement / pur123")

    print("\n[Material Codes:]")
    print("  FZ-001  -- Rock Drill (YT27)")
    print("  CL-004  -- Mining Wheel (650-16)")
    print("  AQ-006  -- Safety Helmet (Yellow)")
    print("  YY-009  -- Hydraulic Oil (HM32)")
    print("  DX-012  -- Cable (VV 3x50+2x25)")

    print("\n[Location Codes:]")
    print("  WH1-A01-1-L  (WH shelf A01 level 1 left)")
    print("  WH1-A01-1-R  (WH shelf A01 level 1 right)")
    print("  WH1-A01-2-L  (WH shelf A01 level 2 left)")
    print("  WH1-A02-1-L  (WH shelf A02 level 1 left)")

    print("\n[Test Scenarios:]")
    print("  1. Scan inbound: POST /api/inbound-business/scan-inbound")
    print('     {"material_code":"FZ-001","location_code":"WH1-A01-1-L",')
    print('      "warehouse_id":1,"quantity":10,"inbound_type":"procurement"}')
    print("  2. Start session: POST /api/inbound-business/scan-session/start")
    print('     {"warehouse_id": 1}')
    print("  3. Session list: GET /api/inbound-business/scan-sessions")
    print("  4. Receipt: GET /api/inbound-business/orders/{id}/receipt")
    print("  5. Web UI: http://localhost:5173/inbound/scan")

    print("\n[URLs:]")
    print("  Web Admin: http://localhost:5173")
    print("  API:       http://localhost:8000")
    print("  API Docs:  http://localhost:8000/docs")
    print("=" * 60)


if __name__ == "__main__":
    print("=" * 60)
    print("Scan-Inbound Test Data Initialization")
    print("=" * 60)

    migrate_schema()

    db = SessionLocal()
    try:
        ensure_base_data(db)
        create_scan_demo_data(db)
        print("\n[OK] Initialization complete!")
    except Exception as e:
        print(f"\n[FAIL] Initialization failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

    print_test_guide()
