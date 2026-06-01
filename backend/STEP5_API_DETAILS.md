"""
第五步 API 接口详细文档
全部入出库业务接口规范
"""

# ============================================================================

# 一、物资档案管理 API

# ============================================================================

## 1. 创建物资分类

POST /api/materials/categories

### 请求参数

{
"name": "液压油", # 必填，分类名称
"code": "HYDR", # 可选，分类编码
"description": "液压系统用油品" # 可选，分类描述
}

### 响应成功 (200)

{
"code": 200,
"message": "创建物资分类成功",
"data": {
"id": 1,
"name": "液压油",
"code": "HYDR",
"description": "液压系统用油品",
"created_at": "2026-04-21 10:30:45",
"material_count": 0
}
}

### 响应失败 (400)

{
"code": 400,
"message": "分类名称已存在",
"data": null
}

### 权限需求

- 需要：warehouse_manager 角色

## 2. 创建物资档案

POST /api/materials

### 请求参数

{
"category_id": 1, # 必填，物资分类ID
"name": "45号液压油", # 必填，物资名称
"unit": "L", # 必填，计量单位
"code": "YYY-001", # 必填，物资编码
"specification": "ISO VG 46", # 必填，物资规格
"model": "标准型", # 可选，物资型号
"safety_stock": 100.0, # 必填，安全库存
"warning_threshold": 50.0, # 必填，预警阈值
"max_per_request": 500.0, # 必填，单次最大领用量
"nc_code": "YYY001" # 可选，NC系统物料编码
}

### 响应成功 (200)

{
"code": 200,
"message": "创建物资成功",
"data": {
"id": 1,
"code": "YYY-001",
"name": "45号液压油",
"category_id": 1,
"category_name": "液压油",
"unit": "L",
"specification": "ISO VG 46",
"model": "标准型",
"safety_stock": 100.0,
"warning_threshold": 50.0,
"max_per_request": 500.0,
"nc_code": "YYY001",
"is_active": true,
"created_by": 1,
"created_at": "2026-04-21 10:30:45"
}
}

### 权限需求

- 需要：warehouse_manager 角色

## 3. 获取物资列表

GET /api/materials?page=1&page_size=20&category_id=1&search=油&is_active=true

### 查询参数

- page: 页码，默认1
- page_size: 每页数量，默认20
- category_id: 物资分类ID，可选
- search: 搜索关键词（名称或编码），可选
- is_active: 是否启用，可选

### 响应成功 (200)

{
"code": 200,
"message": "获取物资列表成功",
"data": {
"items": [
{
"id": 1,
"code": "YYY-001",
"name": "45号液压油",
"category_id": 1,
"category_name": "液压油",
"unit": "L",
"specification": "ISO VG 46",
"safety_stock": 100.0,
"warning_threshold": 50.0,
"inventory_count": 250.5,
"is_active": true,
"created_at": "2026-04-21 10:30:45"
}
],
"total": 50,
"page": 1,
"page_size": 20,
"pages": 3
}
}

## 4. 获取物资详情

GET /api/materials/{material_id}

### 路径参数

- material_id: 物资ID

### 响应成功 (200)

{
"code": 200,
"message": "获取物资详情成功",
"data": {
"id": 1,
"code": "YYY-001",
"name": "45号液压油",
"category_id": 1,
"category_name": "液压油",
"unit": "L",
"specification": "ISO VG 46",
"model": "标准型",
"safety_stock": 100.0,
"warning_threshold": 50.0,
"max_per_request": 500.0,
"nc_code": "YYY001",
"is_active": true,
"created_by": 1,
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45",
"locations": [
{
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 250.5
}
]
}
}

## 5. 修改物资档案

PUT /api/materials/{material_id}

### 请求参数（所有字段可选）

{
"name": "45号液压油",
"unit": "L",
"specification": "ISO VG 46",
"model": "标准型",
"safety_stock": 100.0,
"warning_threshold": 50.0,
"max_per_request": 500.0,
"is_active": true
}

### 响应成功 (200)

{
"code": 200,
"message": "修改物资成功",
"data": {
"id": 1,
"code": "YYY-001",
"name": "45号液压油",
...
}
}

### 权限需求

- 需要：warehouse_manager 角色

## 6. 删除物资档案

DELETE /api/materials/{material_id}

### 响应成功 (200)

{
"code": 200,
"message": "删除物资成功",
"data": null
}

### 响应失败 (400)

{
"code": 400,
"message": "物资还有库存，无法删除",
"data": null
}

### 权限需求

- 需要：warehouse_manager 角色

## 7. 获取库存预警信息

GET /api/materials/{material_id}/inventory-warning

### 响应成功 (200)

{
"code": 200,
"message": "获取预警信息成功",
"data": {
"material_id": 1,
"material_name": "45号液压油",
"total_quantity": 60.0,
"safety_stock": 100.0,
"warning_threshold": 50.0,
"warning_info": {
"level": "critical", # critical, warning, normal
"message": "库存严重不足，已低于安全库存",
"safe_quantity": 40.0 # 还需要的数量才能达到安全库存
}
}
}

## 8. 获取库存预警列表

GET /api/materials/warnings/list?page=1&page_size=20&level=critical

### 查询参数

- page: 页码，默认1
- page_size: 每页数量，默认20
- level: 预警级别（critical/warning），可选

### 响应成功 (200)

{
"code": 200,
"message": "获取预警列表成功",
"data": {
"items": [
{
"material_id": 1,
"material_name": "45号液压油",
"total_quantity": 60.0,
"safety_stock": 100.0,
"warning_threshold": 50.0,
"warning_info": {
"level": "critical",
"message": "库存严重不足，已低于安全库存",
"safe_quantity": 40.0
}
}
],
"total": 10,
"page": 1,
"page_size": 20,
"pages": 1
}
}

# ============================================================================

# 二、入库业务 API

# ============================================================================

## 1. 创建入库单

POST /api/inbound-business/orders

### 请求参数

{
"inbound_type": "procurement", # 必填，入库类型：procurement/transfer_in/return/inventory_gain
"material_id": 1, # 必填，物资ID
"location_id": 1, # 必填，库位ID
"quantity": 100.5, # 必填，入库数量
"supplier": "中海油润滑油公司", # 必填（采购），供应商名称
"batch_info": "202603240001", # 可选，批次信息
"procurement_order_no": "CG202604210001", # 可选，采购单号
"source_warehouse": "WH2", # 可选（调拨），源库房
"reason": "由于A机组故障进行紧急调配" # 可选，原因说明
}

### 响应成功 (200)

{
"code": 200,
"message": "创建入库单成功",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"inbound_type": "procurement",
"material_id": 1,
"material_name": "45号液压油",
"material_code": "YYY-001",
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 100.5,
"supplier": "中海油润滑油公司",
"batch_info": "202603240001",
"procurement_order_no": "CG202604210001",
"status": "pending_procurement_review",
"status_name": "待采购审核",
"created_by": 1,
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45"
}
}

### 响应失败 (400)

可能的错误：

- 物资不存在或已禁用
- 库位不存在或已禁用
- 库位容量不足
- 采购入库缺少供应商信息
- 数量非法（<=0）

### 权限需求

- 采购员：创建采购入库
- 库管：创建其他类型入库

## 2. 获取入库单列表

GET /api/inbound-business/orders?page=1&page_size=20&inbound_type=procurement&status=pending_procurement_review&material_id=1&date_from=2026-04-01&date_to=2026-04-30

### 查询参数

- page: 页码，默认1
- page_size: 每页数量，默认20
- inbound_type: 入库类型，可选
- status: 单据状态，可选
- material_id: 物资ID，可选
- date_from: 开始日期，可选
- date_to: 结束日期，可选

### 响应成功 (200)

{
"code": 200,
"message": "获取入库单列表成功",
"data": {
"items": [
{
"id": 1,
"inbound_no": "CG20260421001",
"inbound_type": "procurement",
"inbound_type_name": "采购入库",
"material_name": "45号液压油",
"quantity": 100.5,
"location_code": "WH1-A11-1-L",
"status": "pending_procurement_review",
"status_name": "待采购审核",
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45"
}
],
"total": 100,
"page": 1,
"page_size": 20,
"pages": 5
}
}

## 3. 获取入库单详情

GET /api/inbound-business/orders/{order_id}

### 响应成功 (200)

{
"code": 200,
"message": "获取入库单详情成功",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"inbound_type": "procurement",
"inbound_type_name": "采购入库",
"material_id": 1,
"material_name": "45号液压油",
"material_code": "YYY-001",
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 100.5,
"supplier": "中海油润滑油公司",
"batch_info": "202603240001",
"procurement_order_no": "CG202604210001",
"status": "pending_procurement_review",
"status_name": "待采购审核",
"procurement_reviewer_name": null,
"procurement_reviewed_at": null,
"procurement_comment": null,
"technical_reviewer_name": null,
"technical_reviewed_at": null,
"technical_comment": null,
"warehouse_manager_name": "admin",
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45",
"updated_at": "2026-04-21 10:30:45",
"is_synced_to_nc": false,
"nc_order_no": null
}
}

## 4. 采购审核

POST /api/inbound-business/orders/{order_id}/procurement-review

### 请求参数

{
"action": "approve", # 必填，approve 批准 / reject 驳回
"comment": "审核通过，质量文件齐全" # 可选，审核意见
}

### 响应成功 (200)

{
"code": 200,
"message": "采购审核成功",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"status": "pending_technical_review",
"status_name": "待技术审核",
"procurement_reviewer_name": "采购员",
"procurement_reviewed_at": "2026-04-21 10:35:45",
"procurement_comment": "审核通过，质量文件齐全"
}
}

### 响应失败 (400)

- 单据状态不是 pending_procurement_review
- action 参数无效

### 权限需求

- 需要：procurement_officer 角色
- 需要：inbound:review_procurement 权限

## 5. 技术审核

POST /api/inbound-business/orders/{order_id}/technical-review

### 请求参数

{
"action": "approve", # 必填，approve 批准 / reject 驳回
"comment": "规格型号符合要求" # 可选，审核意见
}

### 响应成功 (200)

{
"code": 200,
"message": "技术审核成功",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"status": "pending_warehouse_confirm",
"status_name": "待库管确认",
"technical_reviewer_name": "技术员",
"technical_reviewed_at": "2026-04-21 10:40:45",
"technical_comment": "规格型号符合要求"
}
}

### 权限需求

- 需要：technical_engineer 角色
- 需要：inbound:review_technical 权限

## 6. 库管确认入库

POST /api/inbound-business/orders/{order_id}/warehouse-confirm

### 请求参数

{
"action": "approve", # 必填，approve 批准 / reject 驳回
"comment": "收货验收无误" # 可选，确认意见
}

### 响应成功 (200)

{
"code": 200,
"message": "入库确认成功，已同步到NC6.5",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"status": "in_stock",
"status_name": "已入库",
"warehouse_manager_name": "库管员",
"quantity": 100.5,
"location_code": "WH1-A11-1-L",
"is_synced_to_nc": true,
"nc_order_no": "CG202604210001",
"nc_sync_time": "2026-04-21 10:45:45"
}
}

### 权限需求

- 需要：warehouse_manager 角色
- 需要：inbound:confirm 权限

## 7. 作废入库单

POST /api/inbound-business/orders/{order_id}/cancel

### 请求参数

{
"reason": "收货数量不符，退回供应商" # 必填，作废原因
}

### 响应成功 (200)

{
"code": 200,
"message": "入库单已作废",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"status": "cancelled",
"status_name": "已作废",
"cancel_reason": "收货数量不符，退回供应商"
}
}

### 权限需求

- 需要：warehouse_manager 角色

## 8. 手动同步到NC6.5

POST /api/inbound-business/orders/{order_id}/sync-to-nc

### 请求参数

{}

### 响应成功 (200)

{
"code": 200,
"message": "同步成功，NC单号: CG202604210001",
"data": {
"id": 1,
"inbound_no": "CG20260421001",
"is_synced_to_nc": true,
"nc_order_no": "CG202604210001",
"nc_sync_time": "2026-04-21 10:45:45"
}
}

### 响应失败 (500)

{
"code": 500,
"message": "同步失败：网络超时，已加入重试队列",
"data": null
}

# ============================================================================

# 三、出库业务 API

# ============================================================================

## 1. 检查库存是否充足

POST /api/outbound-business/inventory/check

### 请求参数

{
"material_id": 1, # 必填，物资ID
"required_quantity": 50.0 # 必填，需要的数量
}

### 响应成功 (200)

{
"code": 200,
"message": "库存检查成功",
"data": {
"material_id": 1,
"material_name": "45号液压油",
"material_code": "YYY-001",
"required_quantity": 50.0,
"is_available": true,
"available_quantity": 250.5,
"locations": [
{
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 150.0
},
{
"location_id": 2,
"location_code": "WH1-A11-2-L",
"quantity": 100.5
}
]
}
}

### 响应失败 (200)

{
"code": 200,
"message": "库存检查成功",
"data": {
"material_id": 1,
"material_name": "45号液压油",
"required_quantity": 500.0,
"is_available": false,
"available_quantity": 250.5,
"locations": [
{
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 150.0
}
]
}
}

## 2. 创建出库单

POST /api/outbound-business/orders

### 请求参数

{
"outbound_type": "requisition", # 必填，出库类型：requisition/maintenance/transfer_out/inventory_loss
"material_id": 1, # 必填，物资ID
"quantity": 50.0, # 必填，出库数量
"location_id": 1, # 必填，库位ID
"request_id": 1, # 可选（领用），关联的申请单ID
"destination_warehouse": "WH2", # 可选（调拨），目标库房
"reason": "机组液压油检修更换" # 可选，原因说明
}

### 响应成功 (200)

{
"code": 200,
"message": "创建出库单成功",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"outbound_type": "requisition",
"outbound_type_name": "物资领用",
"material_id": 1,
"material_name": "45号液压油",
"material_code": "YYY-001",
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 50.0,
"status": "pending_approval",
"status_name": "待批准",
"created_by": 1,
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45"
}
}

### 响应失败 (400)

可能的错误：

- 物资不存在或已禁用
- 库位不存在或已禁用
- 库位库存不足
- 超过单次最大领用量
- 出库数量非法（<=0）

### 权限需求

- employee：创建物资领用
- warehouse_manager：创建维修、调拨、盘亏出库

## 3. 获取出库单列表

GET /api/outbound-business/orders?page=1&page_size=20&outbound_type=requisition&status=pending_approval&material_id=1&date_from=2026-04-01&date_to=2026-04-30

### 查询参数

- page: 页码，默认1
- page_size: 每页数量，默认20
- outbound_type: 出库类型，可选
- status: 单据状态，可选
- material_id: 物资ID，可选
- date_from: 开始日期，可选
- date_to: 结束日期，可选

### 响应成功 (200)

{
"code": 200,
"message": "获取出库单列表成功",
"data": {
"items": [
{
"id": 1,
"outbound_no": "LY20260421001",
"outbound_type": "requisition",
"outbound_type_name": "物资领用",
"material_name": "45号液压油",
"quantity": 50.0,
"location_code": "WH1-A11-1-L",
"status": "pending_approval",
"status_name": "待批准",
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45"
}
],
"total": 100,
"page": 1,
"page_size": 20,
"pages": 5
}
}

## 4. 获取出库单详情

GET /api/outbound-business/orders/{order_id}

### 响应成功 (200)

{
"code": 200,
"message": "获取出库单详情成功",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"outbound_type": "requisition",
"outbound_type_name": "物资领用",
"request_id": 1,
"request_no": "SQ20260421001",
"material_id": 1,
"material_name": "45号液压油",
"material_code": "YYY-001",
"location_id": 1,
"location_code": "WH1-A11-1-L",
"quantity": 50.0,
"destination_warehouse": null,
"reason": null,
"status": "pending_approval",
"status_name": "待批准",
"approver_name": null,
"approved_at": null,
"approval_comment": null,
"warehouse_manager_name": "admin",
"created_by_name": "admin",
"created_at": "2026-04-21 10:30:45",
"updated_at": "2026-04-21 10:30:45",
"is_synced_to_nc": false,
"nc_order_no": null
}
}

## 5. 批准出库

POST /api/outbound-business/orders/{order_id}/approve

### 请求参数

{
"action": "approve", # 必填，approve 批准 / reject 驳回
"comment": "准许领用" # 可选，批准意见
}

### 响应成功 (200)

{
"code": 200,
"message": "出库批准成功，已同步到NC6.5",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"status": "out_of_stock",
"status_name": "已出库",
"approver_name": "部门领导",
"approved_at": "2026-04-21 10:45:45",
"approval_comment": "准许领用",
"is_synced_to_nc": true,
"nc_order_no": "LY202604210001",
"nc_sync_time": "2026-04-21 10:45:45"
}
}

### 响应失败 (400)

{
"code": 400,
"message": "库位库存不足，无法出库",
"data": null
}

### 权限需求

- 需要：department_leader 角色
- 需要：outbound:approve 权限

## 6. 驳回出库

POST /api/outbound-business/orders/{order_id}/approve

### 请求参数

{
"action": "reject", # 必填，reject 驳回
"comment": "物资类型不符合申请需求" # 必填，驳回原因
}

### 响应成功 (200)

{
"code": 200,
"message": "出库驳回成功",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"status": "rejected",
"status_name": "已驳回",
"approver_name": "部门领导",
"approved_at": "2026-04-21 10:45:45",
"approval_comment": "物资类型不符合申请需求"
}
}

## 7. 作废出库单

POST /api/outbound-business/orders/{order_id}/cancel

### 请求参数

{
"reason": "申请人取消申请" # 必填，作废原因
}

### 响应成功 (200)

{
"code": 200,
"message": "出库单已作废",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"status": "cancelled",
"status_name": "已作废",
"cancel_reason": "申请人取消申请"
}
}

## 8. 手动同步到NC6.5

POST /api/outbound-business/orders/{order_id}/sync-to-nc

### 请求参数

{}

### 响应成功 (200)

{
"code": 200,
"message": "同步成功，NC单号: LY202604210001",
"data": {
"id": 1,
"outbound_no": "LY20260421001",
"is_synced_to_nc": true,
"nc_order_no": "LY202604210001",
"nc_sync_time": "2026-04-21 10:45:45"
}
}

## 9. 获取出库单操作历史

GET /api/outbound-business/orders/history/list?outbound_no=LY20260421001&page=1&page_size=20

### 查询参数

- outbound_no: 出库单号
- page: 页码，默认1
- page_size: 每页数量，默认20

### 响应成功 (200)

{
"code": 200,
"message": "获取历史记录成功",
"data": {
"items": [
{
"action": "create_outbound_order",
"action_name": "创建出库单",
"operator_name": "admin",
"created_at": "2026-04-21 10:30:45",
"details": {
"material_name": "45号液压油",
"quantity": 50.0,
"location_code": "WH1-A11-1-L"
}
},
{
"action": "approve_outbound_approve",
"action_name": "批准出库",
"operator_name": "部门领导",
"created_at": "2026-04-21 10:45:45",
"details": {
"comment": "准许领用"
}
}
],
"total": 2,
"page": 1,
"page_size": 20,
"pages": 1
}
}

# ============================================================================

# 四、通用响应格式

# ============================================================================

### 成功响应格式

{
"code": 200, # HTTP 状态码
"message": "操作成功", # 消息文本
"data": {...} # 响应数据
}

### 失败响应格式

{
"code": 400, # HTTP 状态码
"message": "参数验证失败", # 错误消息
"data": null # 错误数据（如适用）
}

### 错误码对照表

- 200: 成功
- 400: 参数错误或业务验证失败
- 401: 未认证（缺少有效token）
- 403: 权限不足
- 404: 资源不存在
- 422: 数据验证错误
- 500: 服务器内部错误

# ============================================================================

# 五、通用请求头和认证

# ============================================================================

### 必填请求头

```
Authorization: Bearer <jwt_token>            # JWT认证令牌
Content-Type: application/json               # 请求内容类型
```

### 可选请求头

```
X-Request-ID: <request_id>                   # 请求追踪ID
X-Client-Version: 1.0.0                      # 客户端版本
```

### Token 获取方式

```
POST /api/auth/login
Content-Type: application/json

{
    "username": "admin",
    "password": "password123"
}

Response:
{
    "code": 200,
    "message": "登录成功",
    "data": {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer",
        "expires_in": 3600
    }
}
```

### 认证错误响应

```
{
    "code": 401,
    "message": "无效的token或token已过期",
    "data": null
}
```

"""
