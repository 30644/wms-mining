# API文档

## 认证

- POST /auth/login: 用户登录，返回JWT令牌

## 库存管理

- GET /inventory/materials: 获取所有物资信息
- GET /inventory/inventory: 获取库存信息
- GET /inventory/locations: 获取库位信息

## 领料申请

- POST /requests/: 创建领料申请
- GET /requests/: 获取用户领料申请

## 权限说明

- 员工：查询库存、提交申请
- 班长：批量申请
- 领导：审批申请
- 库管：入库、出库、盘点
- 财务：查看报表
