"""
维修包管理服务
- 维修包 CRUD
- 一键发放出库
"""
from typing import Optional, List, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime
from decimal import Decimal

from app.models import (
    RepairKit, RepairKitItem, Material, User, OutboundOrder
)
from app.services.outbound_service import OutboundService
from app.utils.logger import logger
from app.models.log import OperationLog
from app.database import beijing_now


class RepairKitService:
    """维修包管理服务"""

    @staticmethod
    def generate_code(db: Session) -> str:
        """生成维修包编码：RK-001 自增"""
        last = db.query(RepairKit).order_by(RepairKit.id.desc()).first()
        if last and last.code and last.code.startswith('RK-'):
            try:
                num = int(last.code.split('-')[1]) + 1
            except (IndexError, ValueError):
                num = 1
        else:
            num = 1
        code = f"RK-{num:03d}"
        # 防重复
        while db.query(RepairKit).filter(RepairKit.code == code).first():
            num += 1
            code = f"RK-{num:03d}"
        return code

    @staticmethod
    def create_kit(
        name: str,
        description: Optional[str],
        applicable_equipment: Optional[str],
        items: List[Dict],
        operator_id: int,
        db: Session
    ) -> Tuple[bool, str, Optional[RepairKit]]:
        """创建维修包"""
        try:
            if not name or not name.strip():
                return False, "维修包名称不能为空", None
            if not items:
                return False, "请添加至少一个物料", None

            total_cost = Decimal('0.00')
            for item in items:
                qty = item.get('quantity', 0)
                if not qty or float(qty) <= 0:
                    return False, f"物料数量必须大于0", None
                mat = db.query(Material).filter(Material.id == item['material_id']).first()
                if not mat:
                    return False, f"物料ID {item['material_id']} 不存在", None

            code = RepairKitService.generate_code(db)
            kit = RepairKit(
                code=code,
                name=name.strip(),
                description=description,
                applicable_equipment=applicable_equipment,
                total_cost=total_cost,
                is_active=True,
                created_by=operator_id,
                created_at=beijing_now(),
            )
            db.add(kit)
            db.flush()

            for item in items:
                db.add(RepairKitItem(
                    kit_id=kit.id,
                    material_id=item['material_id'],
                    quantity=Decimal(str(item['quantity'])),
                    remark=item.get('remark', ''),
                ))

            db.commit()
            logger.info(f"创建维修包: {code} {name}")
            return True, "创建成功", kit

        except Exception as e:
            db.rollback()
            logger.error(f"创建维修包异常: {str(e)}")
            return False, f"创建失败: {str(e)}", None

    @staticmethod
    def update_kit(
        kit_id: int,
        name: Optional[str],
        description: Optional[str],
        applicable_equipment: Optional[str],
        items: Optional[List[Dict]],
        db: Session
    ) -> Tuple[bool, str]:
        """编辑维修包"""
        try:
            kit = db.query(RepairKit).filter(RepairKit.id == kit_id).first()
            if not kit:
                return False, "维修包不存在"

            if name is not None:
                kit.name = name.strip()
            if description is not None:
                kit.description = description
            if applicable_equipment is not None:
                kit.applicable_equipment = applicable_equipment

            if items is not None:
                if not items:
                    return False, "请添加至少一个物料"
                # 删除旧明细
                db.query(RepairKitItem).filter(RepairKitItem.kit_id == kit_id).delete()
                # 添加新明细
                total_cost = Decimal('0.00')
                for item in items:
                    qty = item.get('quantity', 0)
                    if float(qty) <= 0:
                        return False, "物料数量必须大于0"
                    mat = db.query(Material).filter(Material.id == item['material_id']).first()
                    if not mat:
                        return False, f"物料ID {item['material_id']} 不存在"
                    db.add(RepairKitItem(
                        kit_id=kit_id,
                        material_id=item['material_id'],
                        quantity=Decimal(str(qty)),
                        remark=item.get('remark', ''),
                    ))
                kit.total_cost = total_cost

            kit.updated_at = beijing_now()
            db.commit()
            logger.info(f"更新维修包: {kit.code}")
            return True, "更新成功"

        except Exception as e:
            db.rollback()
            logger.error(f"更新维修包异常: {str(e)}")
            return False, f"更新失败: {str(e)}"

    @staticmethod
    def delete_kit(kit_id: int, db: Session) -> Tuple[bool, str]:
        """软删除维修包"""
        try:
            kit = db.query(RepairKit).filter(RepairKit.id == kit_id).first()
            if not kit:
                return False, "维修包不存在"
            kit.is_active = False
            kit.updated_at = beijing_now()
            db.commit()
            logger.info(f"删除维修包: {kit.code}")
            return True, "删除成功"
        except Exception as e:
            db.rollback()
            logger.error(f"删除维修包异常: {str(e)}")
            return False, f"删除失败: {str(e)}"

    @staticmethod
    def list_kits(
        keyword: Optional[str],
        is_active: Optional[bool],
        page: int,
        page_size: int,
        db: Session
    ) -> Tuple[List[Dict], int]:
        """分页查询维修包列表"""
        try:
            query = db.query(RepairKit)
            if keyword:
                like = f"%{keyword}%"
                query = query.filter(
                    (RepairKit.name.like(like)) | (RepairKit.code.like(like))
                )
            if is_active is not None:
                query = query.filter(RepairKit.is_active == is_active)

            total = query.count()
            kits = query.order_by(RepairKit.created_at.desc()).offset(
                (page - 1) * page_size
            ).limit(page_size).all()

            result = []
            for k in kits:
                item_count = len(k.items) if k.items else 0
                creator_name = k.creator.real_name if k.creator else None
                result.append({
                    'id': k.id,
                    'code': k.code,
                    'name': k.name,
                    'description': k.description,
                    'applicable_equipment': k.applicable_equipment,
                    'item_count': item_count,
                    'total_cost': float(k.total_cost) if k.total_cost else 0,
                    'is_active': k.is_active,
                    'creator_name': creator_name,
                    'created_at': k.created_at.strftime('%Y-%m-%d %H:%M:%S') if k.created_at else None,
                    'updated_at': k.updated_at.strftime('%Y-%m-%d %H:%M:%S') if k.updated_at else None,
                })
            return result, total
        except Exception as e:
            logger.error(f"查询维修包列表异常: {str(e)}")
            return [], 0

    @staticmethod
    def get_kit_detail(kit_id: int, db: Session) -> Optional[Dict]:
        """获取维修包详情（含物料明细）"""
        try:
            kit = db.query(RepairKit).filter(RepairKit.id == kit_id).first()
            if not kit:
                return None

            creator_name = kit.creator.real_name if kit.creator else None
            items = []
            for item in (kit.items or []):
                mat = item.material
                items.append({
                    'id': item.id,
                    'material_id': item.material_id,
                    'material_code': mat.code if mat else None,
                    'material_name': mat.name if mat else None,
                    'specification': mat.specification if mat else None,
                    'unit': mat.unit if mat else None,
                    'quantity': float(item.quantity) if item.quantity else 0,
                    'remark': item.remark,
                })

            return {
                'id': kit.id,
                'code': kit.code,
                'name': kit.name,
                'description': kit.description,
                'applicable_equipment': kit.applicable_equipment,
                'total_cost': float(kit.total_cost) if kit.total_cost else 0,
                'is_active': kit.is_active,
                'creator_name': creator_name,
                'created_at': kit.created_at.strftime('%Y-%m-%d %H:%M:%S') if kit.created_at else None,
                'updated_at': kit.updated_at.strftime('%Y-%m-%d %H:%M:%S') if kit.updated_at else None,
                'items': items,
            }
        except Exception as e:
            logger.error(f"获取维修包详情异常: {str(e)}")
            return None

    @staticmethod
    def issue_kit(
        kit_id: int,
        warehouse_id: int,
        recipient_name: Optional[str],
        recipient_department: Optional[str],
        remark: Optional[str],
        operator_id: int,
        db: Session
    ) -> Tuple[bool, str, Optional[Dict]]:
        """发放维修包：为每个物料创建出库单"""
        try:
            kit = db.query(RepairKit).filter(
                RepairKit.id == kit_id,
                RepairKit.is_active == True
            ).first()
            if not kit:
                return False, "维修包不存在或已停用", None

            if not kit.items:
                return False, "维修包没有物料明细", None

            outbound_items = []
            errors = []
            for item in kit.items:
                qty = float(item.quantity)
                mat = item.material
                if not mat:
                    errors.append(f"物料ID {item.material_id} 不存在")
                    continue

                # 查找可用库位
                recommendations = OutboundService.get_fifo_recommendation(
                    material_id=item.material_id,
                    required_quantity=qty,
                    db=db
                )
                if not recommendations:
                    errors.append(f"{mat.name or mat.code} 库存不足")
                    continue

                # 取推荐的第一个库位
                loc = recommendations[0]
                outbound_items.append({
                    'material_id': item.material_id,
                    'quantity': qty,
                    'location_id': loc['location_id'],
                })

            if not outbound_items:
                return False, f"所有物料均库存不足: {'; '.join(errors)}", None

            reason_parts = [f"维修包发放: {kit.code} {kit.name}"]
            if remark:
                reason_parts.append(remark)

            # 调用出库服务
            success, msg, order = OutboundService.create_outbound_order(
                outbound_type='maintenance',
                material_id=outbound_items[0]['material_id'],
                quantity=outbound_items[0]['quantity'],
                location_id=outbound_items[0]['location_id'],
                operator_id=operator_id,
                reason=' | '.join(reason_parts),
                recipient_name=recipient_name,
                recipient_department=recipient_department,
                items=outbound_items,
                save_as_draft=False,
                db=db
            )

            if not success:
                return False, msg, None

            # 记录操作日志
            try:
                db.add(OperationLog(
                    user_id=operator_id,
                    action='issue_repair_kit',
                    resource_type='repair_kit',
                    resource_id=kit_id,
                    detail=f"发放维修包 {kit.code} {kit.name} → 出库单 {order.outbound_no}",
                ))
                db.commit()
            except Exception:
                db.rollback()

            warn_msg = f"（{'; '.join(errors)}）" if errors else ""
            result = {
                'outbound_id': order.id,
                'outbound_no': order.outbound_no,
                'issue_count': len(outbound_items),
                'warnings': errors,
            }
            return True, f"发放成功{warn_msg}", result

        except Exception as e:
            db.rollback()
            logger.error(f"发放维修包异常: {str(e)}")
            return False, f"发放失败: {str(e)}", None
