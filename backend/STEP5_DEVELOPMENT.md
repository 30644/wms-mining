"""
第五步开发完成文档
出入库核心业务模块完整编码实现
"""

# ============================================================================

# 一、项目概述

# ============================================================================

本步骤完成了智能仓储WMS系统的第五步开发：出入库核心业务模块完整实现。

开发内容包括：

1. 物资基础档案完整业务层和控制层
2. 全类型入库业务开发
3. 全类型出库业务开发
4. 单据全生命周期管理
5. 库存并发安全控制
6. 细粒度权限控制
7. 用友NC6.5财务系统对接
8. 完善全流程业务校验

# ============================================================================

# 二、项目结构

# ============================================================================

后端项目结构：
warehouse-management-system/
├── backend/
│ ├── app/
│ │ ├── models/
│ │ │ └── **init**.py # 数据模型（扩展了InboundOrder、OutboundOrder）
│ │ ├── routes/
│ │ │ ├── material.py # 物资档案API （新增）
│ │ │ ├── inbound_business.py # 入库业务API （新增）
│ │ │ ├── outbound_business.py # 出库业务API （新增）
│ │ │ ├── inbound.py # 入库管理API（已有）
│ │ │ ├── inventory.py # 库存管理API（已有）
│ │ │ └── ...
│ │ ├── services/
│ │ │ ├── material_service.py # 物资档案服务 （新增）
│ │ │ ├── inbound_service.py # 入库业务服务 （新增）
│ │ │ ├── outbound_service.py # 出库业务服务 （新增）
│ │ │ ├── nc_sync_service.py # NC6.5同步服务 （新增）
│ │ │ └── auth_service.py # 认证服务（已有）
│ │ ├── utils/
│ │ │ ├── business_tools.py # 权限和并发控制工具 （新增）
│ │ │ ├── auth.py # 认证工具（已有）
│ │ │ └── logger.py # 日志工具（已有）
│ │ ├── schemas/
│ │ │ └── common.py # 通用数据模型（已有）
│ │ ├── config.py # 全局配置（已更新）
│ │ ├── database.py # 数据库连接（已有）
│ │ ├── exception_handlers.py # 异常处理（已有）
│ │ └── main.py # 应用入口（已更新）
│ ├── requirements.txt
│ ├── README.md
│ ├── database_schema.sql # 数据库结构

# ============================================================================

# 三、核心业务流程说明

# ============================================================================

### 3.1 物资档案管理流程

创建流程：

1. 检查物资分类是否存在
2. 检查物资编码是否重复
3. 检查物资名称是否重复（同分类内）
4. 创建物资档案记录
5. 记录操作日志
6. 返回物资信息

修改流程：

1. 检查物资是否存在
2. 检查是否有相关业务单据（防止修改影响）
3. 更新指定字段
4. 记录修改前的值用于审计
5. 提交事务
6. 记录操作日志

查询流程：

1. 构建动态SQL查询条件
2. 支持按分类、名称、编码、启用状态筛选
3. 实现分页返回
4. 实时查询库存数量

库存预警检查：

1. 查询物资总库存
2. 与安全库存阈值对比
3. 与预警阈值对比
4. 返回预警级别和信息

### 3.2 入库业务流程（全类型）

#### 采购入库 (Procurement)

流程：创建 -> 采购审核 -> 技术审核 -> 库管确认 -> 入库完成

1. 创建入库单
   - 验证物资是否存在且启用
   - 验证库位是否存在且启用
   - 验证库位容量
   - 检查必填字段（采购入库必须有供应商）
   - 自动生成单号（格式：CG20260421001）
   - 状态设为：pending_procurement_review

2. 采购员审核
   - 检查权限：inbound:review_procurement
   - 验证单据状态
   - 审批通过 -> pending_technical_review
   - 审批驳回 -> procurement_rejected
   - 记录审核意见和审核人

3. 技术员审核
   - 检查权限：inbound:review_technical
   - 检查物资技术参数是否符合要求
   - 审批通过 -> pending_warehouse_confirm
   - 审批驳回 -> technical_rejected
   - 记录审核意见和审核人

4. 库管确认入库（更新库存）
   - 检查权限：inbound:confirm
   - 再次验证库存充足性
   - 获取库位行级锁（防止并发冲突）
   - 库存数量增加
   - 状态设为：in_stock
   - 自动触发NC6.5同步

#### 调拨入库 (Transfer In)

流程：创建 -> 库管确认 -> 入库完成

单号格式：ZB20260421001

- 无需采购和技术审核
- 直接进入库管确认阶段
- 需要指定源库房信息

#### 退库入库 (Return)

流程：创建 -> 库管确认 -> 入库完成

单号格式：TH20260421001

- 无需审核流程
- 直接进入库管确认阶段
- 用于退货、退货入库

#### 盘盈入库 (Inventory Gain)

流程：创建 -> 库管确认 -> 入库完成

单号格式：PY20260421001

- 无需审核流程
- 用于库存盘点后的多出物资入库
- 需要提供原因说明

### 3.3 出库业务流程（全类型）

#### 物资领用 (Requisition)

流程：创建 -> 审核 -> 出库完成

1. 创建出库单
   - 验证物资是否存在
   - 检查单次最大领用量限制
   - 验证库位库存充足
   - 确认关联的领料申请单已批准
   - 自动生成单号（格式：LY20260421001）
   - 状态设为：pending_approval

2. 审批出库
   - 检查权限：outbound:approve
   - 验证单据状态
   - 再次检查库存
   - 获取库位行级锁
   - 库存数量减少
   - 状态设为：out_of_stock
   - 自动触发NC6.5同步
   - 如果驳回 -> rejected

#### 维修出库 (Maintenance)

流程：创建 -> 自动出库

单号格式：WX20260421001

- 无需审核流程
- 创建时直接执行出库，更新库存
- 用于设备维修物资

#### 调拨出库 (Transfer Out)

流程：创建 -> 自动出库

单号格式：ZB20260421001

- 无需审核流程
- 创建时直接执行出库，更新库存
- 用于库房间物资转移
- 需要指定目标库房

#### 盘亏出库 (Inventory Loss)

流程：创建 -> 自动出库

单号格式：PK20260421001

- 无需审核流程
- 创建时直接执行出库，更新库存
- 用于库存盘点后的缺少物资记录
- 需要提供原因说明

### 3.4 单据全生命周期管理

入库单状态转移图：
pending_procurement_review
↓ (approve)
pending_technical_review
↓ (approve)
pending_warehouse_confirm
↓ (approve)
in_stock (完成)

        (reject at any stage → procurement_rejected/technical_rejected/cancelled)

出库单状态转移图：
pending_approval (仅领用出库)
↓ (approve)
out_of_stock (完成)

    (reject → rejected)
    (cancel → cancelled, 恢复库存)

自动出库类型直接进入：out_of_stock

# ============================================================================

# 四、细粒度权限控制规则

# ============================================================================

### 角色权限映射

1. warehouse_manager (库管员) - 完全权限
   - material:create, update, delete, view
   - inbound:create, review\_\*, confirm, cancel, view
   - outbound:create, approve, cancel, view
   - inventory:view, transfer, check
   - 所有库存操作权限

2. procurement_officer (采购员) - 采购权限
   - inbound:create （创建采购入库）
   - inbound:review_procurement （采购审核）
   - inbound:view

3. technical_engineer (技术员) - 技术权限
   - inbound:review_technical （技术审核）
   - inbound:view
   - outbound:view
   - inventory:view

4. employee (普通员工) - 基础权限
   - outbound:create （创建出库申请）
   - outbound:view
   - inventory:view

5. team_leader (班组长) - 班组权限
   - outbound:create （批量创建出库申请）
   - outbound:view
   - inventory:view
   - report:consumption （查看消耗报表）

6. department_leader (部门领导) - 领导权限
   - outbound:approve （批准出库）
   - outbound:view
   - inventory:view
   - report:consumption, cost （查看报表）

7. super_admin (超级管理员) - 所有权限

### 权限检查流程

1. 获取当前用户
2. 检查用户是否启用
3. 检查用户角色
4. 根据角色检查具体权限
5. 如果权限不足，返回403 Forbidden

```python
# 权限检查示例
if not PermissionService.check_permission(current_user["id"], "inbound:create", db):
    raise HTTPException(status_code=403, detail="无权限执行此操作")
```

# ============================================================================

# 五、库存并发安全控制规则

# ============================================================================

### 并发控制机制

1. 行级锁（Row-Level Lock）
   - 使用SQLAlchemy的 `.with_for_update()` 获取行级锁
   - 在库存更新操作中使用
   - 防止并发修改导致的库存错误

2. 事务隔离
   - 所有库存变动操作都包含在数据库事务中
   - 使用默认隔离级别（READ COMMITTED）
   - 异常发生时自动回滚

3. 乐观锁机制（预留）
   - 可通过版本号字段实现
   - 当库存被修改时版本号递增

### 库存检查规则

1. 禁止负库存
   - 出库前必须检查库位库存充足
   - 库存数量不允许为负数
   - 如果库存不足，拦截出库操作

2. 库存一致性检查
   - 定期检查是否存在负库存
   - 验证库存总数是否匹配

3. 并发冲突处理
   - 获取锁时使用 `nowait=False`
   - 如果无法获得锁，等待指定时间后重试
   - 超过重试次数则返回错误

### 并发控制代码示例

```python
# 入库时更新库存
inventory = db.query(Inventory).filter(
    and_(
        Inventory.material_id == material_id,
        Inventory.location_id == location_id
    )
).with_for_update().first()  # 获取行级锁

if inventory:
    inventory.quantity += quantity
else:
    new_inventory = Inventory(
        material_id=material_id,
        location_id=location_id,
        quantity=quantity
    )
    db.add(new_inventory)

db.commit()  # 提交事务
```

# ============================================================================

# 六、业务风控规则

# ============================================================================

### 1. 禁止重复审核

- 每个审核阶段只能审核一次
- 再次审核时检查状态
- 如果状态已变更，拒绝操作

### 2. 禁止修改已审核单据

- 入库单审核通过后禁止修改
- 出库单批准后禁止修改
- 只允许作废，不允许修改

### 3. 禁止无流程私自操作库存

- 所有库存变动必须通过正规单据
- 不允许直接修改库存表
- 所有操作必须记录日志

### 4. 超量领用拦截

- 检查单次最大领用量限制
- 如果超过限制，拒绝创建出库单

### 5. 库存充足验证

- 出库前必须验证库位库存充足
- 领用出库的库位库存必须满足需求
- 防止出现负库存情况

### 6. 审核权限隔离

- 采购员只能做采购审核
- 技术员只能做技术审核
- 库管只能做库位确认
- 领导只能批准出库申请

### 7. 部门数据隔离（预留）

- 可根据部门隔离库存数据
- 各部门的库存独立管理

# ============================================================================

# 七、用友NC6.5对接规则

# ============================================================================

### 7.1 数据同步类型

1. 入库单同步
   - 触发时机：入库单状态变为 in_stock
   - 同步内容：物资编码、数量、供应商、批次等
   - 入库类型映射：
     - procurement (01) - 采购入库
     - transfer_in (02) - 调拨入库
     - return (03) - 退库入库
     - inventory_gain (04) - 盘盈入库

2. 出库单同步
   - 触发时机：出库单状态变为 out_of_stock
   - 同步内容：物资编码、数量、目的地等
   - 出库类型映射：
     - requisition (01) - 物资领用
     - maintenance (02) - 维修出库
     - transfer_out (03) - 调拨出库
     - inventory_loss (04) - 盘亏出库

3. 库存同步
   - 定期同步物资总库存到NC
   - 包含安全库存和预警阈值

4. 物料信息同步
   - 新增物资档案时同步NC
   - 修改物资信息时更新NC

### 7.2 同步字段映射

#### 入库单同步字段

```
WMS字段                 NC字段
inbound_no         →   入库单号
inbound_type       →   入库类型编码
material_code      →   物资编码
material_name      →   物资名称
quantity           →   入库数量
unit               →   计量单位
supplier           →   供应商
warehouse_code     →   仓库编码
batch_info         →   批次信息
sync_time          →   同步时间
```

#### 出库单同步字段

```
WMS字段                 NC字段
outbound_no        →   出库单号
outbound_type      →   出库类型编码
material_code      →   物资编码
material_name      →   物资名称
quantity           →   出库数量
unit               →   计量单位
warehouse_code     →   仓库编码
destination        →   目的地
reason             →   原因
sync_time          →   同步时间
```

#### 库存同步字段

```
WMS字段                 NC字段
material_code      →   物资编码
total_quantity     →   库存总数
unit               →   计量单位
safety_stock       →   安全库存
warning_threshold  →   预警阈值
```

### 7.3 同步失败处理

1. 自动重试机制
   - 失败时自动标记为 RETRYING 状态
   - 定期执行重试任务
   - 最多重试 3 次
   - 每次重试间隔逐步增长

2. 异常记录
   - 记录每次同步的尝试次数
   - 保存错误信息用于调试
   - 记录最后同步时间

3. 手动同步
   - 提供手动同步接口
   - 允许库管手动触发同步
   - 用于同步失败时的人工干预

4. 同步状态跟踪
   - pending: 待同步
   - success: 已同步
   - failed: 同步失败
   - retrying: 重试中

### 7.4 API对接示例

```python
# 自动同步入库单到NC6.5
if inbound_order.status == 'in_stock':
    success, msg = NcSyncService.sync_inbound_to_nc(inbound_order_id, db)
    if success:
        logger.info(f"入库单已同步到NC6.5 | NC单号: {inbound_order.nc_order_no}")
    else:
        logger.warning(f"入库单同步到NC6.5失败 | 错误: {msg}")

# 手动同步
POST /api/inbound-business/orders/{order_id}/sync-to-nc
Response: {
    "code": 200,
    "message": "同步成功，NC单号: CG202604210001",
    "data": {...}
}

# 重试失败的同步
POST /api/sync/retry-failed
Response: {
    "total": 5,
    "success": 3,
    "failed": 2,
    "records": [...]
}
```

# ============================================================================

# 八、操作日志记录规范

# ============================================================================

### 8.1 日志记录的操作

1. 物资档案操作
   - create_material: 创建物资
   - update_material: 修改物资
   - delete_material: 删除物资

2. 入库业务操作
   - create_inbound_order: 创建入库单
   - review_inbound_approve: 审核通过
   - review_inbound_reject: 审核驳回
   - cancel_inbound_order: 作废入库单

3. 出库业务操作
   - create_outbound_order: 创建出库单
   - approve_outbound_approve: 批准出库
   - approve_outbound_reject: 驳回出库
   - cancel_outbound_order: 作废出库单

4. 库存操作
   - inventory_transfer: 库存调拨
   - inventory_check: 库存盘点

### 8.2 日志记录内容

```python
{
    "id": 123,                    # 日志ID
    "user_id": 1,                 # 操作用户ID
    "username": "admin",          # 用户名
    "action": "create_inbound_order",  # 操作类型
    "module": "inbound_management",    # 操作模块
    "related_id": 1,              # 相关业务ID
    "related_no": "CG20260421001",    # 相关业务单号
    "details": {                  # 操作详情
        "inbound_type": "procurement",
        "material_id": 1,
        "material_name": "液压油",
        "quantity": 100.0,
        "location_code": "WH1-A11-1-L"
    },
    "ip_address": "192.168.1.1",  # 操作IP
    "created_at": "2026-04-21 10:30:45"  # 操作时间
}
```

### 8.3 日志查询接口

```
GET /api/logs?action=create_inbound_order&module=inbound_management&page=1&page_size=20

响应示例：
{
    "code": 200,
    "message": "获取操作日志成功",
    "data": {
        "items": [...],
        "total": 100,
        "page": 1,
        "page_size": 20,
        "pages": 5
    }
}
```

# ============================================================================

# 九、API接口清单

# ============================================================================

### 物资档案API

POST /api/materials/categories 创建物资分类
GET /api/materials/categories 获取物资分类列表
POST /api/materials 创建物资档案
GET /api/materials 获取物资档案列表（分页、筛选）
GET /api/materials/{material_id} 获取物资档案详情
PUT /api/materials/{material_id} 修改物资档案
DELETE /api/materials/{material_id} 删除物资档案
GET /api/materials/{material_id}/inventory-warning 获取库存预警信息
GET /api/materials/warnings/list 获取库存预警列表
POST /api/materials/{material_id}/sync-to-nc 同步物料到NC6.5

### 入库业务API

POST /api/inbound-business/orders 创建入库单
GET /api/inbound-business/orders 获取入库单列表（分页、筛选）
GET /api/inbound-business/orders/{order_id} 获取入库单详情
POST /api/inbound-business/orders/{order_id}/procurement-review 采购审核
POST /api/inbound-business/orders/{order_id}/technical-review 技术审核
POST /api/inbound-business/orders/{order_id}/warehouse-confirm 库管确认入库
POST /api/inbound-business/orders/{order_id}/cancel 作废入库单
POST /api/inbound-business/orders/{order_id}/sync-to-nc 同步入库单到NC6.5

### 出库业务API

POST /api/outbound-business/inventory/check 检查库存是否充足
POST /api/outbound-business/orders 创建出库单
GET /api/outbound-business/orders 获取出库单列表（分页、筛选）
GET /api/outbound-business/orders/{order_id} 获取出库单详情
POST /api/outbound-business/orders/{order_id}/approve 批准出库
POST /api/outbound-business/orders/{order_id}/cancel 作废出库单
POST /api/outbound-business/orders/{order_id}/sync-to-nc 同步出库单到NC6.5
GET /api/outbound-business/orders/history/list 获取出库单操作历史

# ============================================================================

# 十、数据校验规则

# ============================================================================

### 创建入库单时的校验

1. 入库类型校验
   - 必须是：procurement, transfer_in, return, inventory_gain 之一

2. 物资校验
   - 物资必须存在
   - 物资必须启用（is_active = true）

3. 库位校验
   - 库位必须存在
   - 库位必须启用
   - 库位容量必须充足

4. 数量校验
   - 入库数量必须大于0
   - 不能超过库位容量

5. 业务字段校验
   - 采购入库：必须指定供应商
   - 调拨入库：必须指定源库房

### 创建出库单时的校验

1. 出库类型校验
   - 必须是：requisition, maintenance, transfer_out, inventory_loss 之一

2. 物资校验
   - 物资必须存在
   - 物资必须启用

3. 库位库存校验
   - 库位必须存在
   - 库位库存必须充足
   - 禁止出现负库存

4. 数量校验
   - 出库数量必须大于0
   - 不能超过单次最大领用量

5. 业务字段校验
   - 领用出库：必须关联已批准的申请单
   - 调拨出库：必须指定目标库房
   - 其他类型：必须提供原因说明

# ============================================================================

# 十一、测试场景

# ============================================================================

### 入库测试场景

1. 采购入库完整流程
   - 创建采购入库单
   - 采购员审核通过
   - 技术员审核通过
   - 库管确认入库
   - 验证库存增加

2. 采购入库驳回流程
   - 创建采购入库单
   - 采购员审核驳回
   - 验证单据状态为 procurement_rejected

3. 调拨入库流程
   - 创建调拨入库单
   - 库管直接确认入库
   - 验证库存增加

4. 库位容量限制测试
   - 创建入库单超过库位容量
   - 验证返回容量限制错误

### 出库测试场景

1. 物资领用完整流程
   - 创建出库单
   - 领导批准出库
   - 验证库存减少

2. 物资领用驳回流程
   - 创建出库单
   - 领导驳回出库
   - 验证库存不变

3. 库存不足测试
   - 创建出库单超过库存
   - 验证返回库存不足错误

4. 超量领用拦截测试
   - 创建出库单超过单次最大领用量
   - 验证返回超量错误

5. 维修出库自动出库
   - 创建维修出库单
   - 验证库存直接减少
   - 验证单据状态为 out_of_stock

### 权限测试场景

1. 无权限操作测试
   - 采购员创建入库单（应成功）
   - 采购员创建出库单（应失败）
   - 库管做采购审核（应失败）

2. 角色隔离测试
   - 普通员工权限限制
   - 班组长权限限制
   - 技术员权限限制

### 并发测试场景

1. 库存并发更新
   - 多个用户同时创建出库单
   - 验证库存数据一致性
   - 验证不出现负库存

2. 库位行级锁
   - 同时对同一库位进行出入库
   - 验证操作序列化执行
   - 验证数据准确性

# ============================================================================

# 十二、性能优化建议

# ============================================================================

1. 数据库索引
   - 在 inbound_no、outbound_no 上创建索引
   - 在 status、created_at 上创建索引
   - 在 material_id、location_id 上创建索引

2. 查询优化
   - 使用分页查询，避免一次加载大量数据
   - 使用关联查询减少数据库往返次数
   - 定期更新统计信息

3. 缓存策略
   - 缓存物资档案信息（30分钟过期）
   - 缓存库存汇总数据（10分钟过期）
   - 缓存用户权限信息（1小时过期）

4. 异步处理
   - NC6.5同步使用异步任务
   - 操作日志异步写入
   - 定期一致性检查异步执行

5. 连接池
   - 配置合理的数据库连接池大小
   - 根据并发数调整

# ============================================================================

# 十三、第六步开发计划

# ============================================================================

第六步将继续开发以下内容：

1. 领料申请完整流程
   - 员工创建领料申请
   - 班长/领导批准
   - 库管执行出库
   - 统计消耗数据

2. 库存盘点模块
   - 创建盘点任务
   - 扫描确认库存
   - 生成盘点报告
   - 自动生成调整单

3. 库存调拨管理
   - 库位间物资转移
   - 库房间物资转移
   - 调拨审核流程
   - 调拨历史记录

4. 报表统计模块
   - 消耗统计报表
   - 库存趋势分析
   - 成本统计报表
   - 预警统计报表

5. 前端功能开发
   - 物资档案管理界面
   - 入出库业务操作界面
   - 库存查询界面
   - 报表展示界面

6. 系统功能完善
   - 导入导出功能
   - 数据备份恢复
   - 系统性能优化
   - 全面测试验收

# ============================================================================

# 十四、注意事项

# ============================================================================

1. 所有代码遵循既定的编码规范和架构设计
2. 所有库存操作都包含事务控制和异常处理
3. 所有权限检查都必须执行，不允许跳过
4. 所有重要操作都必须记录操作日志
5. 所有错误都应该返回有意义的错误信息
6. 所有日期时间都使用UTC时区存储
7. 所有货币值使用 DECIMAL 类型，不使用 FLOAT
8. 所有SQL操作都使用参数化查询，防止SQL注入
9. 定期备份数据库，确保数据安全
10. 定期检查日志，及时发现和处理问题
    """
