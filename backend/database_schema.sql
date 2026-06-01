-- ============================================================================
-- 大红柳滩矿区智能仓储管理系统 - MySQL数据库完整结构脚本
-- 创建日期: 2026年04月21日
-- 数据库编码: UTF-8MB4
-- 数据库引擎: InnoDB
-- ============================================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS warehouse_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE warehouse_db;

-- ============================================================================
-- 1. 库房信息表
-- ============================================================================
CREATE TABLE warehouses (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '库房ID',
    code VARCHAR(10) NOT NULL UNIQUE COMMENT '库房编码，如WH1、WH2',
    name VARCHAR(50) NOT NULL COMMENT '库房名称',
    location VARCHAR(100) COMMENT '库房物理位置描述',
    total_shelves INT DEFAULT 0 COMMENT '货架总数',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    KEY idx_code (code),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库房信息表';

-- ============================================================================
-- 2. 货架信息表
-- ============================================================================
CREATE TABLE shelves (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '货架ID',
    warehouse_id INT NOT NULL COMMENT '所属库房ID',
    code VARCHAR(20) NOT NULL UNIQUE COMMENT '货架编码，如A11、B23',
    description VARCHAR(100) COMMENT '货架描述',
    levels INT DEFAULT 3 COMMENT '货架层数，固定3层',
    positions_per_level INT DEFAULT 2 COMMENT '每层位置数，固定2个',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_warehouse_id (warehouse_id),
    KEY idx_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='货架信息表';

-- ============================================================================
-- 3. 库位管理表（四级编码：库房-货架-层-左右位）
-- ============================================================================
CREATE TABLE locations (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '库位ID',
    shelf_id INT NOT NULL COMMENT '所属货架ID',
    warehouse_id INT NOT NULL COMMENT '库房ID（冗余字段，加速查询）',
    code VARCHAR(30) NOT NULL UNIQUE COMMENT '库位编码，如WH1-A11-1-L，结构为库房-货架-层-位置',
    level INT NOT NULL COMMENT '层数，1-3',
    position VARCHAR(1) NOT NULL COMMENT '位置，L(左)或R(右)',
    capacity DECIMAL(12, 2) DEFAULT 0.00 COMMENT '库位容量',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (shelf_id) REFERENCES shelves(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_shelf_id (shelf_id),
    KEY idx_warehouse_id (warehouse_id),
    KEY idx_code (code),
    KEY idx_level_position (level, position)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库位管理表，四级编码体系';

-- ============================================================================
-- 4. 物资分类表
-- ============================================================================
CREATE TABLE material_categories (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '分类ID',
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '分类名称',
    code VARCHAR(20) COMMENT '分类编码',
    description TEXT COMMENT '分类描述',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    KEY idx_name (name),
    KEY idx_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='物资分类表';

-- ============================================================================
-- 5. 物资档案表（完整物资信息）
-- ============================================================================
CREATE TABLE materials (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '物资ID',
    category_id INT NOT NULL COMMENT '物资分类ID',
    name VARCHAR(100) NOT NULL COMMENT '物资名称',
    code VARCHAR(50) COMMENT '物资编码',
    specification VARCHAR(100) COMMENT '规格',
    model VARCHAR(100) COMMENT '型号',
    unit VARCHAR(20) NOT NULL DEFAULT '件' COMMENT '计量单位',
    description TEXT COMMENT '物资描述',
    safety_stock DECIMAL(12, 2) DEFAULT 0.00 COMMENT '安全库存量，低于此值触发预警',
    warning_threshold DECIMAL(12, 2) DEFAULT 0.00 COMMENT '库存预警阈值',
    lead_time_days INT DEFAULT 0 COMMENT '采购到货时间（天）',
    max_per_request DECIMAL(12, 2) COMMENT '单次最大领用量限制',
    nc_code VARCHAR(50) COMMENT '对应用友NC物资编码',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_by INT COMMENT '创建人ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (category_id) REFERENCES material_categories(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_category_id (category_id),
    KEY idx_code (code),
    KEY idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='物资档案表';

-- ============================================================================
-- 6. 库存表（实时库存数据）
-- ============================================================================
CREATE TABLE inventory (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '库存ID',
    material_id INT NOT NULL COMMENT '物资ID',
    location_id INT NOT NULL COMMENT '库位ID',
    quantity DECIMAL(12, 2) DEFAULT 0.00 COMMENT '库存数量',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    UNIQUE KEY unique_material_location (material_id, location_id),
    KEY idx_material_id (material_id),
    KEY idx_location_id (location_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存表，实时跟踪每个物资在每个库位的数量';

-- ============================================================================
-- 7. 用户表
-- ============================================================================
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    hashed_password VARCHAR(255) NOT NULL COMMENT '密码哈希值',
    real_name VARCHAR(50) COMMENT '真实姓名',
    department VARCHAR(50) COMMENT '所属部门',
    role VARCHAR(30) NOT NULL COMMENT '角色类型',
    email VARCHAR(100) COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    last_login_at DATETIME COMMENT '最后登录时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    KEY idx_username (username),
    KEY idx_role (role),
    KEY idx_department (department)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ============================================================================
-- 8. 角色权限配置表
-- ============================================================================
CREATE TABLE role_permissions (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '权限ID',
    role VARCHAR(30) NOT NULL COMMENT '角色名称：employee员工、team_leader班长、department_leader领导、warehouse_manager库管、finance财务',
    permission VARCHAR(50) NOT NULL COMMENT '权限标识',
    description VARCHAR(100) COMMENT '权限描述',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY unique_role_permission (role, permission),
    KEY idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色权限配置表，定义各角色权限';

-- ============================================================================
-- 9. 领料申请表
-- ============================================================================
CREATE TABLE requests (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '申请ID',
    request_no VARCHAR(50) NOT NULL UNIQUE COMMENT '申请单号，格式LQ20260421001',
    requester_id INT NOT NULL COMMENT '申请人ID',
    material_id INT NOT NULL COMMENT '物资ID',
    quantity DECIMAL(12, 2) NOT NULL COMMENT '申请数量',
    reason VARCHAR(200) COMMENT '领料原因',
    status VARCHAR(30) DEFAULT 'pending' COMMENT '申请状态：pending待审批、approved已批准、rejected已驳回、completed已完成',
    approver_id INT COMMENT '审批人ID',
    approved_at DATETIME COMMENT '审批时间',
    approval_comment TEXT COMMENT '审批意见',
    is_synced_to_nc BOOLEAN DEFAULT FALSE COMMENT '是否已同步到NC6.5',
    nc_sync_time DATETIME COMMENT 'NC同步时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (approver_id) REFERENCES users(id) ON DELETE SET NULL ON UPDATE CASCADE,
    KEY idx_request_no (request_no),
    KEY idx_requester_id (requester_id),
    KEY idx_status (status),
    KEY idx_created_at (created_at),
    KEY idx_is_synced_to_nc (is_synced_to_nc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='领料申请表，记录员工申领需求';

-- ============================================================================
-- 10. 入库单明细表
-- ============================================================================
CREATE TABLE inbound_orders (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '入库单ID',
    inbound_no VARCHAR(50) NOT NULL UNIQUE COMMENT '入库单号，格式RK20260421001',
    material_id INT NOT NULL COMMENT '物资ID',
    location_id INT NOT NULL COMMENT '入库库位ID',
    quantity DECIMAL(12, 2) NOT NULL COMMENT '入库数量',
    supplier VARCHAR(100) COMMENT '供应商名称',
    warehouse_manager_id INT NOT NULL COMMENT '库管ID（操作人）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    is_synced_to_nc BOOLEAN DEFAULT FALSE COMMENT '是否已同步到NC6.5',
    nc_sync_time DATETIME COMMENT 'NC同步时间',
    nc_order_no VARCHAR(50) COMMENT 'NC入库单号',
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (warehouse_manager_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_inbound_no (inbound_no),
    KEY idx_material_id (material_id),
    KEY idx_created_at (created_at),
    KEY idx_is_synced_to_nc (is_synced_to_nc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='入库单明细表，记录物资入库操作';

-- ============================================================================
-- 11. 出库单明细表
-- ============================================================================
CREATE TABLE outbound_orders (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '出库单ID',
    outbound_no VARCHAR(50) NOT NULL UNIQUE COMMENT '出库单号，格式CK20260421001',
    request_id INT COMMENT '关联的申请ID',
    material_id INT NOT NULL COMMENT '物资ID',
    location_id INT NOT NULL COMMENT '出库库位ID',
    quantity DECIMAL(12, 2) NOT NULL COMMENT '出库数量',
    warehouse_manager_id INT NOT NULL COMMENT '库管ID（操作人）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '出库时间',
    is_synced_to_nc BOOLEAN DEFAULT FALSE COMMENT '是否已同步到NC6.5',
    nc_sync_time DATETIME COMMENT 'NC同步时间',
    nc_order_no VARCHAR(50) COMMENT 'NC出库单号',
    FOREIGN KEY (request_id) REFERENCES requests(id) ON DELETE SET NULL ON UPDATE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (warehouse_manager_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_outbound_no (outbound_no),
    KEY idx_request_id (request_id),
    KEY idx_material_id (material_id),
    KEY idx_created_at (created_at),
    KEY idx_is_synced_to_nc (is_synced_to_nc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='出库单明细表，记录物资出库操作';

-- ============================================================================
-- 12. 库存盘点记录表
-- ============================================================================
CREATE TABLE inventory_checks (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '盘点ID',
    check_no VARCHAR(50) NOT NULL UNIQUE COMMENT '盘点单号，格式PC20260421001',
    check_date DATETIME NOT NULL COMMENT '盘点日期',
    material_id INT NOT NULL COMMENT '物资ID',
    location_id INT NOT NULL COMMENT '库位ID',
    expected_quantity DECIMAL(12, 2) DEFAULT 0.00 COMMENT '账面库存',
    actual_quantity DECIMAL(12, 2) DEFAULT 0.00 COMMENT '实际盘点数量',
    difference DECIMAL(12, 2) DEFAULT 0.00 COMMENT '差异数量（实际-账面）',
    checker_id INT NOT NULL COMMENT '盘点员ID',
    status VARCHAR(30) DEFAULT 'pending' COMMENT '盘点状态：pending待确认、confirmed已确认',
    remark TEXT COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (checker_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_check_no (check_no),
    KEY idx_check_date (check_date),
    KEY idx_checker_id (checker_id),
    KEY idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存盘点记录表';

-- ============================================================================
-- 13. 系统操作日志表（全流程追溯）
-- ============================================================================
CREATE TABLE operation_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    user_id INT NOT NULL COMMENT '操作用户ID',
    action VARCHAR(100) NOT NULL COMMENT '操作类型，如入库、出库、申请、审批、盘点、调库、修改档案',
    module VARCHAR(50) COMMENT '操作模块',
    related_id INT COMMENT '相关业务单据ID',
    related_no VARCHAR(50) COMMENT '相关业务单据号',
    details JSON COMMENT '操作详情（JSON格式，记录修改前后值）',
    ip_address VARCHAR(50) COMMENT '操作IP地址',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    KEY idx_user_id (user_id),
    KEY idx_action (action),
    KEY idx_created_at (created_at),
    KEY idx_related_no (related_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统操作日志表，记录所有操作用于追溯和审计';

-- ============================================================================
-- 14. NC6.5数据同步记录表
-- ============================================================================
CREATE TABLE nc_sync_records (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '同步记录ID',
    sync_type VARCHAR(50) NOT NULL COMMENT '同步类型：inbound入库、outbound出库、inventory库存',
    business_id INT NOT NULL COMMENT '业务单据ID',
    business_no VARCHAR(50) NOT NULL COMMENT '业务单据号',
    nc_code VARCHAR(50) COMMENT 'NC端编码/单号',
    sync_status VARCHAR(30) DEFAULT 'pending' COMMENT '同步状态：pending待同步、success已同步、failed失败、retrying重试中',
    attempt_count INT DEFAULT 0 COMMENT '同步尝试次数',
    error_message TEXT COMMENT '错误信息',
    synced_at DATETIME COMMENT '同步完成时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    KEY idx_sync_type (sync_type),
    KEY idx_sync_status (sync_status),
    KEY idx_business_no (business_no),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='NC6.5数据同步记录表，预留同步接口，支持故障重试';

-- ============================================================================
-- 15. 库存调拨记录表（物资库位转移）
-- ============================================================================
CREATE TABLE inventory_transfers (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '调拨ID',
    transfer_no VARCHAR(50) NOT NULL UNIQUE COMMENT '调拨单号，格式DB20260421001',
    material_id INT NOT NULL COMMENT '物资ID',
    from_location_id INT NOT NULL COMMENT '源库位ID',
    to_location_id INT NOT NULL COMMENT '目标库位ID',
    quantity DECIMAL(12, 2) NOT NULL COMMENT '调拨数量',
    reason VARCHAR(200) COMMENT '调拨原因',
    warehouse_manager_id INT NOT NULL COMMENT '操作库管ID',
    status VARCHAR(30) DEFAULT 'completed' COMMENT '调拨状态',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '调拨时间',
    FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (from_location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (to_location_id) REFERENCES locations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (warehouse_manager_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    KEY idx_transfer_no (transfer_no),
    KEY idx_material_id (material_id),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存调拨记录表';

-- ============================================================================
-- 初始化数据
-- ============================================================================

-- 插入库房数据
INSERT INTO warehouses (code, name, location, total_shelves) VALUES
('WH1', '1号库房', '矿区南侧', 8),
('WH2', '2号库房', '矿区北侧', 8),
('WH3', '3号库房', '矿区东侧', 7),
('WH4', '4号库房', '矿区西侧', 7);

-- 插入物资分类
INSERT INTO material_categories (name, code, description) VALUES
('保养耗材', 'MC001', '设备保养耗材'),
('车间生产设备配件', 'MC002', '车间生产设备配件'),
('泵类备件', 'MC003', '泵类备件'),
('生产线耗材', 'MC004', '生产线耗材'),
('工矿工具液压配件', 'MC005', '工矿工具液压配件'),
('劳保用品', 'MC006', '劳保用品'),
('后勤行政物资', 'MC007', '后勤行政物资');

-- 插入角色权限配置
INSERT INTO role_permissions (role, permission, description) VALUES
-- 员工权限
('employee', 'view_inventory', '查看库存'),
('employee', 'view_location', '查看库位位置'),
('employee', 'create_request', '创建个人领料申请'),
-- 班长权限
('team_leader', 'view_inventory', '查看全库存'),
('team_leader', 'view_location', '查看库位位置'),
('team_leader', 'create_batch_request', '创建批量领料申请'),
('team_leader', 'view_team_usage', '查看班组领用统计'),
-- 领导权限
('department_leader', 'view_inventory', '查看库存'),
('department_leader', 'approve_request', '审批领料申请'),
('department_leader', 'reject_request', '驳回领料申请'),
('department_leader', 'view_consumption', '查看部门消耗统计'),
('department_leader', 'view_warning', '查看库存预警'),
-- 库管权限
('warehouse_manager', 'view_inventory', '查看库存'),
('warehouse_manager', 'inbound_order', '创建入库单'),
('warehouse_manager', 'outbound_order', '创建出库单'),
('warehouse_manager', 'inventory_check', '库存盘点'),
('warehouse_manager', 'inventory_transfer', '库存调拨'),
('warehouse_manager', 'material_archive', '物资建档'),
('warehouse_manager', 'location_bind', '库位绑定'),
('warehouse_manager', 'confirm_order', '单据确认'),
-- 财务权限
('finance', 'view_consumption_report', '查看消耗台账'),
('finance', 'view_cost_report', '查看成本报表'),
('finance', 'view_nc_reconciliation', 'NC对账数据查看');

-- ============================================================================
-- 创建存储过程和视图示例
-- ============================================================================

-- 创建视图：当前库存汇总
CREATE VIEW v_current_inventory AS
SELECT 
    m.id,
    m.name material_name,
    mc.name category_name,
    l.code location_code,
    w.code warehouse_code,
    inv.quantity,
    m.unit,
    m.safety_stock,
    (inv.quantity - m.safety_stock) as safe_quantity,
    inv.updated_at
FROM inventory inv
JOIN materials m ON inv.material_id = m.id
JOIN material_categories mc ON m.category_id = mc.id
JOIN locations l ON inv.location_id = l.id
JOIN shelves s ON l.shelf_id = s.id
JOIN warehouses w ON s.warehouse_id = w.id
WHERE m.is_active = TRUE AND l.is_active = TRUE;

-- 创建视图：库存预警
CREATE VIEW v_inventory_warning AS
SELECT 
    m.id,
    m.name material_name,
    m.code material_code,
    mc.name category_name,
    COALESCE(SUM(inv.quantity), 0) as total_quantity,
    m.safety_stock,
    m.warning_threshold,
    COALESCE(SUM(inv.quantity), 0) - m.safety_stock as shortage,
    CASE 
        WHEN COALESCE(SUM(inv.quantity), 0) < m.safety_stock THEN '紧急'
        WHEN COALESCE(SUM(inv.quantity), 0) < m.warning_threshold THEN '预警'
        ELSE '正常'
    END as warning_level
FROM materials m
LEFT JOIN inventory inv ON m.id = inv.material_id
LEFT JOIN locations l ON inv.location_id = l.id
JOIN material_categories mc ON m.category_id = mc.id
WHERE m.is_active = TRUE
GROUP BY m.id, m.name, m.code, mc.name, m.safety_stock, m.warning_threshold;

-- 创建视图：部门消耗统计
CREATE VIEW v_department_consumption AS
SELECT 
    DATE(o.created_at) as consume_date,
    u.department,
    mc.name category_name,
    m.name material_name,
    SUM(o.quantity) as consume_quantity,
    m.unit
FROM outbound_orders o
JOIN materials m ON o.material_id = m.id
JOIN material_categories mc ON m.category_id = mc.id
JOIN requests r ON o.request_id = r.id
JOIN users u ON r.requester_id = u.id
WHERE o.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY DATE(o.created_at), u.department, mc.name, m.name, m.unit;

-- ============================================================================
-- 创建索引优化查询性能
-- ============================================================================
CREATE INDEX idx_inbound_material_created ON inbound_orders(material_id, created_at);
CREATE INDEX idx_outbound_material_created ON outbound_orders(material_id, created_at);
CREATE INDEX idx_request_requester_status ON requests(requester_id, status);
CREATE INDEX idx_check_material_location ON inventory_checks(material_id, location_id);

-- ============================================================================
-- 脚本执行完成
-- ============================================================================
