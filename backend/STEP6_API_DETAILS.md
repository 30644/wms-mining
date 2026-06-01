# 第六步：库存管理高级功能模块 API 文档

## 模块概述

第六步实现三个库存管理高级功能模块：

1. **库存盘点模块** (`/api/inventory-check`) - 库存盘点全流程管理
2. **库存预警模块** (`/api/inventory-alert`) - 库存阈值预警管理
3. **库存流水台账模块** (`/api/inventory-ledger`) - 库存变动追溯与统计分析

---

## 一、库存盘点模块

### 1.1 接口列表

| 序号 | 接口路径                                  | 方法 | 功能说明             | 权限要求               |
| ---- | ----------------------------------------- | ---- | -------------------- | ---------------------- |
| 1    | `/api/inventory-check/orders`             | POST | 创建盘点单           | inventory_check:create |
| 2    | `/api/inventory-check/orders`             | GET  | 获取盘点单列表       | inventory_check:list   |
| 3    | `/api/inventory-check/orders/{id}`        | GET  | 获取盘点单详情       | inventory_check:detail |
| 4    | `/api/inventory-check/orders/{id}/submit` | POST | 提交审核             | inventory_check:submit |
| 5    | `/api/inventory-check/orders/{id}/review` | POST | 审核盘点单           | inventory_check:review |
| 6    | `/api/inventory-check/orders/{id}/adjust` | POST | 执行库存调整         | inventory_check:adjust |
| 7    | `/api/inventory-check/orders/{id}/cancel` | POST | 作废盘点单           | inventory_check:cancel |
| 8    | `/api/inventory-check/items/input`        | POST | 录入盘点数据         | inventory_check:input  |
| 9    | `/api/inventory-check/items/batch-input`  | POST | 批量录入盘点数据     | inventory_check:input  |
| 10   | `/api/inventory-check/types`              | GET  | 获取盘点类型列表     | 公开                   |
| 11   | `/api/inventory-check/statuses`           | GET  | 获取盘点单状态列表   | 公开                   |
| 12   | `/api/inventory-check/item-statuses`      | GET  | 获取盘点明细状态列表 | 公开                   |

### 1.2 盘点类型说明

| 类型值    | 说明                         |
| --------- | ---------------------------- |
| full      | 全盘（所有库存物料）         |
| partial   | 抽盘（随机抽取部分物料）     |
| warehouse | 按仓库（指定仓库的所有物料） |
| category  | 按分类（指定分类的所有物料） |
| material  | 按物料（指定物料列表）       |

### 1.3 盘点单状态说明

| 状态值         | 说明   |
| -------------- | ------ |
| draft          | 草稿   |
| pending_review | 待审核 |
| approved       | 已审核 |
| completed      | 已完成 |
| cancelled      | 已作废 |

### 1.4 盘点明细状态说明

| 状态值    | 说明   |
| --------- | ------ |
| pending   | 待盘点 |
| inputed   | 已录入 |
| confirmed | 已确认 |

### 1.5 使用流程

```
1. 创建盘点单 → POST /api/inventory-check/orders
   - 选择盘点类型（全盘/抽盘/按仓库/按分类/按物料）
   - 指定盘点日期和范围

2. 录入盘点数据 → POST /api/inventory-check/items/input
   - 逐条录入实盘数量
   - 或使用批量录入

3. 提交审核 → POST /api/inventory-check/orders/{id}/submit
   - 所有明细录入完成后提交

4. 审核盘点单 → POST /api/inventory-check/orders/{id}/review
   - 审核通过或驳回

5. 执行库存调整 → POST /api/inventory-check/orders/{id}/adjust
   - 审核通过后可执行
   - 自动更新库存并生成流水记录
```

### 1.6 请求示例

#### 创建盘点单

```json
POST /api/inventory-check/orders
{
    "check_type": "full",
    "check_date": "2024-01-15",
    "remark": "2024年第一季度全盘"
}
```

#### 录入盘点数据

```json
POST /api/inventory-check/items/input
{
    "check_item_id": 1,
    "actual_quantity": 100,
    "difference_reason": "记录误差",
    "remark": "实际清点数量"
}
```

#### 审核盘点单

```json
POST /api/inventory-check/orders/1/review
{
    "approved": true,
    "review_comment": "数据核实无误，同意调整"
}
```

---

## 二、库存预警模块

### 2.1 接口列表

| 序号 | 接口路径                                    | 方法   | 功能说明         | 权限要求                      |
| ---- | ------------------------------------------- | ------ | ---------------- | ----------------------------- |
| 1    | `/api/inventory-alert/configs`              | POST   | 创建预警配置     | inventory_alert:config:create |
| 2    | `/api/inventory-alert/configs`              | GET    | 获取预警配置列表 | inventory_alert:config:list   |
| 3    | `/api/inventory-alert/configs/{id}`         | PUT    | 更新预警配置     | inventory_alert:config:update |
| 4    | `/api/inventory-alert/configs/{id}`         | DELETE | 删除预警配置     | inventory_alert:config:delete |
| 5    | `/api/inventory-alert/generate`             | POST   | 生成库存预警     | inventory_alert:generate      |
| 6    | `/api/inventory-alert/alerts`               | GET    | 获取预警列表     | inventory_alert:list          |
| 7    | `/api/inventory-alert/alerts/{id}`          | GET    | 获取预警详情     | inventory_alert:detail        |
| 8    | `/api/inventory-alert/alerts/{id}/process`  | POST   | 处理预警         | inventory_alert:process       |
| 9    | `/api/inventory-alert/alerts/batch-process` | POST   | 批量处理预警     | inventory_alert:process       |
| 10   | `/api/inventory-alert/statistics`           | GET    | 获取预警统计     | inventory_alert:statistics    |
| 11   | `/api/inventory-alert/alert-types`          | GET    | 获取预警类型列表 | 公开                          |
| 12   | `/api/inventory-alert/alert-levels`         | GET    | 获取预警级别列表 | 公开                          |
| 13   | `/api/inventory-alert/alert-statuses`       | GET    | 获取预警状态列表 | 公开                          |

### 2.2 预警类型说明

| 类型值     | 说明     |
| ---------- | -------- |
| min_stock  | 库存不足 |
| max_stock  | 库存过剩 |
| zero_stock | 零库存   |

### 2.3 预警级别说明

| 级别值   | 说明 |
| -------- | ---- |
| low      | 低   |
| medium   | 中   |
| high     | 高   |
| critical | 紧急 |

### 2.4 预警状态说明

| 状态值     | 说明   |
| ---------- | ------ |
| pending    | 待处理 |
| processing | 处理中 |
| resolved   | 已解决 |
| ignored    | 已忽略 |

### 2.5 使用流程

```
1. 配置预警规则 → POST /api/inventory-alert/configs
   - 可针对物料、分类、仓库设置阈值
   - 设置最小/最大库存阈值
   - 设置预警级别

2. 生成预警 → POST /api/inventory-alert/generate
   - 扫描库存，对比配置生成预警
   - 可定时执行（如每日检查）

3. 查看预警 → GET /api/inventory-alert/alerts
   - 按状态、级别、类型筛选

4. 处理预警 → POST /api/inventory-alert/alerts/{id}/process
   - 标记为已解决或忽略
   - 可批量处理
```

### 2.6 请求示例

#### 创建预警配置

```json
POST /api/inventory-alert/configs
{
    "material_id": 1,
    "warehouse_id": 1,
    "min_quantity": 10,
    "max_quantity": 1000,
    "alert_level": "high",
    "enabled": true,
    "remark": "关键物料库存预警"
}
```

#### 处理预警

```json
POST /api/inventory-alert/alerts/1/process
{
    "resolved": true,
    "handle_remark": "已补充库存"
}
```

---

## 三、库存流水台账模块

### 3.1 接口列表

| 序号 | 接口路径                                     | 方法 | 功能说明             | 权限要求                    |
| ---- | -------------------------------------------- | ---- | -------------------- | --------------------------- |
| 1    | `/api/inventory-ledger/records`              | GET  | 获取库存流水列表     | inventory_ledger:list       |
| 2    | `/api/inventory-ledger/records`              | POST | 手动创建库存流水     | inventory_ledger:create     |
| 3    | `/api/inventory-ledger/records/{id}`         | GET  | 获取库存流水详情     | inventory_ledger:detail     |
| 4    | `/api/inventory-ledger/material/{id}/trace`  | GET  | 物料追溯查询         | inventory_ledger:trace      |
| 5    | `/api/inventory-ledger/summary`              | GET  | 获取库存汇总         | inventory_ledger:summary    |
| 6    | `/api/inventory-ledger/trend`                | GET  | 获取库存趋势         | inventory_ledger:trend      |
| 7    | `/api/inventory-ledger/warehouse-statistics` | GET  | 获取仓库统计         | inventory_ledger:statistics |
| 8    | `/api/inventory-ledger/export`               | POST | 导出库存流水         | inventory_ledger:export     |
| 9    | `/api/inventory-ledger/ledger-types`         | GET  | 获取流水类型列表     | 公开                        |
| 10   | `/api/inventory-ledger/ledger-statuses`      | GET  | 获取流水状态列表     | 公开                        |
| 11   | `/api/inventory-ledger/doc-types`            | GET  | 获取关联单据类型列表 | 公开                        |

### 3.2 流水类型说明

| 类型值           | 说明     |
| ---------------- | -------- |
| inbound          | 入库     |
| outbound         | 出库     |
| transfer         | 调拨     |
| check_adjustment | 盘点调整 |
| inventory_loss   | 盘亏     |
| inventory_profit | 盘盈     |
| return           | 退货     |
| scrap            | 报废     |
| manual           | 手动调整 |

### 3.3 流水状态说明

| 状态值    | 说明   |
| --------- | ------ |
| pending   | 待处理 |
| confirmed | 已确认 |
| cancelled | 已取消 |

### 3.4 使用流程

```
1. 查询流水记录 → GET /api/inventory-ledger/records
   - 按物料、仓库、类型、日期等筛选
   - 支持分页查询

2. 物料追溯 → GET /api/inventory-ledger/material/{id}/trace
   - 查看指定物料的所有变动记录
   - 可按批次号筛选

3. 库存汇总 → GET /api/inventory-ledger/summary
   - 按仓库/分类维度汇总库存

4. 趋势分析 → GET /api/inventory-ledger/trend
   - 查看库存变化趋势
   - 支持按天/周/月分组

5. 导出数据 → POST /api/inventory-ledger/export
   - 导出Excel或CSV格式
```

### 3.5 请求示例

#### 查询库存流水

```
GET /api/inventory-ledger/records?material_id=1&start_date=2024-01-01&end_date=2024-01-31
```

#### 物料追溯

```
GET /api/inventory-ledger/material/1/trace?warehouse_id=1
```

#### 库存趋势

```
GET /api/inventory-ledger/trend?material_id=1&start_date=2024-01-01&end_date=2024-01-31&group_by=day
```

#### 导出流水

```json
POST /api/inventory-ledger/export
{
    "material_id": 1,
    "start_date": "2024-01-01",
    "end_date": "2024-01-31",
    "export_format": "excel"
}
```

---

## 四、权限配置参考

### 4.1 角色权限矩阵

| 权限                        | 仓库管理员 | 员工 | 组长 | 超级管理员 |
| --------------------------- | ---------- | ---- | ---- | ---------- |
| inventory_check:create      | ✓          | -    | ✓    | ✓          |
| inventory_check:list        | ✓          | ✓    | ✓    | ✓          |
| inventory_check:detail      | ✓          | ✓    | ✓    | ✓          |
| inventory_check:input       | ✓          | ✓    | ✓    | ✓          |
| inventory_check:submit      | ✓          | -    | ✓    | ✓          |
| inventory_check:review      | ✓          | -    | ✓    | ✓          |
| inventory_check:adjust      | ✓          | -    | -    | ✓          |
| inventory_check:cancel      | ✓          | -    | -    | ✓          |
| inventory_alert:config:\*   | ✓          | -    | -    | ✓          |
| inventory_alert:generate    | ✓          | -    | -    | ✓          |
| inventory_alert:list        | ✓          | ✓    | ✓    | ✓          |
| inventory_alert:process     | ✓          | -    | ✓    | ✓          |
| inventory_alert:statistics  | ✓          | -    | ✓    | ✓          |
| inventory_ledger:list       | ✓          | ✓    | ✓    | ✓          |
| inventory_ledger:detail     | ✓          | ✓    | ✓    | ✓          |
| inventory_ledger:trace      | ✓          | ✓    | ✓    | ✓          |
| inventory_ledger:summary    | ✓          | -    | ✓    | ✓          |
| inventory_ledger:trend      | ✓          | -    | ✓    | ✓          |
| inventory_ledger:statistics | ✓          | -    | ✓    | ✓          |
| inventory_ledger:export     | ✓          | -    | ✓    | ✓          |
| inventory_ledger:create     | ✓          | -    | -    | ✓          |

---

## 五、数据库表结构

### 5.1 库存盘点相关表

```sql
-- 盘点单主表
CREATE TABLE inventory_check_orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    check_no VARCHAR(50) UNIQUE NOT NULL COMMENT '盘点单号',
    check_type VARCHAR(20) NOT NULL COMMENT '盘点类型',
    check_date DATE NOT NULL COMMENT '盘点日期',
    warehouse_id INT COMMENT '仓库ID',
    category_id INT COMMENT '分类ID',
    status VARCHAR(20) DEFAULT 'draft' COMMENT '状态',
    total_items INT DEFAULT 0 COMMENT '总条目数',
    expected_total DECIMAL(15,2) DEFAULT 0 COMMENT '账面总量',
    actual_total DECIMAL(15,2) DEFAULT 0 COMMENT '实盘总量',
    difference_total DECIMAL(15,2) DEFAULT 0 COMMENT '差异总量',
    creator_id INT NOT NULL COMMENT '创建人ID',
    reviewer_id INT COMMENT '审核人ID',
    reviewed_at DATETIME COMMENT '审核时间',
    remark VARCHAR(500) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 盘点明细表
CREATE TABLE inventory_check_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    check_order_id INT NOT NULL COMMENT '盘点单ID',
    material_id INT NOT NULL COMMENT '物料ID',
    warehouse_id INT NOT NULL COMMENT '仓库ID',
    location_id INT COMMENT '库位ID',
    expected_quantity DECIMAL(15,3) DEFAULT 0 COMMENT '账面数量',
    actual_quantity DECIMAL(15,3) DEFAULT 0 COMMENT '实盘数量',
    difference DECIMAL(15,3) DEFAULT 0 COMMENT '差异数量',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '状态',
    difference_reason VARCHAR(200) COMMENT '差异原因',
    input_operator_id INT COMMENT '录入人ID',
    inputed_at DATETIME COMMENT '录入时间',
    remark VARCHAR(200) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### 5.2 库存预警相关表

```sql
-- 预警配置表
CREATE TABLE inventory_alert_configs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    material_id INT COMMENT '物料ID（精确配置）',
    category_id INT COMMENT '分类ID（分类级别配置）',
    warehouse_id INT COMMENT '仓库ID',
    min_quantity DECIMAL(15,3) COMMENT '最小库存阈值',
    max_quantity DECIMAL(15,3) COMMENT '最大库存阈值',
    alert_level VARCHAR(20) DEFAULT 'medium' COMMENT '预警级别',
    enabled TINYINT(1) DEFAULT 1 COMMENT '是否启用',
    creator_id INT NOT NULL COMMENT '创建人ID',
    remark VARCHAR(200) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 预警记录表
CREATE TABLE inventory_alerts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    material_id INT NOT NULL COMMENT '物料ID',
    warehouse_id INT NOT NULL COMMENT '仓库ID',
    location_id INT COMMENT '库位ID',
    alert_type VARCHAR(20) NOT NULL COMMENT '预警类型',
    alert_level VARCHAR(20) NOT NULL COMMENT '预警级别',
    current_quantity DECIMAL(15,3) DEFAULT 0 COMMENT '当前库存',
    threshold_min DECIMAL(15,3) COMMENT '最小阈值',
    threshold_max DECIMAL(15,3) COMMENT '最大阈值',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '状态',
    handler_id INT COMMENT '处理人ID',
    handled_at DATETIME COMMENT '处理时间',
    handle_remark VARCHAR(200) COMMENT '处理备注',
    remark VARCHAR(200) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### 5.3 库存流水台账相关表

```sql
-- 库存流水台账表
CREATE TABLE inventory_ledger (
    id INT PRIMARY KEY AUTO_INCREMENT,
    ledger_no VARCHAR(50) UNIQUE NOT NULL COMMENT '流水号',
    material_id INT NOT NULL COMMENT '物料ID',
    warehouse_id INT NOT NULL COMMENT '仓库ID',
    location_id INT COMMENT '库位ID',
    ledger_type VARCHAR(20) NOT NULL COMMENT '流水类型',
    quantity DECIMAL(15,3) NOT NULL COMMENT '数量（正数增加，负数减少）',
    before_quantity DECIMAL(15,3) DEFAULT 0 COMMENT '变动前数量',
    after_quantity DECIMAL(15,3) DEFAULT 0 COMMENT '变动后数量',
    unit_price DECIMAL(15,4) COMMENT '单价',
    amount DECIMAL(15,2) COMMENT '金额',
    batch_no VARCHAR(50) COMMENT '批次号',
    related_doc_type VARCHAR(30) COMMENT '关联单据类型',
    related_doc_no VARCHAR(50) COMMENT '关联单据号',
    status VARCHAR(20) DEFAULT 'confirmed' COMMENT '状态',
    operator_id INT NOT NULL COMMENT '操作人ID',
    remark VARCHAR(200) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 库存快照表
CREATE TABLE inventory_snapshots (
    id INT PRIMARY KEY AUTO_INCREMENT,
    snapshot_no VARCHAR(50) UNIQUE NOT NULL COMMENT '快照单号',
    snapshot_type VARCHAR(20) NOT NULL COMMENT '快照类型',
    snapshot_date DATE NOT NULL COMMENT '快照日期',
    warehouse_id INT COMMENT '仓库ID',
    total_items INT DEFAULT 0 COMMENT '物料种类数',
    total_quantity DECIMAL(15,2) DEFAULT 0 COMMENT '总数量',
    total_amount DECIMAL(15,2) DEFAULT 0 COMMENT '总金额',
    creator_id INT NOT NULL COMMENT '创建人ID',
    remark VARCHAR(200) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 六、测试用例

### 6.1 库存盘点模块测试

```python
# 测试创建盘点单
import requests

base_url = "http://localhost:8000/api"
token = "your_jwt_token"
headers = {"Authorization": f"Bearer {token}"}

# 1. 创建全盘
response = requests.post(
    f"{base_url}/inventory-check/orders",
    json={
        "check_type": "full",
        "check_date": "2024-01-15",
        "remark": "测试全盘"
    },
    headers=headers
)
print(response.json())

# 2. 查询盘点单列表
response = requests.get(
    f"{base_url}/inventory-check/orders",
    params={"status": "draft", "limit": 10},
    headers=headers
)
print(response.json())

# 3. 录入盘点数据
response = requests.post(
    f"{base_url}/inventory-check/items/input",
    json={
        "check_item_id": 1,
        "actual_quantity": 100,
        "difference_reason": "正常误差"
    },
    headers=headers
)
print(response.json())

# 4. 提交审核
response = requests.post(
    f"{base_url}/inventory-check/orders/1/submit",
    headers=headers
)
print(response.json())

# 5. 审核通过
response = requests.post(
    f"{base_url}/inventory-check/orders/1/review",
    json={"approved": True, "review_comment": "数据核实无误"},
    headers=headers
)
print(response.json())

# 6. 执行库存调整
response = requests.post(
    f"{base_url}/inventory-check/orders/1/adjust",
    headers=headers
)
print(response.json())
```

### 6.2 库存预警模块测试

```python
# 测试预警配置
# 1. 创建预警配置
response = requests.post(
    f"{base_url}/inventory-alert/configs",
    json={
        "material_id": 1,
        "warehouse_id": 1,
        "min_quantity": 10,
        "max_quantity": 1000,
        "alert_level": "high"
    },
    headers=headers
)
print(response.json())

# 2. 生成预警
response = requests.post(
    f"{base_url}/inventory-alert/generate",
    headers=headers
)
print(response.json())

# 3. 查询预警列表
response = requests.get(
    f"{base_url}/inventory-alert/alerts",
    params={"status": "pending", "limit": 10},
    headers=headers
)
print(response.json())

# 4. 处理预警
response = requests.post(
    f"{base_url}/inventory-alert/alerts/1/process",
    json={"resolved": True, "handle_remark": "已补充库存"},
    headers=headers
)
print(response.json())

# 5. 查看统计
response = requests.get(
    f"{base_url}/inventory-alert/statistics",
    headers=headers
)
print(response.json())
```

### 6.3 库存流水台账模块测试

```python
# 测试库存流水
# 1. 查询流水列表
response = requests.get(
    f"{base_url}/inventory-ledger/records",
    params={
        "material_id": 1,
        "start_date": "2024-01-01",
        "end_date": "2024-01-31",
        "limit": 20
    },
    headers=headers
)
print(response.json())

# 2. 物料追溯
response = requests.get(
    f"{base_url}/inventory-ledger/material/1/trace",
    params={"warehouse_id": 1, "limit": 50},
    headers=headers
)
print(response.json())

# 3. 库存汇总
response = requests.get(
    f"{base_url}/inventory-ledger/summary",
    params={"warehouse_id": 1},
    headers=headers
)
print(response.json())

# 4. 库存趋势
response = requests.get(
    f"{base_url}/inventory-ledger/trend",
    params={
        "material_id": 1,
        "start_date": "2024-01-01",
        "end_date": "2024-01-31",
        "group_by": "day"
    },
    headers=headers
)
print(response.json())

# 5. 导出流水
response = requests.post(
    f"{base_url}/inventory-ledger/export",
    json={
        "material_id": 1,
        "start_date": "2024-01-01",
        "end_date": "2024-01-31",
        "export_format": "excel"
    },
    headers=headers
)
print(response.json())
```

---

## 七、常见问题

### 7.1 库存盘点

**Q: 提交审核提示"请先录入所有盘点数据"**
A: 确保所有盘点明细都已录入实盘数量后才能提交。

**Q: 审核通过后无法执行库存调整**
A: 只有状态为"approved"的盘点单才能执行库存调整。

**Q: 盘点调整后库存数据不一致**
A: 执行库存调整时会自动生成库存流水记录，检查流水是否正常。

### 7.2 库存预警

**Q: 配置预警后没有生成预警**
A: 需要手动调用生成预警接口，或配置定时任务自动执行。

**Q: 预警重复生成**
A: 系统会自动跳过已存在未处理预警的记录。

### 7.3 库存流水

**Q: 流水记录与实际库存不符**
A: 检查是否有手动调整或异常操作，确保所有业务都通过系统完成。

**Q: 追溯查询数据量太大**
A: 使用日期范围和仓库筛选条件缩小查询范围。

---

## 八、版本历史

| 版本  | 日期    | 说明                           |
| ----- | ------- | ------------------------------ |
| 1.0.0 | 2024-01 | 初始版本，实现三个模块基础功能 |
