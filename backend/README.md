# 后端项目说明

## 功能模块

- 用户认证与权限管理
- 物资库存管理
- 领料申请与审批流程
- 入库/出库/盘点操作
- 库位管理
- 报表统计

## 数据库配置

在config.py中配置MySQL连接信息。

## 运行

```bash
uvicorn app.main:app --reload
```
