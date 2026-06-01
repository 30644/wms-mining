# 大红柳滩矿区仓储系统 - 数据库架构总结

## 完整系统架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                       大红柳滩矿区仓储管理系统                         │
│                    MySQL数据库 (warehouse_db)                         │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                ┌───────────────────┼───────────────────┐
                │                   │                   │
         ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐
         │ 库房库位层级  │    │ 物资档案层级  │    │ 用户权限层级  │
         └─────────────┘    └─────────────┘    └─────────────┘
                │                   │                   │
         ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐
         │ warehouses  │    │ materials   │    │   users     │
         │ shelves     │    │ categories  │    │ permissions │
         │ locations   │    │ inventory   │    └─────────────┘
         │ inventory   │    └─────────────┘
         └─────┬──────┘
               │
        ┌──────┴──────┐
        │             │
    ┌───▼───┐    ┌───▼───┐
    │ 出入库 │    │ 业务管理│
    │ 流程   │    │ 流程    │
    └───────┘    └───────┘
        │            │
    ┌───▼─────────────▼───┐
    │ 同步与审计          │
    │ - operation_logs    │
    │ - nc_sync_records   │
    └─────────────────────┘
```

---

## 数据库表关系矩阵

### 核心表（15个）

#### 第一级：基础设施表

| 表名                | 说明     | 记录数 | 关键字段          |
| ------------------- | -------- | ------ | ----------------- |
| warehouses          | 库房     | 4      | code(WH1-WH4)     |
| shelves             | 货架     | 30     | code(A01-H08)     |
| locations           | 库位     | 180    | code(WH1-A01-1-L) |
| material_categories | 物资分类 | 7      | name              |
| materials           | 物资档案 | ~500+  | name, nc_code     |

#### 第二级：业务流程表

| 表名                | 说明     | 关键外键                         | 核心流程          |
| ------------------- | -------- | -------------------------------- | ----------------- |
| requests            | 领料申请 | requester_id, approver_id        | 员工申请→领导审批 |
| inbound_orders      | 入库单   | material_id, location_id         | 库管入库→库存更新 |
| outbound_orders     | 出库单   | request_id, material_id          | 库管出库→库存扣减 |
| inventory_checks    | 盘点记录 | material_id, location_id         | 库管盘点→差异记录 |
| inventory_transfers | 调拨记录 | from_location_id, to_location_id | 库位间转移        |
| inventory           | 库存     | material_id, location_id         | 实时库存          |

#### 第三级：系统管理表

| 表名             | 说明     | 数据量 | 主要用途       |
| ---------------- | -------- | ------ | -------------- |
| users            | 用户     | ~50    | 认证、权限控制 |
| role_permissions | 权限配置 | ~40    | 细粒度权限管理 |
| operation_logs   | 操作日志 | 100W+  | 全流程审计追溯 |
| nc_sync_records  | 同步记录 | ~10W   | NC6.5对账      |

---

## 表结构速查表

### 1. 库房信息表 (warehouses)

```
ID │ CODE │ NAME  │ LOCATION │ TOTAL_SHELVES │ CREATED_AT
───┼──────┼───────┼──────────┼───────────────┼──────────
1  │ WH1  │ 1号   │ 南侧     │ 8             │ 2026-04-21
2  │ WH2  │ 2号   │ 北侧     │ 8             │ 2026-04-21
3  │ WH3  │ 3号   │ 东侧     │ 7             │ 2026-04-21
4  │ WH4  │ 4号   │ 西侧     │ 7             │ 2026-04-21
```

### 2. 货架信息表 (shelves)

```
ID │ WAREHOUSE_ID │ CODE │ LEVELS │ POSITIONS_PER_LEVEL
───┼──────────────┼──────┼────────┼────────────────────
1  │ 1            │ A01  │ 3      │ 2
2  │ 1            │ A02  │ 3      │ 2
...
30 │ 4            │ G07  │ 3      │ 2
```

### 3. 库位表 (locations) - 四级编码

```
ID  │ SHELF_ID │ CODE           │ LEVEL │ POSITION │ CAPACITY │ IS_ACTIVE
────┼──────────┼────────────────┼───────┼──────────┼──────────┼──────────
1   │ 1        │ WH1-A01-1-L    │ 1     │ L        │ 100.00   │ 1
2   │ 1        │ WH1-A01-1-R    │ 1     │ R        │ 100.00   │ 1
3   │ 1        │ WH1-A01-2-L    │ 2     │ L        │ 100.00   │ 1
4   │ 1        │ WH1-A01-2-R    │ 2     │ R        │ 100.00   │ 1
5   │ 1        │ WH1-A01-3-L    │ 3     │ L        │ 100.00   │ 1
6   │ 1        │ WH1-A01-3-R    │ 3     │ R        │ 100.00   │ 1
...
180 │ 30       │ WH4-G07-3-R    │ 3     │ R        │ 100.00   │ 1
```

### 4. 物资分类表 (material_categories)

```
ID │ NAME      │ CODE   │ DESCRIPTION
───┼───────────┼────────┼─────────────────────
1  │ 保养耗材  │ MC001  │ 设备保养耗材
2  │ 车间配件  │ MC002  │ 车间生产设备配件
3  │ 泵类备件  │ MC003  │ 泵类备件
4  │ 生产耗材  │ MC004  │ 生产线耗材
5  │ 工矿配件  │ MC005  │ 工矿工具液压配件
6  │ 劳保用品  │ MC006  │ 劳保用品
7  │ 行政物资  │ MC007  │ 后勤行政物资
```

### 5. 物资档案表 (materials)

```
ID │ CATEGORY_ID │ NAME    │ CODE    │ SPECIFICATION │ MODEL  │ UNIT │ SAFETY_STOCK │ NC_CODE
───┼─────────────┼─────────┼─────────┼───────────────┼────────┼──────┼──────────────┼──────────
1  │ 1           │ 液压油  │ MAT001  │ 46#           │ ...    │ 桶   │ 10.00        │ NC_MAT001
2  │ 2           │ 轴承    │ MAT002  │ NSK 6205      │ 6205   │ 个   │ 100.00       │ NC_MAT002
3  │ 3           │ 油封    │ MAT003  │ φ10×18×7     │ ...    │ 个   │ 50.00        │ NC_MAT003
```

### 6. 库存表 (inventory)

```
ID │ MATERIAL_ID │ LOCATION_ID │ QUANTITY │ UPDATED_AT
───┼─────────────┼─────────────┼──────────┼──────────────
1  │ 1           │ 1           │ 5.00     │ 2026-04-21
2  │ 1           │ 2           │ 3.00     │ 2026-04-21
3  │ 2           │ 5           │ 80.00    │ 2026-04-21
```

### 7. 用户表 (users)

```
ID │ USERNAME   │ REAL_NAME │ DEPARTMENT │ ROLE                  │ IS_ACTIVE
───┼────────────┼───────────┼────────────┼───────────────────────┼──────────
1  │ admin      │ 系统管理  │ 管理部     │ warehouse_manager     │ 1
2  │ emp001     │ 张三      │ 车间A      │ employee              │ 1
3  │ leader001  │ 王五      │ 车间A      │ team_leader           │ 1
4  │ director   │ 赵六      │ 生产部     │ department_leader     │ 1
5  │ warehouse  │ 孙七      │ 库房       │ warehouse_manager     │ 1
6  │ finance    │ 周八      │ 财务部     │ finance               │ 1
```

### 8. 领料申请表 (requests) 数据示例

```
ID │ REQUEST_NO   │ REQUESTER_ID │ MATERIAL_ID │ QUANTITY │ STATUS   │ APPROVER_ID │ APPROVED_AT     │ CREATED_AT
───┼──────────────┼──────────────┼─────────────┼──────────┼──────────┼─────────────┼─────────────────┼──────────
1  │ LQ20260421001│ 2            │ 1           │ 5.00     │ approved │ 4           │ 2026-04-21 10:30│ 2026-04-21
2  │ LQ20260421002│ 2            │ 2           │ 20.00    │ pending  │ NULL        │ NULL            │ 2026-04-21
3  │ LQ20260421003│ 3            │ 3           │ 10.00    │ rejected │ 4           │ 2026-04-21 09:15│ 2026-04-21
```

---

## 业务流程与表关联

### 流程1：员工领料申请

```
员工 → 创建记录 → requests表
                  ├─ requester_id (申请人)
                  ├─ material_id (物资)
                  ├─ quantity (数量)
                  └─ status = 'pending'

领导 → 审批       → 更新requests表
                  ├─ approver_id (审批人)
                  ├─ status = 'approved'/'rejected'
                  └─ approved_at (审批时间)

库管 → 出库       → 创建outbound_orders记录
                  ├─ request_id (关联申请)
                  ├─ material_id、location_id
                  ├─ quantity (出库数量)
                  └─ is_synced_to_nc = FALSE

                → 更新inventory表
                  └─ quantity -= outbound_quantity

财务 → 同步NC     → 更新nc_sync_records表
                  ├─ sync_type = 'outbound'
                  ├─ sync_status = 'success'
                  └─ synced_at (同步时间)

                → 更新outbound_orders表
                  ├─ is_synced_to_nc = TRUE
                  └─ nc_order_no (NC单号)
```

### 流程2：入库操作

```
库管 → 创建入库单  → inbound_orders表
                  ├─ material_id、location_id
                  ├─ quantity (入库数量)
                  ├─ supplier (供应商)
                  └─ warehouse_manager_id (库管)

                → 更新inventory表
                  └─ quantity += inbound_quantity

                → 记录operation_logs
                  ├─ user_id (库管)
                  ├─ action = '入库'
                  └─ details (JSON)

财务 → 同步NC     → nc_sync_records表
                  └─ sync_status = 'success'
```

### 流程3：库存盘点

```
库管 → 执行盘点    → inventory_checks表
                  ├─ material_id、location_id
                  ├─ expected_quantity (账面)
                  ├─ actual_quantity (实际)
                  ├─ difference (差异)
                  └─ status = 'pending'

确认盘点          → 更新inventory表
                  └─ quantity = actual_quantity

                → 记录operation_logs
                  └─ action = '盘点'
```

---

## 权限矩阵

```
┌──────────────────┬──────────┬──────────┬────────────┬───────────────┬──────────┐
│ 功能/权限         │ 员工     │ 班长     │ 领导       │ 库管          │ 财务     │
├──────────────────┼──────────┼──────────┼────────────┼───────────────┼──────────┤
│ 查看库存          │ ✓ 仅自己 │ ✓ 全部   │ ✓ 全部     │ ✓ 全部        │ ✓ 统计   │
│ 查看库位位置      │ ✓        │ ✓        │ ✓          │ ✓             │ ✗        │
│ 提交领料申请      │ ✓ 个人   │ ✓ 班组   │ ✗          │ ✗             │ ✗        │
│ 审批领料申请      │ ✗        │ ✗        │ ✓          │ ✗             │ ✗        │
│ 创建入库单        │ ✗        │ ✗        │ ✗          │ ✓             │ ✗        │
│ 创建出库单        │ ✗        │ ✗        │ ✗          │ ✓             │ ✗        │
│ 库存盘点          │ ✗        │ ✗        │ ✗          │ ✓             │ ✗        │
│ 库存调拨          │ ✗        │ ✗        │ ✗          │ ✓             │ ✗        │
│ 物资建档          │ ✗        │ ✗        │ ✗          │ ✓             │ ✗        │
│ 查看消耗报表      │ ✗        │ ✗        │ ✓ 部门     │ ✓             │ ✓        │
│ 查看成本报表      │ ✗        │ ✗        │ ✗          │ ✗             │ ✓        │
│ 查看NC对账        │ ✗        │ ✗        │ ✗          │ ✗             │ ✓        │
│ 查看操作日志      │ ✗        │ ✗        │ ✗          │ ✓             │ ✓        │
└──────────────────┴──────────┴──────────┴────────────┴───────────────┴──────────┘
```

---

## 关键索引设计

```
表名                    │ 索引字段                      │ 目的
────────────────────────┼───────────────────────────────┼─────────────
warehouses              │ code                          │ 快速查询库房
shelves                 │ warehouse_id, code            │ 按库房查货架
locations               │ shelf_id, level, position     │ 查询库位
materials               │ category_id, name, code       │ 查询物资
inventory               │ material_id, location_id      │ 库存查询
requests                │ requester_id, status, date    │ 申请查询
outbound_orders         │ request_id, material_id, date │ 出库单查询
operation_logs          │ user_id, action, date         │ 日志查询
nc_sync_records         │ sync_type, sync_status, date  │ 同步查询
```

---

## 库存计算公式

### 物资总库存

```sql
SELECT SUM(quantity) FROM inventory WHERE material_id = ?
```

### 库位可用库存

```sql
SELECT quantity FROM inventory
WHERE material_id = ? AND location_id = ?
```

### 物资库存状态

```sql
SELECT
    m.id,
    m.name,
    COALESCE(SUM(i.quantity), 0) as total_qty,
    m.safety_stock,
    CASE
        WHEN COALESCE(SUM(i.quantity), 0) < m.safety_stock THEN '紧急'
        WHEN COALESCE(SUM(i.quantity), 0) < m.warning_threshold THEN '预警'
        ELSE '正常'
    END as status
FROM materials m
LEFT JOIN inventory i ON m.id = i.material_id
GROUP BY m.id
```

---

## 数据同步到NC6.5流程

```
本地操作                NC6.5同步流程                    财务对账
  │                          │                            │
  ├─ 创建入库单 ──────> 记录nc_sync_records ──────────> 导入成本
  │ is_synced=FALSE    sync_status=pending
  │
  ├─ 库管确认 ──────→ 触发同步任务
  │                   └─ API推送到NC
  │
  ├─ 同步成功 ──────→ 更新状态 ──────────────────────> 财务验证
      is_synced=TRUE      synced_at=NOW()
      nc_order_no=NC001

如果同步失败：
  ├─ attempt_count++
  ├─ error_message记录
  └─ 自动重试（最多3次）
      └─ 失败后预警库管手动处理
```

---

## 数据库容量规划

| 表名             | 单条记录大小 | 预期年增量 | 5年数据量 | 存储空间   |
| ---------------- | ------------ | ---------- | --------- | ---------- |
| requests         | 200B         | 50K        | 250K      | 50MB       |
| inbound_orders   | 180B         | 30K        | 150K      | 27MB       |
| outbound_orders  | 180B         | 50K        | 250K      | 45MB       |
| inventory_checks | 200B         | 20K        | 100K      | 20MB       |
| operation_logs   | 500B         | 200K       | 1M        | 500MB      |
| nc_sync_records  | 250B         | 80K        | 400K      | 100MB      |
| **合计**         | -            | -          | -         | **~750MB** |

---

## 系统可用性设计

### 本地独立运行

- 所有业务数据完整存储于本地
- NC6.5故障时不影响库房日常操作
- 提供离线模式支持

### 高可用方案（可选）

- MySQL主从复制
- 故障自动转移
- 定期全量备份

### 数据一致性机制

- 严格的外键约束
- 事务完整性保证
- 操作日志长期保存
- 定期与NC对账

---

**架构版本**：v1.0  
**最后更新**：2026年04月21日  
**适用范围**：大红柳滩矿区仓储管理系统
