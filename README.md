# 大红柳滩矿区智能仓储管理系统 (WMS)

基于 Vue 3 + FastAPI + SQLite 的矿区智能仓储管理系统，支持多角色协作、入库/出库/调拨/报废/退货全流程、采购审批、库存分析、NC数据同步、AI 图片识别搜索等。

---

## 目录

- [应用场景](#应用场景)
- [技术架构](#技术架构)
- [功能模块](#功能模块)
- [快速开始](#快速开始)
- [部署方法](#部署方法)
- [用户使用手册](#用户使用手册)
- [项目结构](#项目结构)

---

## 应用场景

**大红柳滩矿区**地处偏远，物资供应周期长、库存管理复杂。本系统专为矿区仓储管理设计，解决以下核心痛点：

| 场景 | 痛点 | 解决方案 |
|---|---|---|
| 物资入库验收 | 到货物资需质检审核，流程不规范 | 到货入库 → 质检审核 → 上架入库 四级流程 |
| 领料出库 | 多部门领料审批链长，易出错 | 领料申请 → 班长审批 → 出库执行 |
| 库存调拨 | 多仓库间物料调拨无记录 | 调拨单创建 → 审批 → 自动执行 |
| 报废退库 | 损坏物料需报废、退货处理 | 报废/退货 → 审批中心统一审批 |
| 采购计划 | 库存不足需快速补货 | 预警触发 → 采购清单 → 财务+领导二级审批 |
| 数据对账 | WMS与NC系统数据不一致 | 一键同步NC数据 + 可视化对账图表 |
| 应急物资 | 安全库存不足无人知晓 | 应急物资列表 + 自动预警 + 一键生成采购计划 |
| AI 识物 | 矿区人员不识专业物资编码 | 拍照 → AI识别关键词 → 语义搜索物料 |

---

## 技术架构

```
┌─────────────────────────────────────────────────┐
│              前端 (Vue 3 + Element Plus)          │
│  Port: 3000 (开发) / Nginx 静态文件 (生产)        │
├─────────────────────────────────────────────────┤
│              后端 (FastAPI + SQLAlchemy)          │
│  Port: 8765                                      │
├─────────────────────────────────────────────────┤
│              数据库 (SQLite)                      │
│  warehouse.db                                     │
├─────────────────────────────────────────────────┤
│  外部服务: 阿里云 Qwen-VL (AI识图)                │
│            DeepSeek API (语义搜索)                 │
│            用友 NC6.5 (数据同步)                   │
└─────────────────────────────────────────────────┘
```

### 技术栈

| 层级 | 技术 | 版本要求 |
|---|---|---|
| 前端框架 | Vue 3 (Options API) | ≥3.3 |
| UI 组件库 | Element Plus | ≥2.3 |
| 图表 | ECharts | ≥5.4 |
| 路由 | Vue Router | ≥4.2 |
| 状态管理 | Pinia | ≥2.1 |
| HTTP 客户端 | Axios | ≥1.4 |
| 后端框架 | FastAPI | ≥0.104 |
| ORM | SQLAlchemy | ≥2.0 |
| 数据验证 | Pydantic | ≥2.0 |
| 认证 | JWT (python-jose) | — |
| 数据库 | SQLite | ≥3.35 |
| E2E 测试 | Playwright | ≥1.40 |

---

## 功能模块

### 1. 工作台
仪表盘式首页，统计卡片 + 快捷操作 + 待办事项 + 实时时钟

### 2. 基础资料
- 物料管理（分类、编码、规格、单位、安全库存）
- 仓库管理（多仓库、库区库位）
- 供应商管理
- 部门管理

### 3. 库存管理
- **现存量** — 实时库存看板
- **库存盘点** — 盘点计划 → 录入 → 审核 → 差异处理
- **库存预警** — 安全库存阈值配置 + 自动预警通知
- **库存台账** — 出入库流水明细
- **库存调拨** — 仓库间物料转移
- **应急物资** — 低库存物资列表 + 一键生成采购计划

### 4. 业务操作
- **到货入库** — 创建入库单 → 提交验收 → 质检审核 → 上架入库
- **出库领料** — 创建出库单 → 提交审批 → 审批通过 → 执行出库
- **领料申请** — 员工发起领料 + AI 拍照识别物料
- **报废退库** — 报废单创建 → 审批 → 自动执行
- **退货管理** — 退货单创建 → 审批 → 自动执行

### 5. 采购清单
- 采购单创建（财务审批 → 领导审批 二级流转）
- 超级管理员单级审批
- 采购执行与状态跟踪

### 6. 审批中心
统一的审批入口，集中处理：入库验收、出库审批、调拨审批、报废审批、退货审批、采购审批

### 7. 数据报表
| 报表 | 图表类型 |
|---|---|
| 报表仪表盘 | 综合看板 |
| 数据大屏 | 全屏监控 |
| 成本分析 | 水平条形图（按部门金额） |
| 出库分析 | 水平条形图（按部门金额，支持点击下钻） |
| 库存分析 | 周转率柱状图 + 呆滞物料水平图 + 库龄饼图 |
| 数据对账 | WMS vs NC 水平对比图 |

### 8. NC 数据同步
- NC 连接配置（地址/Token/超时）
- 数据同步任务管理
- 同步状态统计 + 重试机制

### 9. 系统设置
- 用户管理（自定义账号 + 随机密码生成 + 部门下拉 + 角色权限）
- 角色管理
- 消息通知（站内信 + 已读/未读 + 一键已读）
- 数据备份（备份/下载/删除/恢复）
- 操作日志（关键词模糊搜索 + CSV 导出）
- 系统参数（公司名称/安全库存/备份周期等）

### 10. AI 智能
- **拍照识物** — 摄像头拍照 → Qwen-VL 识别 → 关键词搜索物料
- **语义搜索** — 自然语言描述 → DeepSeek 扩展关键词 → 物料匹配

---

## 快速开始

### 环境要求

- **Python** ≥ 3.10
- **Node.js** ≥ 18
- **npm** ≥ 9

### 1. 后端启动

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8765 --reload
```

启动后访问 http://localhost:8765/docs 查看 API 文档。

### 2. 前端启动

```bash
cd web-admin
npm install
npm run serve
```

访问 http://localhost:3000 进入系统。

### 3. 默认账号

| 用户名 | 密码 | 角色 |
|---|---|---|
| admin | adm123 | 超级管理员 |

---

## 部署方法

### 后端 (生产环境)

```bash
# 使用 Gunicorn + Uvicorn
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8765

# 或 systemd 服务
sudo tee /etc/systemd/system/wms.service << 'EOF'
[Unit]
Description=WMS Backend
After=network.target
[Service]
Type=simple
WorkingDirectory=/opt/wms/backend
ExecStart=/opt/wms/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8765
Restart=always
[Install]
WantedBy=multi-user.target
EOF
sudo systemctl enable --now wms
```

### 前端 (Nginx)

```bash
cd web-admin && npm run build
cp -r dist/* /var/www/wms/

# Nginx 配置
server {
    listen 80;
    server_name wms.example.com;
    root /var/www/wms;
    index index.html;
    location / { try_files $uri $uri/ /index.html; }
    location /api/ {
        proxy_pass http://127.0.0.1:8765/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 数据库备份

```bash
# 定时备份 (crontab)
0 2 * * * cp /opt/wms/backend/warehouse.db /opt/wms/backups/warehouse_$(date +\%Y\%m\%d).db
```

---

## 用户使用手册

### 角色与权限

| 角色 | 权限范围 |
|---|---|
| **超级管理员** | 全部功能，系统设置，用户管理 |
| **库管领导** | 仓库管理、库存操作、报表查看、审批 |
| **库管** | 出入库执行、库存盘点、调拨报废 |
| **财务** | 报表查看、NC 数据同步 |
| **采购员** | 采购清单创建、供应商管理 |
| **到货审核员** | 入库质检审核 |
| **车间班长** | 领料申请、采购审批 |
| **部门领导** | 出库审批、报表查看 |
| **车间员工** | 领料申请、库存查询 |
| **查看员** | 只读查看 |

### 入库流程
1. 库管点击「到货入库」→「新增入库单」
2. 填写物资信息、数量、供应商、批次
3. 提交审核，状态变为「待验收」
4. 质检员在「审批中心」审核通过
5. 库管执行入库，库存自动更新

### 领料出库流程
1. 员工点击「领料申请」→「新建申请」
2. 选择物料（支持 AI 拍照识别）、填写数量、领用部门
3. 提交申请 → 审批中心 → 部门领导审批
4. 库管在「出库领料」中执行出库

### 采购流程
1. 采购员在「采购清单」创建采购单，选择物料、数量、仓库
2. 提交 → 财务审批 → 领导审批（超级管理员单级审批）
3. 审批通过后采购员执行采购

### 数据备份
1. 系统设置 → 数据备份 → 点击「立即备份」
2. 可下载或删除历史备份，支持一键恢复

### 操作日志
1. 系统设置 → 操作日志
2. 关键词搜索（空格分隔多词），按操作类型/时间筛选
3. 点击「导出」下载 CSV

---

## 项目结构

```
warehouse-management-system/
├── backend/
│   ├── app/
│   │   ├── main.py              # 应用入口
│   │   ├── config.py            # 配置文件
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # 数据模型
│   │   ├── routes/              # API 路由
│   │   ├── services/            # 业务逻辑
│   │   ├── schemas/             # Pydantic 验证
│   │   └── utils/               # 工具函数
│   ├── requirements.txt
│   └── warehouse.db
├── web-admin/
│   └── src/
│       ├── api/services.js      # API 调用
│       ├── config/permissions.js # 菜单 & 权限
│       ├── router/index.js      # 路由
│       ├── views/               # 页面组件
│       │   ├── dashboard/       # 工作台
│       │   ├── inventory/       # 库存管理
│       │   ├── inbound/         # 入库
│       │   ├── outbound/        # 出库
│       │   ├── report/          # 报表
│       │   ├── system/          # 系统设置
│       │   └── ...
│       └── App.vue              # 全局样式
├── e2e-test.mjs                 # E2E 测试
└── README.md
```

---

## 测试

```bash
npx playwright install chromium
node e2e-test.mjs
```

47 个检查点，覆盖全部核心业务模块。
