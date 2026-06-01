# 大红柳滩矿区智能仓储管理系统

## 项目概述

本系统为大红柳滩矿区专用智能仓储管理系统，实现库房-货架-库位三级精准定位管理，支持多角色权限控制和领料审批流程。后端使用Python + FastAPI，前端包括微信小程序和Web管理后台，数据库为MySQL。

## 技术栈

- 后端：Python + FastAPI
- 数据库：MySQL
- 前端：微信原生小程序 + Web管理后台（Vue.js）
- 部署：轻量化，适合新手维护

## 安装与运行

1. 后端：安装依赖 `pip install -r requirements.txt`，运行 `uvicorn app.main:app --reload`
2. 微信小程序：使用微信开发者工具打开wechat-miniapp目录
3. Web后台：安装依赖 `npm install`，运行 `npm run serve`

## 文档

- [API文档](docs/api.md)
- [部署指南](docs/deployment.md)
