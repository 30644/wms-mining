"""
出库业务完整API层
- 全类型出库业务（物资领用、维修出库、调拨出库、盘亏出库）
- 库存检查、禁止负库存、超量领用拦截
- 单据审核流程、事务控制、状态流转
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Body, Path, status
from fastapi import status as http_status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from datetime import datetime

from app.database import get_db
from app.models import OutboundOrder, OutboundOrderItem
from app.schemas.common import APIResponse
from app.utils.auth import get_current_user
from app.services.outbound_service import OutboundService
from app.services.nc_sync_service import NcSyncService
from app.utils.business_tools import PermissionService, OperationLog
from app.utils.logger import logger

router = APIRouter()


# ============================================================================
# 数据模型定义
# ============================================================================

class OutboundOrderItemRequest(BaseModel):
    """出库单明细"""
    material_id: int = Field(..., description="物资ID")
    quantity: float = Field(..., gt=0, description="出库数量")
    location_id: Optional[int] = Field(None, description="出库库位ID")
    batch_no: Optional[str] = Field(None, description="批次号")


class CreateOutboundOrderRequest(BaseModel):
    """创建出库单请求"""
    outbound_type: str = Field(..., pattern="^(requisition|maintenance|transfer_out|inventory_loss)$", description="出库类型")
    material_id: Optional[int] = Field(None, description="物资ID（单物料兼容）")
    quantity: Optional[float] = Field(None, gt=0, description="出库数量（单物料兼容）")
    location_id: Optional[int] = Field(None, description="出库库位ID（单物料兼容）")
    items: Optional[List[OutboundOrderItemRequest]] = Field(None, description="物料明细列表（多物料）")
    request_id: Optional[int] = Field(None, description="关联申请单ID（领用出库需要）")
    destination_warehouse: Optional[str] = Field(None, description="目标库房（调拨出库需要）", max_length=50)
    recipient_name: Optional[str] = Field(None, description="领用人", max_length=50)
    recipient_department: Optional[str] = Field(None, description="领用部门", max_length=50)
    save_as_draft: Optional[bool] = Field(False, description="是否保存为草稿（默认直接提交审核）")
    reason: Optional[str] = Field(None, description="出库原因", max_length=200)

    class Config:
        schema_extra = {
            "example": {
                "outbound_type": "requisition",
                "items": [{"material_id": 1, "quantity": 50.0, "location_id": 1}],
                "reason": "维修设备"
            }
        }


class ApproveOutboundOrderRequest(BaseModel):
    """审核出库单请求"""
    action: str = Field(..., pattern="^(approve|reject)$", description="审核动作")
    comment: Optional[str] = Field(None, description="审核意见", max_length=500)

    class Config:
        schema_extra = {
            "example": {
                "action": "approve",
                "comment": "批准领用"
            }
        }


class CancelOutboundOrderRequest(BaseModel):
    """作废出库单请求"""
    reason: Optional[str] = Field(None, description="作废原因", max_length=200)

    class Config:
        schema_extra = {
            "example": {
                "reason": "领用申请已取消"
            }
        }


# ============================================================================
# 库存检查接口
# ============================================================================

@router.post("/inventory/check", summary="检查库存是否充足")
async def check_inventory(
    material_id: int = Query(..., description="物资ID"),
    required_quantity: float = Query(..., gt=0, description="需求数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    检查物资库存是否充足

    返回库存信息和可用库位
    """
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "inventory:view", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        is_available, available_qty, locations = OutboundService.check_inventory_available(
            material_id=material_id,
            required_quantity=required_quantity,
            db=db
        )

        return APIResponse(
            code=0,
            message="库存检查成功",
            data={
                "material_id": material_id,
                "required_quantity": required_quantity,
                "is_available": is_available,
                "available_quantity": available_qty,
                "locations": locations
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"库存检查异常 | 物资ID: {material_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"库存检查失败: {str(e)}")


@router.get("/fifo-recommend", summary="FIFO库位推荐")
async def fifo_recommend(
    material_id: int = Query(..., description="物料ID"),
    quantity: float = Query(..., gt=0, description="需求数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    根据 FIFO（先进先出）原则推荐出库库位。

    按最早入库时间排序，推荐从最早入库的库位优先出库。
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        recommendations = OutboundService.get_fifo_recommendation(
            material_id=material_id,
            required_quantity=quantity,
            db=db
        )

        return APIResponse(
            code=0,
            message="获取FIFO推荐成功",
            data={
                "material_id": material_id,
                "required_quantity": quantity,
                "recommendations": recommendations,
                "total_available": sum(r["available_qty"] for r in recommendations),
                "total_suggested": sum(r["suggested_qty"] for r in recommendations),
                "sufficient": sum(r["available_qty"] for r in recommendations) >= quantity
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"FIFO推荐异常 | 物资ID: {material_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"FIFO推荐失败: {str(e)}")


# ============================================================================
# 出库单创建和管理接口
# ============================================================================

@router.post("/orders", summary="创建出库单", status_code=http_status.HTTP_201_CREATED)
async def create_outbound_order(
    request: CreateOutboundOrderRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    创建出库单

    支持多种类型：
    - requisition: 物资领用（需要审核）
    - maintenance: 维修出库（自动出库）
    - transfer_out: 调拨出库（自动出库）
    - inventory_loss: 盘亏出库（自动出库）

    权限要求：warehouse_manager
    """
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            logger.warning(f"无权限创建出库单 | 用户ID: {current_user.id}")
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg, outbound_order = OutboundService.create_outbound_order(
            outbound_type=request.outbound_type,
            material_id=request.material_id,
            quantity=request.quantity,
            location_id=request.location_id,
            operator_id=current_user.id,
            request_id=request.request_id,
            destination_warehouse=request.destination_warehouse,
            reason=request.reason,
            recipient_name=request.recipient_name,
            recipient_department=request.recipient_department,
            save_as_draft=request.save_as_draft,
            items=[item.dict() for item in request.items] if request.items else None,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        return APIResponse(
            code=0,
            message="出库单创建成功",
            data=OutboundService.format_outbound_order(outbound_order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建出库单异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建出库单失败: {str(e)}")


@router.post("/create-and-submit", summary="创建并提交出库单", status_code=http_status.HTTP_201_CREATED)
async def create_and_submit_outbound_order(
    request: CreateOutboundOrderRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            logger.warning(f"无权限创建并提交出库单 | 用户ID: {current_user.id}")
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        # 直接提交（不保存为草稿）
        request.save_as_draft = False
        success, msg, outbound_order = OutboundService.create_outbound_order(
            outbound_type=request.outbound_type,
            material_id=request.material_id,
            quantity=request.quantity,
            location_id=request.location_id,
            operator_id=current_user.id,
            request_id=request.request_id,
            destination_warehouse=request.destination_warehouse,
            reason=request.reason,
            recipient_name=request.recipient_name,
            recipient_department=request.recipient_department,
            save_as_draft=False,
            items=[item.dict() for item in request.items] if request.items else None,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        return APIResponse(
            code=0,
            message="出库单创建并提交成功",
            data=OutboundService.format_outbound_order(outbound_order)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建并提交出库单异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建并提交出库单失败: {str(e)}")


@router.get("/orders", summary="获取出库单列表")
async def get_outbound_orders(
    outbound_type: Optional[str] = Query(None, pattern="^(requisition|maintenance|transfer_out|inventory_loss|direct_issue)$", description="出库类型"),
    status: Optional[str] = Query(None, description="单据状态"),
    material_id: Optional[int] = Query(None, description="物资ID"),
    order_no: Optional[str] = Query(None, description="出库单号"),
    start_date: Optional[str] = Query(None, description="开始日期（YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（YYYY-MM-DD）"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取出库单列表（分页、多条件筛选）

    权限要求：warehouse_manager
    """
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:view", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        # 解析日期
        start_datetime = None
        end_datetime = None
        if start_date:
            try:
                start_datetime = datetime.fromisoformat(start_date)
            except ValueError:
                raise HTTPException(status_code=400, detail="开始日期格式不正确")

        if end_date:
            try:
                end_datetime = datetime.fromisoformat(end_date)
            except ValueError:
                raise HTTPException(status_code=400, detail="结束日期格式不正确")

        orders, total = OutboundService.get_outbound_order_list(
            outbound_type=outbound_type,
            status=status,
            material_id=material_id,
            order_no=order_no,
            start_date=start_datetime,
            end_date=end_datetime,
            page=page,
            page_size=page_size,
            db=db
        )

        return APIResponse(
            code=0,
            message="获取出库单列表成功",
            data={
                "list": orders,
                "total": total,
                "page": page,
                "page_size": page_size,
                "pages": (total + page_size - 1) // page_size
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取出库单列表异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取出库单列表失败: {str(e)}")


@router.get("/orders/{order_id}", summary="获取出库单详情")
async def get_outbound_order_detail(
    order_id: int = Path(..., description="出库单ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取出库单详情"""
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:view", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()
        if not order:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="出库单不存在")

        return APIResponse(
            code=0,
            message="获取出库单详情成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取出库单详情异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取出库单详情失败: {str(e)}")


# ============================================================================
# 出库单审核接口（针对领用出库）
# ============================================================================

@router.post("/orders/{order_id}/approve", summary="批准出库单")
async def approve_outbound_order(
    order_id: int = Path(..., description="出库单ID"),
    request: ApproveOutboundOrderRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    批准出库单

    权限要求：department_leader（批准领用出库）
    """
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:approve", db):
            logger.warning(f"无权限批准出库单 | 用户ID: {current_user.id}")
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg = OutboundService.approve_outbound_order(
            outbound_order_id=order_id,
            approver_id=current_user.id,
            action=request.action,
            comment=request.comment,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()

        return APIResponse(
            code=0,
            message=f"出库单{request.action}成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批准出库单异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"批准失败: {str(e)}")


# ============================================================================
# 执行出库接口（已批准 → 实际出库）
# ============================================================================

@router.post("/orders/{order_id}/execute", summary="执行出库")
async def execute_outbound_order(
    order_id: int = Path(..., description="出库单ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    执行出库（已批准的单据实际出库，扣除库存）

    权限要求：warehouse_manager
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            logger.warning(f"无权限执行出库 | 用户ID: {current_user.id}")
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg = OutboundService.execute_outbound_order(
            outbound_order_id=order_id,
            operator_id=current_user.id,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()

        # 执行出库后自动同步到NC6.5
        if order.status == "out_of_stock":
            sync_success, sync_msg = NcSyncService.sync_outbound_to_nc(order_id, db)
            logger.info(f"自动同步出库单到NC6.5 | 出库单: {order.outbound_no} | 结果: {sync_success}")

        return APIResponse(
            code=0,
            message="出库单执行成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"执行出库异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"执行出库失败: {str(e)}")


# ============================================================================
# 出库单作废接口
# ============================================================================

@router.post("/orders/{order_id}/cancel", summary="作废出库单")
async def cancel_outbound_order(
    order_id: int = Path(..., description="出库单ID"),
    request: CancelOutboundOrderRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    作废出库单

    权限要求：warehouse_manager
    """
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:cancel", db):
            logger.warning(f"无权限作废出库单 | 用户ID: {current_user.id}")
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg = OutboundService.cancel_outbound_order(
            outbound_order_id=order_id,
            cancelled_by=current_user.id,
            reason=request.reason,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()

        return APIResponse(
            code=0,
            message="出库单作废成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"作废出库单异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"作废出库单失败: {str(e)}")


@router.post("/orders/{order_id}/submit", summary="提交出库单审核")
async def submit_outbound_order(
    order_id: int = Path(..., description="出库单ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    提交出库单审核（草稿 → 待审核）

    权限要求：warehouse_manager
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg = OutboundService.submit_outbound_order(
            outbound_order_id=order_id,
            operator_id=current_user.id,
            db=db
        )

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()

        return APIResponse(
            code=0,
            message="提交审核成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"提交出库单审核异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"提交审核失败: {str(e)}")


# ============================================================================
# 拣货单/PDA接口
# ============================================================================

@router.get("/picking/orders", summary="获取待拣货出库单")
async def get_picking_orders(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    查询待拣货的出库单（status=approved 或 status=out_of_stock）。

    权限要求：outbound:create
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        query = db.query(OutboundOrder).filter(
            OutboundOrder.status.in_(["approved", "out_of_stock"])
        ).order_by(OutboundOrder.created_at.desc())

        total = query.count()
        orders = query.offset((page - 1) * page_size).limit(page_size).all()

        return APIResponse(
            code=0,
            message="获取待拣货出库单成功",
            data={
                "list": [OutboundService.format_outbound_order(o) for o in orders],
                "total": total,
                "page": page,
                "page_size": page_size
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取待拣货出库单异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取待拣货出库单失败: {str(e)}")


@router.post("/picking/{order_id}/verify-item", summary="扫码核验拣货项")
async def verify_picking_item(
    order_id: int = Path(..., description="出库单ID"),
    material_code: str = Query(..., description="扫码得到的物料编码"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    扫码核验单个拣货项。

    根据物料编码匹配出库单明细，返回匹配结果。
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="出库单不存在")

        items = db.query(OutboundOrderItem).filter(
            OutboundOrderItem.order_id == order_id
        ).all()

        # 查找匹配的物料
        from app.models import Material
        material = db.query(Material).filter(Material.code == material_code).first()
        if not material:
            return APIResponse(code=1, message="未找到该编码对应的物料", data={"matched": False})

        matched_item = None
        for item in items:
            if item.material_id == material.id:
                matched_item = item
                break

        if not matched_item:
            return APIResponse(
                code=1, message="该物料不在当前出库单中", data={"matched": False}
            )

        return APIResponse(
            code=0,
            message="核验成功",
            data={
                "matched": True,
                "material_id": material.id,
                "material_code": material.code,
                "material_name": material.name,
                "expected_quantity": float(matched_item.quantity),
                "location_id": matched_item.location_id
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"扫码核验拣货项异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"核验失败: {str(e)}")


@router.post("/picking/{order_id}/complete", summary="完成拣货")
async def complete_picking(
    order_id: int = Path(..., description="出库单ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    完成拣货。

    将出库单状态从 approved 更新为 out_of_stock（已出库）。
    """
    try:
        if not PermissionService.check_permission(current_user.id, "outbound:create", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="出库单不存在")

        if order.status != "approved":
            raise HTTPException(status_code=400, detail=f"当前状态({order.status})不允许完成拣货，仅 approved 状态可完成拣货")

        success, msg = OutboundService.execute_outbound_order(
            outbound_order_id=order_id,
            operator_id=current_user.id,
            db=db
        )
        if not success:
            raise HTTPException(status_code=400, detail=msg)

        return APIResponse(
            code=0,
            message="拣货完成，出库成功",
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"完成拣货异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"完成拣货失败: {str(e)}")


# ============================================================================
# NC6.5同步接口
# ============================================================================

@router.post("/orders/{order_id}/sync-to-nc", summary="同步出库单到NC6.5")
async def sync_outbound_to_nc(
    order_id: int = Path(..., description="出库单ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    手动同步出库单到用友NC6.5系统

    权限要求：warehouse_manager或super_admin
    """
    try:
        # 权限检查
        if not PermissionService.check_role(current_user.id, "warehouse_manager", db) and current_user.role != "super_admin":
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        success, msg = NcSyncService.sync_outbound_to_nc(order_id, db)

        if not success:
            raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=msg)

        order = db.query(OutboundOrder).filter(OutboundOrder.id == order_id).first()

        return APIResponse(
            code=0,
            message=msg,
            data=OutboundService.format_outbound_order(order)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"同步出库单到NC6.5异常 | 出库单ID: {order_id} | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"同步失败: {str(e)}")


# ============================================================================
# 库存操作历史记录接口
# ============================================================================

@router.get("/orders/history/list", summary="获取出库单操作历史")
async def get_outbound_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(50, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取出库单操作历史记录"""
    try:
        # 权限检查
        if not PermissionService.check_permission(current_user.id, "outbound:view", db):
            raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="无权限执行此操作")

        logs, total = OperationLog.get_logs(
            action="create_outbound_order",
            module="outbound_management",
            page=page,
            page_size=page_size,
            db=db
        )

        return APIResponse(
            code=0,
            message="获取出库单操作历史成功",
            data={
                "list": logs,
                "total": total,
                "page": page,
                "page_size": page_size,
                "pages": (total + page_size - 1) // page_size
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取出库单操作历史异常 | 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取出库单操作历史失败: {str(e)}")
