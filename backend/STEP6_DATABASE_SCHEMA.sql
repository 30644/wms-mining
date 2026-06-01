-- =============================================================================
-- 第六步：库存盘点、预警、流水台账模块 - 数据库建表语句
-- 大红柳滩矿区智能仓储管理系统
-- 创建日期：2026年4月23日
-- =============================================================================

-- 启用外键约束
SET FOREIGN_KEY_CHECKS = 1;

-- =============================================================================
-- 表1：库存盘点主表 (inventory_check_orders)
-- 用于创建和管理盘点任务
-- =============================================================================
DROP TABLE IF EXISTS `inventory_check_orders`;
CREATE TABLE `inventory_check_orders` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '盘点主表ID',
    `check_no` VARCHAR(50) NOT NULL COMMENT '盘点单号，格式：PD+年月日+序号，如PD20260423001',
    `check_type` VARCHAR(30) NOT NULL DEFAULT 'full' COMMENT '盘点类型：full=全盘, partial=抽盘, warehouse=按仓库, category=按分类, material=按物料',
    `warehouse_id` INT COMMENT '按仓库盘点时的库房ID',
    `category_id` INT COMMENT '按分类盘点时的分类ID',
    `material_ids` TEXT COMMENT '按物料盘点时的物料ID列表，JSON格式存储',
    `check_date` DATE NOT NULL COMMENT '盘点日期',
    `status` VARCHAR(30) NOT NULL DEFAULT 'draft' COMMENT '状态：draft=草稿, pending_review=待审核, approved=已审核, completed=已完成, cancelled=已作废',
    `total_items` INT DEFAULT 0 COMMENT '盘点物料项数',
    `expected_total` DECIMAL(12,2) DEFAULT 0.00 COMMENT '账面库存总量',
    `actual_total` DECIMAL(12,2) DEFAULT 0.00 COMMENT '实盘库存总量',
    `profit_total` DECIMAL(12,2) DEFAULT 0.00 COMMENT '盘盈总量',
    `loss_total` DECIMAL(12,2) DEFAULT 0.00 COMMENT '盘亏总量',
    `creator_id` INT NOT NULL COMMENT '创建人ID（库管）',
    `reviewer_id` INT COMMENT '审核人ID（管理员）',
    `reviewed_at` DATETIME COMMENT '审核时间',
    `review_comment` TEXT COMMENT '审核意见',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_check_no` (`check_no`),
    KEY `idx_status` (`status`),
    KEY `idx_check_date` (`check_date`),
    KEY `idx_creator_id` (`creator_id`),
    KEY `idx_warehouse_id` (`warehouse_id`),
    KEY `idx_category_id` (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存盘点主表';

-- =============================================================================
-- 表2：库存盘点明细表 (inventory_check_items)
-- 存储每个物料的盘点详情
-- =============================================================================
DROP TABLE IF EXISTS `inventory_check_items`;
CREATE TABLE `inventory_check_items` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '盘点明细ID',
    `check_order_id` INT NOT NULL COMMENT '盘点主表ID',
    `material_id` INT NOT NULL COMMENT '物料ID',
    `location_id` INT NOT NULL COMMENT '库位ID',
    `expected_quantity` DECIMAL(12,2) NOT NULL DEFAULT 0.00 COMMENT '账面库存数量（系统当前库存）',
    `actual_quantity` DECIMAL(12,2) DEFAULT 0.00 COMMENT '实盘数量（人工录入）',
    `difference` DECIMAL(12,2) DEFAULT 0.00 COMMENT '差异数量（实盘-账面，正数为盘盈，负数为盘亏）',
    `difference_reason` VARCHAR(200) COMMENT '差异原因备注',
    `status` VARCHAR(30) NOT NULL DEFAULT 'pending' COMMENT '状态：pending=待盘点, recorded=已录入, reviewed=已审核, adjusted=已调整',
    `adjusted_quantity` DECIMAL(12,2) COMMENT '调整后数量（审核通过后的最终数量）',
    `adjusted_at` DATETIME COMMENT '调整时间',
    `adjusted_by` INT COMMENT '调整人ID',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    KEY `idx_check_order_id` (`check_order_id`),
    KEY `idx_material_id` (`material_id`),
    KEY `idx_location_id` (`location_id`),
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_check_items_order` FOREIGN KEY (`check_order_id`) REFERENCES `inventory_check_orders` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_check_items_material` FOREIGN KEY (`material_id`) REFERENCES `materials` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_check_items_location` FOREIGN KEY (`location_id`) REFERENCES `locations` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存盘点明细表';

-- =============================================================================
-- 表3：库存预警配置表 (inventory_alert_configs)
-- 为每个物料配置库存上下限预警
-- =============================================================================
DROP TABLE IF EXISTS `inventory_alert_configs`;
CREATE TABLE `inventory_alert_configs` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '预警配置ID',
    `material_id` INT NOT NULL COMMENT '物料ID',
    `warehouse_id` INT COMMENT '仓库ID（为空表示全局配置）',
    `min_quantity` DECIMAL(12,2) NOT NULL DEFAULT 0.00 COMMENT '库存下限，安全库存阈值',
    `max_quantity` DECIMAL(12,2) DEFAULT 999999.99 COMMENT '库存上限，积压预警阈值',
    `is_enabled` TINYINT(1) DEFAULT 1 COMMENT '是否启用预警',
    `alert_level` VARCHAR(20) DEFAULT 'warning' COMMENT '预警级别：info=提示, warning=警告, critical=紧急',
    `creator_id` INT COMMENT '创建人ID',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_material_warehouse` (`material_id`, `warehouse_id`),
    KEY `idx_material_id` (`material_id`),
    KEY `idx_warehouse_id` (`warehouse_id`),
    KEY `idx_is_enabled` (`is_enabled`),
    CONSTRAINT `fk_alert_config_material` FOREIGN KEY (`material_id`) REFERENCES `materials` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_alert_config_warehouse` FOREIGN KEY (`warehouse_id`) REFERENCES `warehouses` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存预警配置表';

-- =============================================================================
-- 表4：库存预警记录表 (inventory_alerts)
-- 存储库存预警触发记录
-- =============================================================================
DROP TABLE IF EXISTS `inventory_alerts`;
CREATE TABLE `inventory_alerts` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '预警记录ID',
    `alert_no` VARCHAR(50) NOT NULL COMMENT '预警单号，格式：YJ+年月日+序号',
    `material_id` INT NOT NULL COMMENT '物料ID',
    `warehouse_id` INT COMMENT '仓库ID',
    `current_quantity` DECIMAL(12,2) NOT NULL COMMENT '当前库存数量',
    `threshold_value` DECIMAL(12,2) NOT NULL COMMENT '触发阈值',
    `alert_type` VARCHAR(30) NOT NULL COMMENT '预警类型：low_stock=低库存, overstock=积压预警',
    `alert_level` VARCHAR(20) DEFAULT 'warning' COMMENT '预警级别',
    `status` VARCHAR(30) NOT NULL DEFAULT 'pending' COMMENT '状态：pending=待处理, processing=处理中, resolved=已解决, ignored=已忽略',
    `resolve_comment` TEXT COMMENT '处理备注',
    `resolved_by` INT COMMENT '处理人ID',
    `resolved_at` DATETIME COMMENT '处理时间',
    `creator_id` INT COMMENT '创建人ID（系统自动创建）',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_alert_no` (`alert_no`),
    KEY `idx_material_id` (`material_id`),
    KEY `idx_warehouse_id` (`warehouse_id`),
    KEY `idx_alert_type` (`alert_type`),
    KEY `idx_status` (`status`),
    KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存预警记录表';

-- =============================================================================
-- 表5：库存综合流水台账 (inventory_ledger)
-- 整合所有库存变动记录
-- =============================================================================
DROP TABLE IF EXISTS `inventory_ledger`;
CREATE TABLE `inventory_ledger` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '流水ID',
    `ledger_no` VARCHAR(50) NOT NULL COMMENT '流水单号，格式：LZ+年月日+序号',
    `material_id` INT NOT NULL COMMENT '物料ID',
    `location_id` INT NOT NULL COMMENT '库位ID',
    `warehouse_id` INT NOT NULL COMMENT '仓库ID',
    `business_type` VARCHAR(30) NOT NULL COMMENT '业务类型：procurement_in=采购入库, transfer_in=调拨入库, return_in=退库入库, inventory_gain=盘盈入库, requisition_out=领料出库, maintenance_out=维修出库, transfer_out=调拨出库, inventory_loss=盘亏出库, return_back=退库',
    `business_id` INT NOT NULL COMMENT '业务单据ID',
    `business_no` VARCHAR(50) NOT NULL COMMENT '业务单据编号',
    `change_quantity` DECIMAL(12,2) NOT NULL COMMENT '变动数量（正数为入库，负数为出库）',
    `before_quantity` DECIMAL(12,2) NOT NULL COMMENT '变动前库存',
    `after_quantity` DECIMAL(12,2) NOT NULL COMMENT '变动后库存',
    `unit` VARCHAR(20) NOT NULL COMMENT '单位',
    `operator_id` INT NOT NULL COMMENT '操作人ID',
    `operator_name` VARCHAR(50) COMMENT '操作人姓名',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_ledger_no` (`ledger_no`),
    KEY `idx_material_id` (`material_id`),
    KEY `idx_location_id` (`location_id`),
    KEY `idx_warehouse_id` (`warehouse_id`),
    KEY `idx_business_type` (`business_type`),
    KEY `idx_business_no` (`business_no`),
    KEY `idx_operator_id` (`operator_id`),
    KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存综合流水台账';

-- =============================================================================
-- 表6：库存快照表 (inventory_snapshots)
-- 用于定期保存库存快照，支持历史追溯
-- =============================================================================
DROP TABLE IF EXISTS `inventory_snapshots`;
CREATE TABLE `inventory_snapshots` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '快照ID',
    `snapshot_no` VARCHAR(50) NOT NULL COMMENT '快照单号',
    `material_id` INT NOT NULL COMMENT '物料ID',
    `location_id` INT NOT NULL COMMENT '库位ID',
    `warehouse_id` INT NOT NULL COMMENT '仓库ID',
    `quantity` DECIMAL(12,2) NOT NULL COMMENT '库存数量',
    `snapshot_date` DATE NOT NULL COMMENT '快照日期',
    `remark` TEXT COMMENT '备注',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_snapshot_no_material_location` (`snapshot_no`, `material_id`, `location_id`),
    KEY `idx_material_id` (`material_id`),
    KEY `idx_warehouse_id` (`warehouse_id`),
    KEY `idx_snapshot_date` (`snapshot_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存快照表';

-- =============================================================================
-- 为现有表添加盘点相关字段（如果不存在）
-- =============================================================================
-- 为 materials 表添加库存上下限字段（如果尚未存在）
-- ALTER TABLE `materials` ADD COLUMN IF NOT EXISTS `safety_stock` DECIMAL(12,2) DEFAULT 0.00 COMMENT '安全库存下限' AFTER `warning_threshold`;
-- ALTER TABLE `materials` ADD COLUMN IF NOT EXISTS `max_stock` DECIMAL(12,2) DEFAULT 999999.99 COMMENT '库存上限' AFTER `safety_stock`;

-- =============================================================================
-- 创建索引优化查询性能
-- =============================================================================
-- 库存流水台账复合索引
CREATE INDEX IF NOT EXISTS `idx_ledger_material_date` ON `inventory_ledger` (`material_id`, `created_at`);
CREATE INDEX IF NOT EXISTS `idx_ledger_warehouse_date` ON `inventory_ledger` (`warehouse_id`, `created_at`);
CREATE INDEX IF NOT EXISTS `idx_ledger_type_date` ON `inventory_ledger` (`business_type`, `created_at`);

-- 盘点单复合索引
CREATE INDEX IF NOT EXISTS `idx_check_order_status_date` ON `inventory_check_orders` (`status`, `check_date`);

-- =============================================================================
-- 初始化预警配置数据（从物料表同步现有配置）
-- =============================================================================
-- INSERT INTO `inventory_alert_configs` (`material_id`, `min_quantity`, `max_quantity`, `is_enabled`, `alert_level`)
-- SELECT `id`, COALESCE(`safety_stock`, 0), COALESCE(`max_stock`, 999999.99), 1, 'warning'
-- FROM `materials` WHERE `is_active` = 1;

-- =============================================================================
-- 权限配置初始化（如果需要）
-- =============================================================================
-- INSERT INTO `role_permissions` (`role`, `permission`, `description`) VALUES
-- ('warehouse_manager', 'inventory_check:create', '创建盘点单'),
-- ('warehouse_manager', 'inventory_check:input', '录入盘点数据'),
-- ('warehouse_manager', 'inventory_check:view_own', '查看自身仓库盘点数据'),
-- ('super_admin', 'inventory_check:review', '审核盘点单'),
-- ('super_admin', 'inventory_check:adjust', '执行库存调整'),
-- ('super_admin', 'inventory_check:view_all', '查看所有盘点数据'),
-- ('warehouse_manager', 'inventory_alert:view', '查看库存预警'),
-- ('warehouse_manager', 'inventory_alert:resolve', '处理库存预警'),
-- ('employee', 'inventory_alert:view', '查看库存预警'),
-- ('super_admin', 'inventory_alert:config', '配置预警阈值'),
-- ('warehouse_manager', 'inventory_ledger:view', '查看库存流水'),
-- ('employee', 'inventory_ledger:view', '查看库存流水'),
-- ('team_leader', 'inventory_ledger:view', '查看库存流水'),
-- ('super_admin', 'inventory_ledger:view_all', '查看所有流水');

-- =============================================================================
-- 完成
-- =============================================================================
SELECT '第六步库存盘点、预警、流水台账模块建表语句执行完成' AS result;