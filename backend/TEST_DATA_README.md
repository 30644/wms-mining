# 矿山仓储管理系统 - 测试数据说明

## 📊 测试数据概览

系统已初始化符合矿山实际业务环境的测试数据，所有测试数据使用 **[TEST_DATA]** 标记，便于日后清理。

## ✅ 已创建的测试数据

### 1. 物资分类 (5个)

- 采矿设备 - MINING_EQUIPMENT
- 运输设备 - TRANSPORT_EQUIPMENT
- 安全用品 - SAFETY_EQUIPMENT
- 耗材配件 - CONSUMABLES
- 电气设备 - ELECTRICAL_EQUIPMENT

### 2. 矿山物资 (13件)

#### 采矿设备

- 风钻 (FZ-001) - 件
- 凿岩钎杆 (ZY-002) - 支
- 防爆灯 (FBD-003) - 盏

#### 运输设备

- 矿用车轮 (CL-004) - 条
- 装载机斗齿 (DJ-005) - 条

#### 安全用品

- 安全帽 (AQ-006) - 顶
- 自救器 (ZJQ-007) - 个
- 防尘口罩 (FK-008) - 个

#### 耗材配件

- 液压油 (YY-009) - 升
- 皮带 (PD-010) - 条
- 轴承 (ZC-011) - 套

#### 电气设备

- 电缆 (DX-012) - 米
- 变压器 (BY-013) - 台

### 3. 仓库 (4个)

- WH1 - 主仓库（矿区主库房）
- WH2 - 配件仓库（矿山配件库房）
- WH3 - 安全用品仓库（矿工安全用品库房）
- WH4 - 应急物资库（应急备用物资库）

### 4. 货架和库位

- 每个仓库：4个货架 × 6个库位/货架 = 24个库位
- 总计：96个库位，覆盖4层级编码体系

### 5. 库存 (13条记录)

- 将13件物资均匀分配到库位
- 每件物资初始库存100-1000件（随机）

### 6. 供应商 (3家)

- [TEST_DATA]矿山设备供应公司 - 13500000001
- [TEST_DATA]安全用品供应商 - 13600000002
- [TEST_DATA]配件维修商 - 13700000003

### 7. 业务单据

#### 调拨订单 (2个)

- 订单编号: TR{timestamp}{序号}
- 状态: draft（草稿）
- 每个订单包含2个物料明细

#### 报废订单 (2个)

- 订单编号: SC{timestamp}{序号}
- 状态: draft（草稿）
- 每个订单包含2个物料明细

#### 退货订单 (2个)

- 订单编号: RT{timestamp}{序号}
- 状态: draft（草稿）
- 每个订单包含2个物料明细

## 🗑️ 清理测试数据

### 方法1：运行清理脚本（推荐）

```bash
cd backend
python init_test_data.py --cleanup
```

这将删除所有包含 `[TEST_DATA]` 标记的记录。

### 方法2：手动SQL清理

```sql
-- 删除测试物资
DELETE FROM materials WHERE name LIKE '%[TEST_DATA]%';

-- 删除测试分类
DELETE FROM material_categories WHERE name LIKE '%[TEST_DATA]%';

-- 删除测试供应商
DELETE FROM suppliers WHERE supplier_name LIKE '%[TEST_DATA]%';

-- 删除测试调拨单
DELETE FROM transfer_orders WHERE remark LIKE '%[TEST_DATA]%';

-- 删除测试报废单
DELETE FROM scrap_orders WHERE remark LIKE '%[TEST_DATA]%';

-- 删除测试退货单
DELETE FROM return_orders WHERE remark LIKE '%[TEST_DATA]%';
```

### 方法3：从UI删除

1. **删除调拨单**
   - 访问调拨管理 → 列表页面
   - 搜索包含"[TEST_DATA]"的订单
   - 删除相关记录

2. **删除报废单**
   - 访问报废管理 → 列表页面
   - 搜索包含"[TEST_DATA]"的订单
   - 删除相关记录

3. **删除退货单**
   - 访问退货管理 → 列表页面
   - 搜索包含"[TEST_DATA]"的订单
   - 删除相关记录

4. **删除物资和分类**
   - 访问物资管理 → 物资列表
   - 按名称搜索，删除"[TEST_DATA]"标记的物资
   - 删除相关分类

5. **删除供应商**
   - 访问供应商管理
   - 搜索并删除"[TEST_DATA]"标记的供应商

## 📝 测试建议

### 1. 入库测试

- 创建新的入库单
- 选择测试物资（如：风钻 FZ-001）
- 输入库位和数量
- 测试"保存"和"提交审核"功能

### 2. 出库测试

- 创建出库单
- 使用测试物资进行领料
- 测试数量校验和库存扣减

### 3. 调拨测试

- 编辑现有测试调拨单或创建新的
- 测试从WH1调拨到WH2等操作
- 验证两个仓库库存变化

### 4. 报废测试

- 编辑现有测试报废单或创建新的
- 报废安全用品等物资
- 验证库存减少

### 5. 退货测试

- 编辑现有测试退货单或创建新的
- 选择测试供应商
- 输入退货物资和数量

## 🔍 查看测试数据

### 使用MySQL客户端查看

```sql
-- 查看所有测试物资
SELECT * FROM materials WHERE name LIKE '%[TEST_DATA]%';

-- 查看调拨单详情
SELECT * FROM transfer_orders WHERE remark LIKE '%[TEST_DATA]%';

-- 查看报废单详情
SELECT * FROM scrap_orders WHERE remark LIKE '%[TEST_DATA]%';

-- 查看退货单详情
SELECT * FROM return_orders WHERE remark LIKE '%[TEST_DATA]%';

-- 查看库存分布
SELECT m.name, l.code, inv.quantity
FROM inventory inv
JOIN materials m ON inv.material_id = m.id
JOIN locations l ON inv.location_id = l.id
WHERE m.name LIKE '%[TEST_DATA]%';
```

### 使用API查询

**查看测试物资列表：**

```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/api/materials?page=1&page_size=50"
```

**查看调拨单列表：**

```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/api/transfer/list"
```

## ⚠️ 注意事项

1. **不要在生产环境中使用**这些测试数据
2. **在添加真实数据之前**，建议删除所有测试数据
3. **搜索时**可以直接搜索"[TEST_DATA]"快速定位测试记录
4. **确保删除测试数据后**再切换到生产使用
5. 如遇问题，可查看后端日志进行诊断

## 📚 相关文档

- [系统架构文档](./README.md)
- [数据库设计文档](./DATABASE_DESIGN_DOCUMENT.md)
- [API文档](../docs/api.md)

---

**最后更新时间**: 2026-05-07  
**数据初始化脚本**: `init_test_data.py`  
**清理脚本**: `init_test_data.py --cleanup`
