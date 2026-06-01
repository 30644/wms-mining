"""
数据报表路由
提供库存汇总、入出库统计、趋势分析等报表接口
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.database import get_db
from app.utils.auth import get_current_user
from app.utils.logger import logger
from app.models import Material, MaterialCategory, Inventory, Location, Warehouse, InventoryAlert
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/report", tags=["报表统计"])


@router.get("/inventory-summary", summary="库存汇总报表")
async def get_inventory_summary(
    warehouse_id: Optional[int] = Query(None, description="仓库ID筛选"),
    category_id: Optional[int] = Query(None, description="分类ID筛选"),
    material_name: Optional[str] = Query(None, description="物料名称模糊搜索"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    库存汇总报表
    返回物料维度的库存明细 + 汇总统计
    """
    try:
        # 基础查询：库存 JOIN 物料、库位、仓库
        query = db.query(
            Inventory, Material, Location, Warehouse
        ).join(
            Material, Inventory.material_id == Material.id
        ).join(
            Location, Inventory.location_id == Location.id
        ).join(
            Warehouse, Location.warehouse_id == Warehouse.id
        ).filter(
            Inventory.quantity > 0,
            Material.is_active == True
        )

        if warehouse_id:
            query = query.filter(Location.warehouse_id == warehouse_id)
        if category_id:
            query = query.filter(Material.category_id == category_id)
        if material_name:
            query = query.filter(Material.name.contains(material_name))

        # 统计
        total = query.count()

        total_quantity = query.with_entities(
            func.sum(Inventory.quantity)
        ).scalar() or 0

        from app.models.transaction import InboundOrder as IBO
        total_amount = 0.0
        total_items = db.query(Material).filter(Material.is_active == True).count()
        warehouse_count = db.query(Warehouse).count()

        offset = (page - 1) * page_size
        results = query.order_by(Material.code).offset(offset).limit(page_size).all()

        list_data = []
        for inv, mat, loc, wh in results:
            # 查该物料最近一次入库记录获取单价（InboundOrder 无 unit_price，用 0）
            unit_price = 0.0
            row_amount = float(inv.quantity) * unit_price
            total_amount += row_amount

            list_data.append({
                "id": inv.id,
                "material_id": mat.id,
                "material_code": mat.code,
                "material_name": mat.name,
                "specification": mat.specification or "",
                "unit": mat.unit or "",
                "unit_price": unit_price,
                "warehouse_id": wh.id,
                "warehouse_name": wh.name,
                "area_name": loc.shelf.code if loc.shelf else "",
                "location_code": loc.code,
                "quantity": float(inv.quantity),
                "available_quantity": float(inv.quantity),
                "frozen_quantity": 0,
                "total_amount": round(row_amount, 2),
            })

        return {
            "code": 0,
            "message": "获取成功",
            "data": {
                "list": list_data,
                "total": total,
                "stats": {
                    "total_items": total_items,
                    "total_quantity": float(total_quantity),
                    "total_amount": round(float(total_amount), 2),
                    "warehouse_count": warehouse_count,
                }
            }
        }
    except Exception as e:
        logger.error(f"获取库存汇总报表异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取库存汇总报表失败: {str(e)}")


@router.get("/inbound-summary", summary="入库统计报表")
async def get_inbound_summary(
    warehouse_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """入库统计报表"""
    try:
        from app.models.transaction import InboundOrder

        query = db.query(InboundOrder, Material, Warehouse).join(
            Material, InboundOrder.material_id == Material.id
        ).join(
            Location, InboundOrder.location_id == Location.id
        ).join(
            Warehouse, Location.warehouse_id == Warehouse.id
        )

        if warehouse_id:
            query = query.filter(Location.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(InboundOrder.created_at >= start_date)
        if end_date:
            query = query.filter(InboundOrder.created_at <= f"{end_date} 23:59:59")

        total = query.count()
        total_qty = query.with_entities(func.sum(InboundOrder.quantity)).scalar() or 0

        offset = (page - 1) * page_size
        results = query.order_by(InboundOrder.created_at.desc()).offset(offset).limit(page_size).all()

        list_data = []
        for order, mat, wh in results:
            list_data.append({
                "id": order.id,
                "order_no": order.inbound_no,
                "material_code": mat.code,
                "material_name": mat.name,
                "specification": mat.specification or "",
                "unit": mat.unit or "",
                "quantity": float(order.quantity),
                "unit_price": 0,
                "total_amount": 0,
                "warehouse_name": wh.name,
                "created_at": str(order.created_at) if order.created_at else "",
            })

        return {
            "code": 0, "message": "获取成功",
            "data": {
                "list": list_data, "total": total,
                "stats": {
                    "total_quantity": float(total_qty),
                }
            }
        }
    except Exception as e:
        logger.error(f"获取入库统计异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取入库统计失败: {str(e)}")


@router.get("/outbound-summary", summary="出库统计报表")
async def get_outbound_summary(
    warehouse_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """出库统计报表"""
    try:
        from app.models.transaction import OutboundOrder, OutboundOrderItem

        query = db.query(OutboundOrderItem, OutboundOrder, Material, Warehouse).join(
            OutboundOrder, OutboundOrderItem.order_id == OutboundOrder.id
        ).join(
            Material, OutboundOrderItem.material_id == Material.id
        ).join(
            Location, OutboundOrderItem.location_id == Location.id, isouter=True
        ).join(
            Warehouse, Location.warehouse_id == Warehouse.id, isouter=True
        )

        if warehouse_id:
            query = query.filter(Location.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(OutboundOrder.created_at >= start_date)
        if end_date:
            query = query.filter(OutboundOrder.created_at <= f"{end_date} 23:59:59")

        total = query.count()
        total_qty = query.with_entities(func.sum(OutboundOrderItem.quantity)).scalar() or 0

        offset = (page - 1) * page_size
        results = query.order_by(OutboundOrder.created_at.desc()).offset(offset).limit(page_size).all()

        list_data = []
        for item, order, mat, wh in results:
            list_data.append({
                "id": item.id,
                "order_no": order.outbound_no,
                "material_code": mat.code,
                "material_name": mat.name,
                "specification": mat.specification or "",
                "unit": mat.unit or "",
                "quantity": float(item.quantity),
                "unit_price": 0,
                "total_amount": 0,
                "warehouse_name": wh.name if wh else "",
                "created_at": str(order.created_at) if order.created_at else "",
            })

        return {
            "code": 0, "message": "获取成功",
            "data": {
                "list": list_data, "total": total,
                "stats": {
                    "total_quantity": float(total_qty),
                }
            }
        }
    except Exception as e:
        logger.error(f"获取出库统计异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取出库统计失败: {str(e)}")


@router.get("/inventory-trend", summary="库存趋势数据")
async def get_inventory_trend(
    days: int = Query(30, ge=1, le=365, description="统计天数"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """库存趋势（按物料分类汇总每日库存变动）"""
    try:
        from app.models.log import InventoryLedger
        from datetime import datetime, timedelta

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        categories = db.query(MaterialCategory).all()
        trend = []

        for cat in categories:
            inflow = db.query(func.sum(InventoryLedger.change_quantity)).join(
                Material, InventoryLedger.material_id == Material.id
            ).filter(
                Material.category_id == cat.id,
                InventoryLedger.change_quantity > 0,
                InventoryLedger.created_at >= start_date,
                InventoryLedger.created_at <= end_date
            ).scalar() or 0

            outflow = db.query(func.sum(InventoryLedger.change_quantity)).join(
                Material, InventoryLedger.material_id == Material.id
            ).filter(
                Material.category_id == cat.id,
                InventoryLedger.change_quantity < 0,
                InventoryLedger.created_at >= start_date,
                InventoryLedger.created_at <= end_date
            ).scalar() or 0

            trend.append({
                "category_id": cat.id,
                "category_name": cat.name,
                "inflow": float(inflow),
                "outflow": float(abs(outflow)),
                "net_change": float(inflow + outflow),
            })

        return {
            "code": 0, "message": "获取成功",
            "data": {"list": trend, "total": len(trend), "days": days}
        }
    except Exception as e:
        logger.error(f"获取库存趋势异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取库存趋势失败: {str(e)}")


@router.get("/inbound-stats", summary="入库统计概览")
async def get_inbound_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """入库统计概览（按日汇总）"""
    try:
        from app.models.transaction import InboundItem, InboundOrder
        from datetime import datetime, timedelta

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        daily_stats = db.query(
            func.date(InboundOrder.created_at).label("date"),
            func.sum(InboundItem.quantity).label("total_qty"),
            func.count(InboundOrder.id.distinct()).label("order_count")
        ).join(
            InboundItem, InboundItem.inbound_order_id == InboundOrder.id
        ).filter(
            InboundOrder.created_at >= start_date,
            InboundOrder.created_at <= end_date
        ).group_by(
            func.date(InboundOrder.created_at)
        ).order_by(
            func.date(InboundOrder.created_at)
        ).all()

        list_data = [{
            "date": str(d.date),
            "total_quantity": float(d.total_qty or 0),
            "order_count": d.order_count or 0,
        } for d in daily_stats]

        return {
            "code": 0, "message": "获取成功",
            "data": {"list": list_data, "total": len(list_data), "days": days}
        }
    except Exception as e:
        logger.error(f"获取入库统计异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取入库统计失败: {str(e)}")


@router.get("/outbound-stats", summary="出库统计概览")
async def get_outbound_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """出库统计概览（按日汇总）"""
    try:
        from app.models.transaction import OutboundItem, OutboundOrder
        from datetime import datetime, timedelta

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        daily_stats = db.query(
            func.date(OutboundOrder.created_at).label("date"),
            func.sum(OutboundItem.quantity).label("total_qty"),
            func.count(OutboundOrder.id.distinct()).label("order_count")
        ).join(
            OutboundItem, OutboundItem.outbound_order_id == OutboundOrder.id
        ).filter(
            OutboundOrder.created_at >= start_date,
            OutboundOrder.created_at <= end_date
        ).group_by(
            func.date(OutboundOrder.created_at)
        ).order_by(
            func.date(OutboundOrder.created_at)
        ).all()

        list_data = [{
            "date": str(d.date),
            "total_quantity": float(d.total_qty or 0),
            "order_count": d.order_count or 0,
        } for d in daily_stats]

        return {
            "code": 0, "message": "获取成功",
            "data": {"list": list_data, "total": len(list_data), "days": days}
        }
    except Exception as e:
        logger.error(f"获取出库统计异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取出库统计失败: {str(e)}")
