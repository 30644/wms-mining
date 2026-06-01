"""
第六步开发规划
系统完整功能补充与优化
"""

# ============================================================================

# 一、第六步目标概述

# ============================================================================

基于第五步出入库核心业务模块的完成，第六步将继续完善整个系统：

1. 领料申请完整业务流程
2. 库存盘点和调整模块
3. 库存转移管理功能
4. 数据统计和报表体系
5. 系统用户和权限配置完善
6. 前端应用开发
7. 系统测试和优化
8. 生产部署和文档

# ============================================================================

# 二、模块详细规划

# ============================================================================

### 2.1 领料申请完整业务流程

#### 功能需求

1. 员工创建领料申请
   - 选择需要的物资及数量
   - 提供申请原因和用途
   - 关联成本中心或工单
   - 支持多行物资申请
   - 自动生成申请单号

2. 班长/组长初审
   - 检查申请数量的合理性
   - 检查申请人权限
   - 可以修改申请内容或驳回
   - 初审通过后转给领导批准

3. 部门领导批准
   - 最终审批申请
   - 批准后自动生成出库单
   - 批准金额达到一定额度需要更高权限
   - 支持批量批准

4. 库管执行出库
   - 将批准的申请单转为出库单
   - 实际出库时进行二次库存确认
   - 记录出库执行人和实际出库时间
   - 支持部分出库和延期出库

#### 数据模型

```
Request 表结构：
- id
- request_no              # 申请单号（SQ + YYYYMMDD + 001）
- applicant_id            # 申请人ID
- applicant_name          # 申请人名称
- department_id           # 申请部门ID
- cost_center_code        # 成本中心
- work_order_no          # 关联工单号
- total_amount           # 申请总金额
- status                 # 状态：pending_team_lead_review / pending_leader_review / approved / rejected / cancelled
- team_lead_id           # 班长ID
- team_lead_reviewed_at  # 班长审核时间
- team_lead_comment      # 班长意见
- leader_id              # 领导ID
- leader_reviewed_at     # 领导审核时间
- leader_comment         # 领导意见
- created_at
- updated_at

RequestLine 表结构（申请行项目）：
- id
- request_id
- material_id
- unit_price             # 单价
- requested_quantity     # 申请数量
- approved_quantity      # 批准数量
- actual_quantity        # 实际出库数量
- status
```

#### API 接口

```
POST   /api/requests                    创建领料申请
GET    /api/requests                    获取申请列表（分页、筛选）
GET    /api/requests/{request_id}       获取申请详情
PUT    /api/requests/{request_id}       修改申请（状态为pending时）
POST   /api/requests/{request_id}/team-lead-review       班长审核
POST   /api/requests/{request_id}/leader-review          领导批准
POST   /api/requests/{request_id}/cancel                 作废申请
GET    /api/requests/{request_id}/outbound-orders        查看关联的出库单
```

### 2.2 库存盘点和调整模块

#### 功能需求

1. 创建盘点任务
   - 指定盘点范围（全库房/指定库位/指定物资）
   - 创建盘点清单
   - 指定盘点人员
   - 设置盘点期限
   - 生成盘点二维码

2. 现场盘点执行
   - 扫描二维码打开盘点界面
   - 扫描物资条码
   - 输入实际库存数量
   - 拍照上传证据
   - 实时显示差异（账面 vs 实际）

3. 盘点数据审核
   - 查看盘点结果统计
   - 分析盘盈盘亏原因
   - 批准/拒绝盘点结果
   - 按照结果自动生成调整单

4. 库存调整执行
   - 生成盘亏出库单（自动）
   - 生成盘盈入库单（自动）
   - 执行库存更正

#### 数据模型

```
InventoryCheck 表结构：
- id
- check_no               # 盘点单号（PD + YYYYMMDD + 001）
- warehouse_id           # 库房ID
- location_ids           # 库位列表（JSON）
- material_ids           # 物资列表（JSON）
- status                 # pending / in_progress / under_review / completed / cancelled
- total_lines            # 总行数
- checked_lines          # 已盘点行数
- discrepancy_lines      # 差异行数
- created_by_id          # 创建人
- created_at
- updated_at

InventoryCheckLine 表结构：
- id
- check_id
- material_id
- location_id
- book_quantity          # 账面库存
- actual_quantity        # 实际库存
- difference             # 差异数量
- discrepancy_reason     # 差异原因
- photo_url              # 盘点照片
- checked_by_id          # 盘点人
- checked_at
```

#### API 接口

```
POST   /api/inventory-check              创建盘点任务
GET    /api/inventory-check              获取盘点任务列表
GET    /api/inventory-check/{check_id}   获取盘点任务详情
POST   /api/inventory-check/{check_id}/start           开始盘点
POST   /api/inventory-check/{check_id}/lines/{line_id} 盘点项目数据上报
POST   /api/inventory-check/{check_id}/submit          提交盘点
POST   /api/inventory-check/{check_id}/approve         批准盘点
POST   /api/inventory-check/{check_id}/generate-adjustment   生成调整单
```

### 2.3 库存转移管理功能

#### 功能需求

1. 库位间转移
   - 同一库房内库位间的物资转移
   - 支持整箱转移或数量输入
   - 需要库管员审核
   - 自动生成转移单

2. 库房间转移
   - 不同库房间的物资转移
   - 出发库房生成出库单
   - 目的库房生成入库单
   - 需要两个库房库管员确认

3. 转移单管理
   - 创建转移申请
   - 出发库房发货确认
   - 目的库房收货确认
   - 转移单历史记录

#### 数据模型

```
InventoryTransfer 表结构：
- id
- transfer_no            # 转移单号（ZB + YYYYMMDD + 001）
- transfer_type          # location / warehouse
- material_id
- quantity
- from_location_id       # 源库位
- to_location_id         # 目标库位
- from_warehouse_id      # 源库房
- to_warehouse_id        # 目标库房
- reason                 # 转移原因
- status                 # pending / in_transit / received / cancelled
- created_by_id
- confirmed_by_id        # 确认人
- confirmed_at
```

#### API 接口

```
POST   /api/inventory-transfer              创建库存转移
GET    /api/inventory-transfer              获取转移单列表
GET    /api/inventory-transfer/{transfer_id}   获取转移单详情
POST   /api/inventory-transfer/{transfer_id}/ship             出发确认
POST   /api/inventory-transfer/{transfer_id}/receive          收货确认
POST   /api/inventory-transfer/{transfer_id}/cancel           作废转移
```

### 2.4 数据统计和报表体系

#### 功能需求

1. 消耗统计报表
   - 按物资统计消耗量和消耗金额
   - 按部门统计消耗统计
   - 按日期统计趋势
   - 支持导出Excel

2. 库存趋势分析
   - 显示库存变化曲线
   - 显示库存周转率
   - 显示超期库存物资
   - 显示库存成本分析

3. 成本统计报表
   - 库存总成本
   - 采购成本统计
   - 消耗成本统计
   - 支持按日期/部门/物资分组

4. 预警统计报表
   - 库存预警统计
   - 超期采购单统计
   - 超期领料申请统计
   - 待同步NC单据统计

5. 盘点报表
   - 盘点准确率统计
   - 差异原因分析
   - 盘亏损失统计
   - 盘盈原因分析

#### API 接口

```
GET    /api/reports/consumption         消耗统计报表
GET    /api/reports/inventory-trend     库存趋势报表
GET    /api/reports/cost                成本统计报表
GET    /api/reports/warnings            预警统计报表
GET    /api/reports/inventory-check     盘点统计报表
POST   /api/reports/export              导出报表为Excel
```

### 2.5 系统用户和权限配置完善

#### 功能需求

1. 用户管理完善
   - 支持部门管理员维护部门用户
   - 支持离职用户禁用
   - 支持用户权限授权
   - 支持用户登录日志查询

2. 角色权限细化
   - 支持自定义角色
   - 支持权限细粒度控制
   - 支持按岗位分配权限
   - 支持权限时间限制

3. 数据权限控制
   - 支持按部门隔离数据
   - 支持按库房隔离数据
   - 支持按物资类别隔离
   - 库管只能查看自己库房的数据

#### API 接口

```
GET    /api/users                       获取用户列表
POST   /api/users                       创建用户
PUT    /api/users/{user_id}             修改用户
DELETE /api/users/{user_id}             删除用户
POST   /api/roles                       创建角色
GET    /api/roles                       获取角色列表
PUT    /api/roles/{role_id}             修改角色权限
GET    /api/permissions                 获取权限列表
POST   /api/user-permissions/{user_id}  为用户授权
```

### 2.6 前端应用开发

#### web-admin 后台管理系统

1. 物资档案管理页面
2. 库存管理页面
3. 入出库业务操作页面
4. 领料申请管理页面
5. 库存盘点页面
6. 报表展示页面
7. 系统配置和权限管理页面
8. 数据查询和统计页面

#### wechat-miniapp 微信小程序

1. 员工领料申请
2. 库存查询
3. 申请审核（管理端）
4. 现场盘点扫描
5. 我的申请历史

#### 功能特性

- 响应式设计
- 移动端适配
- 权限控制
- 数据实时更新
- 导出功能
- 二维码扫描
- 拍照上传

### 2.7 系统测试和优化

#### 测试范围

1. 单元测试
   - 服务层单元测试
   - 工具函数测试
   - 验证规则测试

2. 集成测试
   - API端到端测试
   - 业务流程完整性测试
   - 数据一致性测试

3. 性能测试
   - 并发压力测试
   - 大数据量性能测试
   - 数据库查询优化

4. 安全测试
   - SQL注入防护
   - 权限访问控制
   - 敏感数据保护

#### 优化方向

1. 数据库优化
   - 添加关键索引
   - 查询语句优化
   - 分区表设计

2. 缓存策略
   - Redis缓存热数据
   - 缓存更新机制
   - 缓存失效策略

3. 异步处理
   - 后台任务队列
   - 事件驱动架构
   - 定时任务处理

4. 代码优化
   - 消除重复代码
   - 提高代码复用性
   - 改进error handling

### 2.8 生产部署和文档

#### 部署步骤

1. 环境准备
   - 生产服务器配置
   - 数据库部署和备份
   - Redis缓存部署
   - 消息队列部署

2. 应用部署
   - Docker镜像制作
   - Kubernetes编排
   - 负载均衡配置
   - 日志收集

3. 灾备方案
   - 数据库主从复制
   - 应用服务高可用
   - 故障转移机制
   - 数据备份恢复

#### 文档完善

1. 用户手册
   - 各模块操作说明
   - 常见问题解答
   - 视频教程制作

2. 管理员手册
   - 系统配置说明
   - 数据备份恢复
   - 故障排查指南
   - 性能调优建议

3. 开发文档
   - API文档完整版
   - 数据库文档
   - 系统架构文档
   - 二次开发指南

4. 运维文档
   - 部署指南
   - 监控告警配置
   - 日志查询方法
   - 故障处理流程

# ============================================================================

# 三、开发优先级排序

# ============================================================================

### 第一阶段（高优先级）- 直接依赖用户常用功能

1. 领料申请完整业务流程
   - 直接支持员工的日常工作
   - 与出库业务紧密耦合
   - 完整了系统核心流程

2. 库存盘点和调整模块
   - 完成系统库存闭环
   - 解决库存差异问题
   - 提供审计证据

3. 报表统计模块
   - 支持数据决策
   - 提供成本分析
   - 满足审计需求

### 第二阶段（中优先级）- 系统完善功能

1. 库存转移管理
   - 库房间物资流转
   - 库位优化调整

2. 前端web-admin开发
   - 提供用户操作界面
   - 提高系统易用性

3. 用户权限完善
   - 更细粒度的权限控制
   - 数据隔离保护

### 第三阶段（低优先级）- 扩展和优化

1. 微信小程序开发
   - 移动端应用
   - 提高用户体验

2. 系统测试和优化
   - 性能和安全加固
   - 稳定性提升

3. 生产部署和文档
   - 上线准备
   - 文档完善

# ============================================================================

# 四、资源投入估计

# ============================================================================

### 开发工时

- 领料申请: 40-50小时
- 库存盘点: 50-60小时
- 报表系统: 40-50小时
- 库存转移: 30-40小时
- 权限完善: 20-30小时
- 前端开发: 100-150小时
- 测试: 50-80小时
- 文档: 30-40小时

### 总计: 360-480小时 (约9-12周)

# ============================================================================

# 五、风险预警

# ============================================================================

1. 前端开发周期长
   - 建议分模块开发和上线
   - 后端优先上线，前端逐步完善

2. 性能压力测试
   - 需要重点关注并发库存操作
   - 建议在第三阶段进行

3. 数据迁移复杂
   - 如果有历史数据迁移需求
   - 需要专门规划和测试

4. 用户培训时间
   - 留足用户培训和试用期
   - 建议上线前2-4周进行培训

# ============================================================================

# 六、成功标准

# ============================================================================

第六步完成的成功标准：

1. 功能完整性
   - 所有规划功能模块都已实现
   - 业务流程完整且自洽
   - 无功能缺陷

2. 质量标准
   - 代码覆盖率 > 80%
   - 无关键缺陷
   - 性能指标达标

3. 文档完整性
   - API文档完整准确
   - 用户手册可用
   - 开发文档充分

4. 用户满意度
   - 系统易用性好
   - 操作效率提升
   - 用户反馈正面

5. 系统稳定性
   - 业务连续性保证
   - 数据安全有保障
   - 故障可快速恢复
     """
