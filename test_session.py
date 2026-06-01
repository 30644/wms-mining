"""Debug the session rollback error in submit_for_review"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.database import SessionLocal
from app.models import InventoryCheckOrder, InventoryCheckItem
from sqlalchemy import and_

db = SessionLocal()

# Get the latest order
order = db.query(InventoryCheckOrder).order_by(InventoryCheckOrder.id.desc()).first()
print(f"Order #{order.id}: status={order.status}, total_items={order.total_items}")

# Check pending items
pending = db.query(InventoryCheckItem).filter(
    and_(
        InventoryCheckItem.check_order_id == order.id,
        InventoryCheckItem.status == 'pending'
    )
).count()
print(f"Pending items: {pending}")

# Check recorded items
recorded = db.query(InventoryCheckItem).filter(
    and_(
        InventoryCheckItem.check_order_id == order.id,
        InventoryCheckItem.status == 'recorded'
    )
).count()
print(f"Recorded items: {recorded}")

if order.status == 'draft' and pending == 0:
    # Try submit
    try:
        order.status = 'pending_review'
        db.commit()
        print(f"SUCCESS: status changed to {order.status}")
    except Exception as e:
        db.rollback()
        print(f"FAIL: {e}")
else:
    print("Conditions not met for submit test")

db.close()
