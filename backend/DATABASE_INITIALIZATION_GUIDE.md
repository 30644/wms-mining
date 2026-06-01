# 数据库初始化与部署指南

## 一、前置准备

### 1. 确保MySQL已安装（版本≥5.7）

```bash
mysql --version
```

### 2. 创建MySQL用户和数据库

```sql
-- 登录MySQL
mysql -u root -p

-- 创建用户
CREATE USER 'warehouse'@'localhost' IDENTIFIED BY 'warehouse_password_2026';

-- 授予权限
GRANT ALL PRIVILEGES ON warehouse_db.* TO 'warehouse'@'localhost';
FLUSH PRIVILEGES;
```

---

## 二、导入数据库结构脚本

### 方式一：命令行导入（推荐）

```bash
# 进入backend目录
cd c:\Users\zhu\Desktop\python\warehouse-management-system\backend

# 导入SQL脚本
mysql -u warehouse -p warehouse_db < database_schema.sql

# 输入密码：warehouse_password_2026
```

### 方式二：MySQL Workbench图形化导入

1. 打开MySQL Workbench
2. 新建连接至本地MySQL
3. File → Open SQL Script → 选择database_schema.sql
4. 执行脚本（Ctrl+Shift+Enter）

### 方式三：Python脚本导入（推荐用于自动化部署）

```python
import mysql.connector
from mysql.connector import Error

def init_database():
    """初始化数据库表结构"""
    try:
        # 连接MySQL
        conn = mysql.connector.connect(
            host='localhost',
            user='warehouse',
            password='warehouse_password_2026',
            database='warehouse_db'
        )
        cursor = conn.cursor()

        # 读取SQL脚本
        with open('database_schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()

        # 执行SQL脚本
        for statement in sql_script.split(';'):
            if statement.strip():
                cursor.execute(statement)

        conn.commit()
        print("✓ 数据库初始化成功")
        cursor.close()
        conn.close()

    except Error as e:
        print(f"✗ 数据库初始化失败: {e}")

if __name__ == "__main__":
    init_database()
```

---

## 三、验证数据库初始化

### 验证表已创建

```sql
USE warehouse_db;
SHOW TABLES;
```

应该显示以下表：

- warehouses
- shelves
- locations
- material_categories
- materials
- inventory
- users
- role_permissions
- requests
- inbound_orders
- outbound_orders
- inventory_checks
- operation_logs
- nc_sync_records
- inventory_transfers

### 验证视图已创建

```sql
SHOW VIEWS;
```

应该显示：

- v_current_inventory
- v_inventory_warning
- v_department_consumption

### 验证初始数据

```sql
-- 查询库房
SELECT * FROM warehouses;

-- 查询物资分类
SELECT * FROM material_categories;

-- 查询权限配置
SELECT * FROM role_permissions LIMIT 10;
```

---

## 四、初始化系统用户

### 创建默认管理员账户

```sql
INSERT INTO users (username, hashed_password, real_name, department, role, is_active)
VALUES ('admin', '$2b$12$...', '系统管理员', '管理部', 'warehouse_manager', TRUE);
```

**注意**：实际密码应该使用bcrypt加密，示例如下：

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 生成密码哈希
hashed = pwd_context.hash("admin123456")
print(hashed)  # $2b$12$...

# 验证密码
verify = pwd_context.verify("admin123456", hashed)
print(verify)  # True
```

### 创建测试用户

```sql
-- 创建员工用户
INSERT INTO users (username, hashed_password, real_name, department, role)
VALUES
('emp001', '$2b$12$...', '张三', '车间A', 'employee'),
('emp002', '$2b$12$...', '李四', '车间B', 'employee');

-- 创建班长用户
INSERT INTO users (username, hashed_password, real_name, department, role)
VALUES ('leader001', '$2b$12$...', '王五', '车间A', 'team_leader');

-- 创建领导用户
INSERT INTO users (username, hashed_password, real_name, department, role)
VALUES ('director001', '$2b$12$...', '赵六', '生产部', 'department_leader');

-- 创建库管用户
INSERT INTO users (username, hashed_password, real_name, department, role)
VALUES ('warehouse001', '$2b$12$...', '孙七', '库房', 'warehouse_manager');

-- 创建财务用户
INSERT INTO users (username, hashed_password, real_name, department, role)
VALUES ('finance001', '$2b$12$...', '周八', '财务部', 'finance');
```

---

## 五、生成初始货架和库位

### 自动生成货架和库位的SQL脚本

```sql
-- 1. 为WH1库房生成货架A01-A08和对应库位
INSERT INTO shelves (warehouse_id, code, levels, positions_per_level)
SELECT id, CONCAT('A', LPAD(seq, 2, '0')), 3, 2
FROM warehouses
CROSS JOIN (
    SELECT @row := @row + 1 as seq FROM (
        SELECT @row := 0 UNION SELECT 1 UNION SELECT 2 UNION SELECT 3
        UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7
    ) t
) numbers
WHERE warehouses.code = 'WH1';

-- 2. 生成库位（以WH1-A01为例）
INSERT INTO locations (shelf_id, warehouse_id, code, level, position)
SELECT
    s.id,
    w.id,
    CONCAT(w.code, '-', s.code, '-', l.level, '-', p.position),
    l.level,
    p.position
FROM warehouses w
JOIN shelves s ON w.id = s.warehouse_id
CROSS JOIN (SELECT 1 as level UNION SELECT 2 UNION SELECT 3) l
CROSS JOIN (SELECT 'L' as position UNION SELECT 'R') p
WHERE w.code = 'WH1' AND s.code = 'A01';

-- 3. 其他库房类似操作...
```

**建议**：使用Python脚本自动生成，避免SQL过于复杂。

---

## 六、导入初始物资档案

### 创建示例物资

```sql
-- 保养耗材示例
INSERT INTO materials (category_id, name, code, specification, model, unit, safety_stock, warning_threshold, nc_code)
SELECT id, '液压油', 'MAT001', '46#', 'ISO VG 46', '桶', 10.00, 5.00, 'NC_MAT001'
FROM material_categories WHERE name = '保养耗材';

-- 车间配件示例
INSERT INTO materials (category_id, name, code, specification, model, unit, safety_stock, warning_threshold, nc_code)
SELECT id, '轴承', 'MAT002', 'NSK 6205', '6205', '个', 100.00, 50.00, 'NC_MAT002'
FROM material_categories WHERE name = '车间生产设备配件';
```

---

## 七、配置FastAPI连接

### 修改backend/app/config.py

```python
# MySQL连接配置
DATABASE_URL = "mysql+pymysql://warehouse:warehouse_password_2026@localhost:3306/warehouse_db"

# JWT密钥
SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8小时
```

### 修改backend/app/main.py

确保包含以下初始化代码：

```python
from app.database import engine
from app.models import Base

# 创建所有表（如果不存在）
Base.metadata.create_all(bind=engine)
```

---

## 八、数据库维护脚本

### 备份数据库

```bash
# 全量备份
mysqldump -u warehouse -p warehouse_db > warehouse_backup_$(date +%Y%m%d).sql

# 输入密码：warehouse_password_2026
```

### 恢复数据库

```bash
# 恢复指定日期的备份
mysql -u warehouse -p warehouse_db < warehouse_backup_20260421.sql
```

### 检查数据库健康状况

```sql
-- 检查表大小
SELECT
    TABLE_NAME,
    ROUND(((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024), 2) AS SIZE_MB
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'warehouse_db'
ORDER BY SIZE_MB DESC;

-- 检查慢查询日志
SHOW VARIABLES LIKE 'slow_query%';

-- 查看表统计信息
ANALYZE TABLE warehouses;
ANALYZE TABLE materials;
ANALYZE TABLE inventory;
```

---

## 九、常见问题排查

### 问题1：导入脚本时出现 "Access denied"

**解决**：

1. 确认用户名和密码正确
2. 确认用户对warehouse_db有完全权限

```sql
GRANT ALL PRIVILEGES ON warehouse_db.* TO 'warehouse'@'localhost';
```

### 问题2：库位编码重复

**解决**：

- 检查INSERT语句中的CONCAT逻辑
- 确保warehouse_id、shelf_id、level、position组合唯一

### 问题3：外键约束错误

**解决**：

1. 确保先创建主表（warehouses→shelves→locations）
2. 外键关联的记录必须存在
3. 检查级联删除/更新设置

### 问题4：Python连接失败

**解决**：

```python
# 安装连接驱动
pip install mysql-connector-python
# 或
pip install PyMySQL
```

---

## 十、数据库监控和优化

### 启用慢查询日志

```sql
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;
```

### 监控连接数

```sql
SHOW PROCESSLIST;
SHOW STATUS LIKE 'Threads%';
```

### 定期维护

```sql
-- 重建索引
OPTIMIZE TABLE warehouses;
OPTIMIZE TABLE materials;
OPTIMIZE TABLE inventory;

-- 更新统计信息
ANALYZE TABLE warehouses;
ANALYZE TABLE materials;
ANALYZE TABLE inventory;
```

---

## 十一、生产环境部署建议

1. **使用专业的MySQL版本**（不建议SQLite或嵌入式数据库）
2. **启用主从复制**：确保数据高可用
3. **配置备份策略**：每天全备+每小时增量备份
4. **监控告警**：监控磁盘空间、连接数、慢查询
5. **定期对账**：与NC6.5进行一致性校验
6. **权限隔离**：不同应用使用不同账户

---

**初始化完成检查清单**：

- [ ] 数据库已创建
- [ ] 15个数据表已创建
- [ ] 3个视图已创建
- [ ] 4个库房记录已创建
- [ ] 货架和库位已自动生成
- [ ] 初始用户已创建
- [ ] 物资档案已导入
- [ ] FastAPI已连接到数据库
- [ ] 备份脚本已配置

---

**部署完成后**，可启动FastAPI服务器进行集成测试。
