# 大红柳滩矿区智能仓储管理系统 - 数据库设计文档

## 文档概述

- **系统名称**：大红柳滩矿区智能仓储管理系统
- **数据库名**：warehouse_db
- **编码**：UTF-8MB4
- **引擎**：InnoDB
- **创建日期**：2026年04月21日

---

## 一、系统总体设计原则

### 1. 四级库位编码体系

```
库房 → 货架 → 楼层 → 左右位
WH1 → A11 → 1 → L/R
完整编码示例：WH1-A11-1-L、WH1-A11-3-R
```

### 2. 核心业务流程

```
领料申请 → 领导审批 → 库管出库 → NC6.5同步 → 财务对账
入库操作 → 库存更新 → NC6.5同步 → 财务记账
```

### 3. 数据安全机制

- 全流程操作日志记录（operation_logs表）
- NC6.5同步状态追踪（nc_sync_records表）
- 库存盘点差异记录（inventory_checks表）
- 权限分离，防止越权操作

---

## 二、数据表详细设计

### 表1：库房信息表（warehouses）

| 字段          | 数据类型     | 约束             | 说明                        |
| ------------- | ------------ | ---------------- | --------------------------- |
| id            | INT          | PK, AI           | 库房ID                      |
| code          | VARCHAR(10)  | UNIQUE, NOT NULL | 库房编码，如WH1、WH2，共4个 |
| name          | VARCHAR(50)  | NOT NULL         | 库房名称                    |
| location      | VARCHAR(100) | -                | 物理位置描述                |
| total_shelves | INT          | DEFAULT 0        | 货架总数统计                |
| created_at    | DATETIME     | DEFAULT NOW      | 创建时间                    |
| updated_at    | DATETIME     | DEFAULT NOW      | 更新时间                    |

**业务规则**：

- 共4个库房（WH1、WH2、WH3、WH4）
- 共30组货架分配：WH1(8个)、WH2(8个)、WH3(7个)、WH4(7个)

---

### 表2：货架信息表（shelves）

| 字段                | 数据类型     | 约束             | 说明                 |
| ------------------- | ------------ | ---------------- | -------------------- |
| id                  | INT          | PK, AI           | 货架ID               |
| warehouse_id        | INT          | FK, NOT NULL     | 所属库房ID           |
| code                | VARCHAR(20)  | UNIQUE, NOT NULL | 货架编码，如A11、B23 |
| description         | VARCHAR(100) | -                | 货架描述             |
| levels              | INT          | DEFAULT 3        | 货架层数，固定3层    |
| positions_per_level | INT          | DEFAULT 2        | 每层位置数，固定2个  |
| created_at          | DATETIME     | DEFAULT NOW      | 创建时间             |
| updated_at          | DATETIME     | DEFAULT NOW      | 更新时间             |

**业务规则**：

- 每组货架固定3层
- 每层2个库位（左右并排）
- 单个货架共6个库位（3层×2位）

---

### 表3：库位管理表（locations）

| 字段         | 数据类型      | 约束             | 说明                    |
| ------------ | ------------- | ---------------- | ----------------------- |
| id           | INT           | PK, AI           | 库位ID                  |
| shelf_id     | INT           | FK, NOT NULL     | 所属货架ID              |
| warehouse_id | INT           | FK, NOT NULL     | 库房ID（冗余加速查询）  |
| code         | VARCHAR(30)   | UNIQUE, NOT NULL | 库位编码，如WH1-A11-1-L |
| level        | INT           | NOT NULL         | 层数，1-3               |
| position     | VARCHAR(1)    | NOT NULL         | 位置，L(左)或R(右)      |
| capacity     | DECIMAL(12,2) | DEFAULT 0        | 容量限制                |
| is_active    | BOOLEAN       | DEFAULT TRUE     | 是否启用                |
| created_at   | DATETIME      | DEFAULT NOW      | 创建时间                |
| updated_at   | DATETIME      | DEFAULT NOW      | 更新时间                |

**业务规则**：

- 库位编码规则：`库房-货架-层-位置`
- 示例：`WH1-A11-1-L`、`WH2-B23-3-R`
- 总共180个库位（30个货架 × 3层 × 2位）
- 库位可被禁用，禁用后不能使用

---

### 表4：物资分类表（material_categories）

| 字段        | 数据类型    | 约束             | 说明     |
| ----------- | ----------- | ---------------- | -------- |
| id          | INT         | PK, AI           | 分类ID   |
| name        | VARCHAR(50) | UNIQUE, NOT NULL | 分类名称 |
| code        | VARCHAR(20) | -                | 分类编码 |
| description | TEXT        | -                | 分类描述 |
| is_active   | BOOLEAN     | DEFAULT TRUE     | 是否启用 |
| created_at  | DATETIME    | DEFAULT NOW      | 创建时间 |
| updated_at  | DATETIME    | DEFAULT NOW      | 更新时间 |

**物资分类**：

1. 保养耗材
2. 车间生产设备配件
3. 泵类备件
4. 生产线耗材
5. 工矿工具液压配件
6. 劳保用品
7. 后勤行政物资

---

### 表5：物资档案表（materials）

| 字段              | 数据类型      | 约束         | 说明                 |
| ----------------- | ------------- | ------------ | -------------------- |
| id                | INT           | PK, AI       | 物资ID               |
| category_id       | INT           | FK, NOT NULL | 物资分类ID           |
| name              | VARCHAR(100)  | NOT NULL     | 物资名称             |
| code              | VARCHAR(50)   | -            | 物资编码             |
| specification     | VARCHAR(100)  | -            | 规格                 |
| model             | VARCHAR(100)  | -            | 型号                 |
| unit              | VARCHAR(20)   | NOT NULL     | 计量单位             |
| description       | TEXT          | -            | 物资描述             |
| safety_stock      | DECIMAL(12,2) | DEFAULT 0    | 安全库存量，触发预警 |
| warning_threshold | DECIMAL(12,2) | DEFAULT 0    | 预警阈值             |
| max_per_request   | DECIMAL(12,2) | -            | 单次最大领用限制     |
| nc_code           | VARCHAR(50)   | -            | 用友NC物资编码       |
| is_active         | BOOLEAN       | DEFAULT TRUE | 是否启用             |
| created_by        | INT           | -            | 创建人ID             |
| created_at        | DATETIME      | DEFAULT NOW  | 创建时间             |
| updated_at        | DATETIME      | DEFAULT NOW  | 更新时间             |

**业务规则**：

- 安全库存低于此值触发库存预警
- 单次领用数量不能超过`max_per_request`
- NC编码用于对接用友NC6.5成本核算

---

### 表6：库存表（inventory）

| 字段        | 数据类型      | 约束         | 说明     |
| ----------- | ------------- | ------------ | -------- |
| id          | INT           | PK, AI       | 库存ID   |
| material_id | INT           | FK, NOT NULL | 物资ID   |
| location_id | INT           | FK, NOT NULL | 库位ID   |
| quantity    | DECIMAL(12,2) | DEFAULT 0    | 库存数量 |
| updated_at  | DATETIME      | 自动更新     | 更新时间 |

**业务规则**：

- (material_id, location_id)组合唯一，一个物资只在一个库位
- 实时库存数据
- 支持多库位查询`SELECT SUM(quantity) FROM inventory WHERE material_id = ?`

---

### 表7：用户表（users）

| 字段            | 数据类型     | 约束             | 说明         |
| --------------- | ------------ | ---------------- | ------------ |
| id              | INT          | PK, AI           | 用户ID       |
| username        | VARCHAR(50)  | UNIQUE, NOT NULL | 用户名       |
| hashed_password | VARCHAR(255) | NOT NULL         | 密码哈希     |
| real_name       | VARCHAR(50)  | -                | 真实姓名     |
| department      | VARCHAR(50)  | -                | 所属部门     |
| role            | VARCHAR(30)  | NOT NULL         | 角色类型     |
| email           | VARCHAR(100) | -                | 邮箱         |
| phone           | VARCHAR(20)  | -                | 手机号       |
| is_active       | BOOLEAN      | DEFAULT TRUE     | 是否启用     |
| last_login_at   | DATETIME     | -                | 最后登录时间 |
| created_at      | DATETIME     | DEFAULT NOW      | 创建时间     |
| updated_at      | DATETIME     | DEFAULT NOW      | 更新时间     |

**角色类型**：

- `employee` - 车间普通员工
- `team_leader` - 车间班长
- `department_leader` - 部门领导
- `warehouse_manager` - 库管
- `finance` - 财务

---

### 表8：角色权限配置表（role_permissions）

| 字段        | 数据类型     | 约束        | 说明     |
| ----------- | ------------ | ----------- | -------- |
| id          | INT          | PK, AI      | 权限ID   |
| role        | VARCHAR(30)  | NOT NULL    | 角色名称 |
| permission  | VARCHAR(50)  | NOT NULL    | 权限标识 |
| description | VARCHAR(100) | -           | 权限描述 |
| created_at  | DATETIME     | DEFAULT NOW | 创建时间 |

**权限设计**：

#### 员工权限 (employee)

- `view_inventory` - 查看库存
- `view_location` - 查看库位位置
- `create_request` - 创建个人领料申请

#### 班长权限 (team_leader)

- `view_inventory` - 全库存查询
- `view_location` - 查看库位
- `create_batch_request` - 创建批量领料申请
- `view_team_usage` - 查看班组领用统计

#### 领导权限 (department_leader)

- `view_inventory` - 查看库存
- `approve_request` - 审批领料申请
- `reject_request` - 驳回领料申请
- `view_consumption` - 查看部门消耗统计
- `view_warning` - 查看库存预警

#### 库管权限 (warehouse_manager)

- `view_inventory` - 查看库存
- `inbound_order` - 创建入库单
- `outbound_order` - 创建出库单
- `inventory_check` - 库存盘点
- `inventory_transfer` - 库存调拨
- `material_archive` - 物资建档
- `location_bind` - 库位绑定
- `confirm_order` - 单据确认

#### 财务权限 (finance)

- `view_consumption_report` - 查看消耗台账
- `view_cost_report` - 查看成本报表
- `view_nc_reconciliation` - NC对账数据

---

### 表9：领料申请表（requests）

| 字段             | 数据类型      | 约束             | 说明                        |
| ---------------- | ------------- | ---------------- | --------------------------- |
| id               | INT           | PK, AI           | 申请ID                      |
| request_no       | VARCHAR(50)   | UNIQUE, NOT NULL | 申请单号，格式LQ20260421001 |
| requester_id     | INT           | FK, NOT NULL     | 申请人ID                    |
| material_id      | INT           | FK, NOT NULL     | 物资ID                      |
| quantity         | DECIMAL(12,2) | NOT NULL         | 申请数量                    |
| reason           | VARCHAR(200)  | -                | 领料原因                    |
| status           | VARCHAR(30)   | DEFAULT pending  | 申请状态                    |
| approver_id      | INT           | FK               | 审批人ID                    |
| approved_at      | DATETIME      | -                | 审批时间                    |
| approval_comment | TEXT          | -                | 审批意见                    |
| is_synced_to_nc  | BOOLEAN       | DEFAULT FALSE    | 是否已同步NC                |
| nc_sync_time     | DATETIME      | -                | NC同步时间                  |
| created_at       | DATETIME      | DEFAULT NOW      | 创建时间                    |
| updated_at       | DATETIME      | DEFAULT NOW      | 更新时间                    |

**申请状态流转**：

```
pending(待审批) → approved(已批准) → completed(已完成)
                ↘ rejected(已驳回)
```

**业务规则**：

- 单号自动生成：年月日+序号，如LQ20260421001
- 员工和班长可提交，领导审批
- 审批通过后库管出库并同步NC

---

### 表10：入库单明细表（inbound_orders）

| 字段                 | 数据类型      | 约束             | 说明                        |
| -------------------- | ------------- | ---------------- | --------------------------- |
| id                   | INT           | PK, AI           | 入库单ID                    |
| inbound_no           | VARCHAR(50)   | UNIQUE, NOT NULL | 入库单号，格式RK20260421001 |
| material_id          | INT           | FK, NOT NULL     | 物资ID                      |
| location_id          | INT           | FK, NOT NULL     | 入库库位ID                  |
| quantity             | DECIMAL(12,2) | NOT NULL         | 入库数量                    |
| supplier             | VARCHAR(100)  | -                | 供应商名称                  |
| warehouse_manager_id | INT           | FK, NOT NULL     | 库管ID                      |
| created_at           | DATETIME      | DEFAULT NOW      | 入库时间                    |
| is_synced_to_nc      | BOOLEAN       | DEFAULT FALSE    | 是否已同步NC                |
| nc_sync_time         | DATETIME      | -                | NC同步时间                  |
| nc_order_no          | VARCHAR(50)   | -                | NC入库单号                  |

**业务规则**：

- 库管操作，自动更新inventory表
- 入库即同步NC（预留is_synced_to_nc字段）
- 支持部分入库（多单据入库同一物资）

---

### 表11：出库单明细表（outbound_orders）

| 字段                 | 数据类型      | 约束             | 说明                        |
| -------------------- | ------------- | ---------------- | --------------------------- |
| id                   | INT           | PK, AI           | 出库单ID                    |
| outbound_no          | VARCHAR(50)   | UNIQUE, NOT NULL | 出库单号，格式CK20260421001 |
| request_id           | INT           | FK               | 关联的申请ID                |
| material_id          | INT           | FK, NOT NULL     | 物资ID                      |
| location_id          | INT           | FK, NOT NULL     | 出库库位ID                  |
| quantity             | DECIMAL(12,2) | NOT NULL         | 出库数量                    |
| warehouse_manager_id | INT           | FK, NOT NULL     | 库管ID                      |
| created_at           | DATETIME      | DEFAULT NOW      | 出库时间                    |
| is_synced_to_nc      | BOOLEAN       | DEFAULT FALSE    | 是否已同步NC                |
| nc_sync_time         | DATETIME      | -                | NC同步时间                  |
| nc_order_no          | VARCHAR(50)   | -                | NC出库单号                  |

**业务规则**：

- 库管确认出库，自动扣减inventory表
- 支持多库位出库（优先级算法，取库存最充足的库位）
- 出库后触发NC同步流程

---

### 表12：库存盘点记录表（inventory_checks）

| 字段              | 数据类型      | 约束             | 说明                        |
| ----------------- | ------------- | ---------------- | --------------------------- |
| id                | INT           | PK, AI           | 盘点ID                      |
| check_no          | VARCHAR(50)   | UNIQUE, NOT NULL | 盘点单号，格式PC20260421001 |
| check_date        | DATETIME      | NOT NULL         | 盘点日期                    |
| material_id       | INT           | FK, NOT NULL     | 物资ID                      |
| location_id       | INT           | FK, NOT NULL     | 库位ID                      |
| expected_quantity | DECIMAL(12,2) | DEFAULT 0        | 账面库存                    |
| actual_quantity   | DECIMAL(12,2) | DEFAULT 0        | 实际盘点数量                |
| difference        | DECIMAL(12,2) | DEFAULT 0        | 差异（实际-账面）           |
| checker_id        | INT           | FK, NOT NULL     | 盘点员ID（库管）            |
| status            | VARCHAR(30)   | DEFAULT pending  | 盘点状态                    |
| remark            | TEXT          | -                | 备注                        |
| created_at        | DATETIME      | DEFAULT NOW      | 创建时间                    |
| updated_at        | DATETIME      | DEFAULT NOW      | 更新时间                    |

**业务规则**：

- 库管执行盘点
- difference > 0 报损，< 0 报溢
- 盘点后需确认更新inventory表

---

### 表13：系统操作日志表（operation_logs）

| 字段       | 数据类型     | 约束         | 说明                   |
| ---------- | ------------ | ------------ | ---------------------- |
| id         | BIGINT       | PK, AI       | 日志ID                 |
| user_id    | INT          | FK, NOT NULL | 操作用户ID             |
| action     | VARCHAR(100) | NOT NULL     | 操作类型               |
| module     | VARCHAR(50)  | -            | 操作模块               |
| related_id | INT          | -            | 相关业务单据ID         |
| related_no | VARCHAR(50)  | -            | 相关业务单据号         |
| details    | JSON         | -            | 操作详情（修改前后值） |
| ip_address | VARCHAR(50)  | -            | 操作IP                 |
| created_at | DATETIME     | DEFAULT NOW  | 操作时间               |

**记录内容**：

- 所有入库、出库、申请、审批、盘点、调库操作
- 物资档案修改记录
- 完整的修改前后值，支持追溯

**数据长期保存**：

- 按年份归档（可定期转冷存储）
- 支持全文搜索和时间段查询

---

### 表14：NC6.5数据同步记录表（nc_sync_records）

| 字段          | 数据类型    | 约束            | 说明         |
| ------------- | ----------- | --------------- | ------------ |
| id            | INT         | PK, AI          | 同步记录ID   |
| sync_type     | VARCHAR(50) | NOT NULL        | 同步类型     |
| business_id   | INT         | NOT NULL        | 业务单据ID   |
| business_no   | VARCHAR(50) | NOT NULL        | 业务单据号   |
| nc_code       | VARCHAR(50) | -               | NC端编码     |
| sync_status   | VARCHAR(30) | DEFAULT pending | 同步状态     |
| attempt_count | INT         | DEFAULT 0       | 尝试次数     |
| error_message | TEXT        | -               | 错误信息     |
| synced_at     | DATETIME    | -               | 同步完成时间 |
| created_at    | DATETIME    | DEFAULT NOW     | 创建时间     |
| updated_at    | DATETIME    | DEFAULT NOW     | 更新时间     |

**同步状态**：

- `pending` - 待同步
- `success` - 已同步
- `failed` - 同步失败
- `retrying` - 重试中

**业务规则**：

- 支持自动重试机制
- 网络故障时本地业务不受影响
- 同步失败记录错误日志供后续处理

---

### 表15：库存调拨记录表（inventory_transfers）

| 字段                 | 数据类型      | 约束              | 说明                        |
| -------------------- | ------------- | ----------------- | --------------------------- |
| id                   | INT           | PK, AI            | 调拨ID                      |
| transfer_no          | VARCHAR(50)   | UNIQUE, NOT NULL  | 调拨单号，格式DB20260421001 |
| material_id          | INT           | FK, NOT NULL      | 物资ID                      |
| from_location_id     | INT           | FK, NOT NULL      | 源库位ID                    |
| to_location_id       | INT           | FK, NOT NULL      | 目标库位ID                  |
| quantity             | DECIMAL(12,2) | NOT NULL          | 调拨数量                    |
| reason               | VARCHAR(200)  | -                 | 调拨原因                    |
| warehouse_manager_id | INT           | FK, NOT NULL      | 操作库管ID                  |
| status               | VARCHAR(30)   | DEFAULT completed | 调拨状态                    |
| created_at           | DATETIME      | DEFAULT NOW       | 调拨时间                    |

**业务规则**：

- 库管操作，记录库位间物资转移
- 用于库位重新分配或库存平衡

---

## 三、关键视图设计

### 视图1：当前库存汇总（v_current_inventory）

汇总所有库位同一物资的库存量

### 视图2：库存预警（v_inventory_warning）

- 显示库存状态：正常、预警、紧急
- 用于库管和领导查看库存健康度

### 视图3：部门消耗统计（v_department_consumption）

- 按部门、按日期、按物资分类统计消耗
- 用于财务对账和成本核算

---

## 四、数据一致性保证

### 1. 库存实时更新

- 入库时：`inventory.quantity += inbound_quantity`
- 出库时：`inventory.quantity -= outbound_quantity`
- 盘点时：允许差异调整，触发日志记录

### 2. 事务完整性

- 出库单生成 → 库存扣减 → 申请状态变更 → 操作日志 → 同步记录
- 一条事务链，保证数据一致

### 3. 对账机制

- 本地库存 vs NC6.5库存定期对账
- 差异自动预警和处理记录

---

## 五、性能优化策略

### 索引设计

```sql
-- 查询频繁的字段建立索引
- warehouses: idx_code
- materials: idx_category_id, idx_code, idx_name
- requests: idx_requester_id, idx_status, idx_created_at
- outbound_orders: idx_material_id, idx_created_at, idx_is_synced_to_nc
- operation_logs: idx_user_id, idx_action, idx_created_at
```

### 分区策略

- operation_logs按年份分区（数据量大，长期保存）
- inventory_checks可按月份分区

---

## 六、数据安全与备份

### 1. 权限控制

- 使用role_permissions表细粒度控制权限
- 防止员工修改库存、防止财务操作实物

### 2. 操作审计

- 所有操作记录到operation_logs
- 支持操作追溯和合规查证

### 3. 备份策略

- 日备份：全量备份
- 周备份：差量备份
- 月备份：数据归档

---

## 七、与FastAPI后端集成

### 数据库连接配置

```python
DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/warehouse_db"
```

### SQLAlchemy ORM映射

- 使用SQLAlchemy ORM自动映射表结构
- models/**init**.py已包含所有模型类定义

### API设计与表对应

```
POST /api/requests         → requests表
POST /api/inbound          → inbound_orders表
POST /api/outbound         → outbound_orders表
GET /api/inventory         → inventory表
GET /api/warnings          → v_inventory_warning视图
```

---

## 八、数据初始化检查清单

- [ ] 创建4个库房记录
- [ ] 创建30个货架记录
- [ ] 创建180个库位记录
- [ ] 创建7个物资分类
- [ ] 创建用户和权限配置
- [ ] 导入初始物资档案
- [ ] 执行初始库存录入

---

## 九、常见查询示例

### 查询某物资在所有库位的总库存

```sql
SELECT m.name, SUM(i.quantity) as total_quantity
FROM inventory i
JOIN materials m ON i.material_id = m.id
WHERE m.id = ?
GROUP BY m.id;
```

### 查询库存预警物资

```sql
SELECT * FROM v_inventory_warning
WHERE warning_level IN ('预警', '紧急');
```

### 查询部门消耗统计

```sql
SELECT * FROM v_department_consumption
WHERE department = ? AND consume_date >= DATE_SUB(NOW(), INTERVAL 30 DAY);
```

### 查询待同步的出库单

```sql
SELECT * FROM outbound_orders
WHERE is_synced_to_nc = FALSE
ORDER BY created_at ASC;
```

---

## 十、后续维护建议

1. **定期巡检**：检查孤立记录、脏数据
2. **性能监控**：监控慢查询、索引使用率
3. **备份验证**：定期恢复测试，确保备份可用
4. **归档策略**：按年份冷存operation_logs
5. **权限审查**：每月审查用户权限配置
6. **对账流程**：每月与NC6.5进行一次全量对账

---

**文档版本**：v1.0  
**最后更新**：2026年04月21日
