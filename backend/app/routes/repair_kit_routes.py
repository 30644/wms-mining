"""
维修包管理路由
- 维修包 CRUD
- 一键发放出库
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.auth import get_current_user
from app.utils.business_tools import PermissionService
from app.utils.logger import logger
from app.services.repair_kit_service import RepairKitService

router = APIRouter()


# ========== Request Models ==========

class RepairKitItemRequest(BaseModel):
    material_id: int = Field(..., description="物料ID")
    quantity: float = Field(..., gt=0, description="数量")
    remark: Optional[str] = Field(None, description="备注")


class CreateRepairKitRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="维修包名称")
    description: Optional[str] = Field(None, description="描述")
    applicable_equipment: Optional[str] = Field(None, description="适用设备")
    items: List[RepairKitItemRequest] = Field(..., description="物料明细列表")


class UpdateRepairKitRequest(BaseModel):
    name: Optional[str] = Field(None, max_length=100, description="维修包名称")
    description: Optional[str] = Field(None, description="描述")
    applicable_equipment: Optional[str] = Field(None, description="适用设备")
    items: Optional[List[RepairKitItemRequest]] = Field(None, description="物料明细列表")


class IssueRepairKitRequest(BaseModel):
    warehouse_id: int = Field(..., description="出库仓库ID")
    recipient_name: Optional[str] = Field(None, description="领用人")
    recipient_department: Optional[str] = Field(None, description="领用部门")
    remark: Optional[str] = Field(None, description="备注")


# ========== Routes ==========

@router.post("", summary="创建维修包", status_code=status.HTTP_201_CREATED)
async def create_repair_kit(
    request: CreateRepairKitRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建维修包（权限: repair_kit:create）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:create', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        success, msg, kit = RepairKitService.create_kit(
            name=request.name,
            description=request.description,
            applicable_equipment=request.applicable_equipment,
            items=[item.dict() for item in request.items],
            operator_id=current_user.id,
            db=db
        )
        if not success:
            raise HTTPException(status_code=400, detail=msg)
        return {"code": 0, "message": msg, "data": {"id": kit.id, "code": kit.code}}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建维修包异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")


@router.put("/{kit_id}", summary="编辑维修包")
async def update_repair_kit(
    kit_id: int = Path(..., description="维修包ID"),
    request: UpdateRepairKitRequest = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """编辑维修包（权限: repair_kit:edit）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:edit', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        items = [item.dict() for item in request.items] if request.items else None
        success, msg = RepairKitService.update_kit(
            kit_id=kit_id,
            name=request.name,
            description=request.description,
            applicable_equipment=request.applicable_equipment,
            items=items,
            db=db
        )
        if not success:
            raise HTTPException(status_code=400, detail=msg)
        return {"code": 0, "message": msg}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新维修包异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


@router.delete("/{kit_id}", summary="删除维修包")
async def delete_repair_kit(
    kit_id: int = Path(..., description="维修包ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除维修包（软删除，权限: repair_kit:delete）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:delete', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        success, msg = RepairKitService.delete_kit(kit_id=kit_id, db=db)
        if not success:
            raise HTTPException(status_code=400, detail=msg)
        return {"code": 0, "message": msg}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除维修包异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/list", summary="维修包列表")
async def list_repair_kits(
    keyword: Optional[str] = Query(None, description="关键词搜索（名称/编码）"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取维修包分页列表（权限: repair_kit:view）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:view', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        items, total = RepairKitService.list_kits(
            keyword=keyword, is_active=is_active,
            page=page, page_size=page_size, db=db
        )
        return {
            "code": 0,
            "message": "获取成功",
            "data": {"list": items, "total": total, "page": page, "page_size": page_size}
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取维修包列表异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")


@router.get("/{kit_id}", summary="维修包详情")
async def get_repair_kit_detail(
    kit_id: int = Path(..., description="维修包ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取维修包详情（含物料明细，权限: repair_kit:view）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:view', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        data = RepairKitService.get_kit_detail(kit_id=kit_id, db=db)
        if not data:
            raise HTTPException(status_code=404, detail="维修包不存在")
        return {"code": 0, "message": "获取成功", "data": data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取维修包详情异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")


@router.post("/{kit_id}/issue", summary="发放维修包")
async def issue_repair_kit(
    kit_id: int = Path(..., description="维修包ID"),
    request: IssueRepairKitRequest = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发放维修包：一键创建出库单（权限: repair_kit:issue）"""
    try:
        if not PermissionService.check_permission(current_user.id, 'repair_kit:issue', db):
            raise HTTPException(status_code=403, detail='无权限执行此操作')

        success, msg, data = RepairKitService.issue_kit(
            kit_id=kit_id,
            warehouse_id=request.warehouse_id,
            recipient_name=request.recipient_name,
            recipient_department=request.recipient_department,
            remark=request.remark,
            operator_id=current_user.id,
            db=db
        )
        if not success:
            raise HTTPException(status_code=400, detail=msg)
        return {"code": 0, "message": msg, "data": data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"发放维修包异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"发放失败: {str(e)}")
