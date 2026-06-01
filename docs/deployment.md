# 部署指南

## 后端部署

1. 安装Python 3.8+
2. 安装依赖: `pip install -r requirements.txt`
3. 配置MySQL数据库，修改config.py中的DATABASE_URL
4. 运行: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## 前端部署

- 微信小程序：使用微信开发者工具发布
- Web后台：构建后部署到Nginx或Apache

## 数据库初始化

运行后端时，SQLAlchemy会自动创建表结构。
