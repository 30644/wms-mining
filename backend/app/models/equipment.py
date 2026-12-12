"""设备台账与备件 BOM 模型"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Equipment(Base):
    """设备台账"""
    __tablename__ = 'equipments'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False, index=True, comment='设备编码')
    name = Column(String(100), nullable=False, comment='设备名称')
    model = Column(String(100), comment='规格型号')
    location_desc = Column(String(200), comment='安装位置')
    status = Column(String(30), default='running', comment='运行状态: running/idle/maintenance/scrapped')
    description = Column(Text, comment='设备描述')
    created_by = Column(Integer, ForeignKey('users.id'), comment='创建人ID')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    creator = relationship('User', foreign_keys=[created_by])
    spare_parts = relationship(
        'EquipmentSparePart', back_populates='equipment', cascade='all, delete-orphan'
    )


class EquipmentSparePart(Base):
    """设备备件 BOM：设备与物料的关联关系"""
    __tablename__ = 'equipment_spare_parts'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    equipment_id = Column(Integer, ForeignKey('equipments.id'), nullable=False, index=True, comment='设备ID')
    material_id = Column(Integer, ForeignKey('materials.id'), nullable=False, index=True, comment='备件物料ID')
    quantity = Column(Integer, default=1, comment='单台用量')
    remark = Column(String(200), comment='备注')
    created_at = Column(DateTime, default=datetime.now)

    equipment = relationship('Equipment', back_populates='spare_parts')
    material = relationship('Material')