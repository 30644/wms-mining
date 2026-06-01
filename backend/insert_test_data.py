#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
矿山环境测试数据插入脚本
为大红柳滩矿区智能仓储管理系统添加符合矿山环境的测试数据
"""

import sqlite3
from sqlite3 import Error
from datetime import datetime, timedelta
import random
import os

class TestDataInserter:
    def __init__(self, db_path='warehouse.db'):
        """初始化数据库连接"""
        app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(app_dir, "backend", db_path)  # 明确指向backend目录
        print(f"Test data script using DB path: {self.db_path}")
        self.connection = None
        self.cursor = None

    def connect(self):
        """连接到SQLite数据库"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            print("✓ 数据库连接成功")
        except Error as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
        return True

    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.cursor.close()
            self.connection.close()
            print("✓ 数据库连接已关闭")

    def insert_users(self):
        """插入用户测试数据"""
        print("正在插入用户数据...")

        # 密码哈希值（对应密码：123456）
        hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPjlpKJCp0b2"

        users_data = [
            # 员工
            ('li_ming', hashed_password, '李明', '掘进一队', 'employee', 'li.ming@mine.com', '13800138001'),
            ('wang_wei', hashed_password, '王伟', '掘进二队', 'employee', 'wang.wei@mine.com', '13800138002'),
            ('zhang_san', hashed_password, '张三', '掘进三队', 'employee', 'zhang.san@mine.com', '13800138003'),
            ('li_si', hashed_password, '李四', '掘进四队', 'employee', 'li.si@mine.com', '13800138004'),

            # 班长
            ('chen_banzhang', hashed_password, '陈班长', '掘进一队', 'team_leader', 'chen.bz@mine.com', '13800138005'),
            ('wang_banzhang', hashed_password, '王班长', '掘进二队', 'team_leader', 'wang.bz@mine.com', '13800138006'),

            # 领导
            ('liu_leader', hashed_password, '刘领导', '生产技术部', 'department_leader', 'liu.leader@mine.com', '13800138007'),
            ('sun_leader', hashed_password, '孙领导', '安全管理部', 'department_leader', 'sun.leader@mine.com', '13800138008'),

            # 库管
            ('zhao_kuguan', hashed_password, '赵库管', '仓储管理部', 'warehouse_manager', 'zhao.kg@mine.com', '13800138009'),
            ('qian_kuguan', hashed_password, '钱库管', '仓储管理部', 'warehouse_manager', 'qian.kg@mine.com', '13800138010'),

            # 财务
            ('zhou_caiwu', hashed_password, '周财务', '财务部', 'finance', 'zhou.cw@mine.com', '13800138011'),
        ]

        try:
            self.cursor.executemany("""
                INSERT INTO users (username, hashed_password, real_name, department, role, email, phone)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, users_data)
            self.connection.commit()
            print(f"✓ 成功插入 {len(users_data)} 个用户")
        except Error as e:
            print(f"✗ 插入用户失败: {e}")

    def insert_materials(self):
        """插入物资测试数据"""
        print("正在插入物资数据...")

        materials_data = [
            # 保养耗材
            (1, '齿轮油', 'YL001', '矿用齿轮油', 'L-HM 320', '桶', '矿山设备齿轮润滑油', 50.00, 20.00, 7, 100.00),
            (1, '液压油', 'YL002', '矿用液压油', 'ISO VG 46', '桶', '矿山液压系统用油', 30.00, 15.00, 5, 80.00),
            (1, '润滑脂', 'YL003', '矿用润滑脂', 'NLGI 2', '桶', '矿山轴承润滑脂', 40.00, 10.00, 3, 60.00),

            # 车间生产设备配件
            (2, '掘进机滚刀', 'PJ001', '煤掘进机滚刀', 'Φ200×800', '个', '煤掘进机截割滚刀', 5.00, 2.00, 15, 10.00),
            (2, '输送带', 'PJ002', '矿用输送带', '800mm×100m', '卷', '煤矿皮带输送机带', 3.00, 1.00, 20, 5.00),
            (2, '减速电机', 'PJ003', '矿用减速电机', 'YVF2-132S-4', '台', '矿山设备配套电机', 2.00, 1.00, 25, 3.00),

            # 泵类备件
            (3, '离心泵叶轮', 'BJ001', '矿用离心泵叶轮', '150mm', '个', '矿井排水泵叶轮', 8.00, 3.00, 10, 15.00),
            (3, '柱塞泵', 'BJ002', '高压柱塞泵', '3D-S-100', '台', '矿山高压注浆泵', 4.00, 2.00, 30, 6.00),
            (3, '真空泵', 'BJ003', '矿用真空泵', '2BV6-110', '台', '矿山真空排水泵', 6.00, 2.00, 14, 8.00),

            # 生产线耗材
            (4, '钻头', 'HC001', '矿用钻头', 'Φ42×300', '个', '煤矿钻孔钻头', 100.00, 20.00, 5, 200.00),
            (4, '锚杆', 'HC002', '矿用锚杆', 'Φ20×2000', '根', '煤矿巷道支护锚杆', 500.00, 100.00, 3, 1000.00),
            (4, '喷浆料', 'HC003', '矿用喷浆料', '25kg/袋', '袋', '巷道喷浆材料', 200.00, 50.00, 2, 400.00),

            # 工矿工具液压配件
            (5, '液压缸', 'YQ001', '矿用液压缸', 'Φ100×500', '个', '掘进机液压缸', 12.00, 4.00, 12, 20.00),
            (5, '液压阀', 'YQ002', '电磁换向阀', '4WE6D62/EG24N9K4', '个', '矿山液压控制阀', 15.00, 5.00, 8, 25.00),
            (5, '高压管', 'YQ003', '矿用高压胶管', 'Φ19×2000', '根', '矿山高压输液管', 30.00, 10.00, 4, 50.00),

            # 劳保用品
            (6, '矿工帽', 'LB001', '矿用安全帽', 'KP90-2', '顶', '煤矿工人安全帽', 200.00, 50.00, 1, 300.00),
            (6, '防尘口罩', 'LB002', '矿用防尘口罩', 'KN95', '个', '煤矿防尘呼吸器', 150.00, 30.00, 1, 200.00),
            (6, '工作服', 'LB003', '矿用工作服', 'M码', '套', '煤矿工人工作服', 100.00, 20.00, 2, 150.00),

            # 后勤行政物资
            (7, '打印纸', 'HW001', 'A4打印纸', '70g', '包', '办公室打印用纸', 50.00, 10.00, 1, 100.00),
            (7, '办公椅', 'HW002', '办公转椅', '标准型', '把', '办公室座椅', 20.00, 5.00, 7, 30.00),
            (7, '电脑', 'HW003', '办公电脑', '联想台式机', '台', '办公室电脑', 10.00, 2.00, 14, 15.00),
        ]

        try:
            self.cursor.executemany("""
                INSERT INTO materials (category_id, name, code, specification, model, unit, description,
                                      safety_stock, warning_threshold, lead_time_days, max_per_request)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, materials_data)
            self.connection.commit()
            print(f"✓ 成功插入 {len(materials_data)} 个物资")
        except Error as e:
            print(f"✗ 插入物资失败: {e}")

    def insert_inventory(self):
        """插入库存测试数据"""
        print("正在插入库存数据...")

        # 获取一些库位ID
        self.cursor.execute("SELECT id FROM locations LIMIT 50")
        location_ids = [row[0] for row in self.cursor.fetchall()]

        # 获取物资ID
        self.cursor.execute("SELECT id FROM materials")
        material_ids = [row[0] for row in self.cursor.fetchall()]

        inventory_data = []
        for i in range(min(100, len(material_ids) * len(location_ids) // 10)):  # 限制数量
            material_id = random.choice(material_ids)
            location_id = random.choice(location_ids)
            quantity = round(random.uniform(1, 100), 2)
            inventory_data.append((material_id, location_id, quantity))

        try:
            self.cursor.executemany("""
                INSERT OR REPLACE INTO inventory (material_id, location_id, quantity)
                VALUES (?, ?, ?)
            """, inventory_data)
            self.connection.commit()
            print(f"✓ 成功插入 {len(inventory_data)} 条库存记录")
        except Error as e:
            print(f"✗ 插入库存失败: {e}")

    def insert_requests(self):
        """插入领料申请测试数据"""
        print("正在插入领料申请数据...")

        # 获取用户ID（员工）
        self.cursor.execute("SELECT id FROM users WHERE role = 'employee' LIMIT 4")
        employee_ids = [row[0] for row in self.cursor.fetchall()]

        # 获取物资ID
        self.cursor.execute("SELECT id FROM materials LIMIT 10")
        material_ids = [row[0] for row in self.cursor.fetchall()]

        # 获取领导ID
        self.cursor.execute("SELECT id FROM users WHERE role = 'department_leader' LIMIT 2")
        leader_ids = [row[0] for row in self.cursor.fetchall()]

        requests_data = []
        statuses = ['pending', 'approved', 'rejected', 'completed']
        reasons = ['设备保养', '生产使用', '应急更换', '定期更换']

        for i in range(20):
            request_no = f"LQ2026{random.randint(4,5):02d}{random.randint(1,30):02d}{i+1:03d}"
            requester_id = random.choice(employee_ids)
            material_id = random.choice(material_ids)
            quantity = round(random.uniform(1, 50), 2)
            reason = random.choice(reasons)
            status = random.choice(statuses)
            approver_id = random.choice(leader_ids) if status != 'pending' else None
            approved_at = datetime.now() - timedelta(days=random.randint(1, 30)) if approver_id else None

            requests_data.append((
                request_no, requester_id, material_id, quantity, reason, status,
                approver_id, approved_at
            ))

        try:
            self.cursor.executemany("""
                INSERT INTO requests (request_no, requester_id, material_id, quantity, reason, status,
                                    approver_id, approved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, requests_data)
            self.connection.commit()
            print(f"✓ 成功插入 {len(requests_data)} 条领料申请")
        except Error as e:
            print(f"✗ 插入领料申请失败: {e}")

    def insert_inbound_orders(self):
        """插入入库单测试数据"""
        print("正在插入入库单数据...")

        # 获取库管ID
        self.cursor.execute("SELECT id FROM users WHERE role = 'warehouse_manager'")
        manager_ids = [row[0] for row in self.cursor.fetchall()]

        # 获取物资ID和库位ID
        self.cursor.execute("SELECT id FROM materials LIMIT 15")
        material_ids = [row[0] for row in self.cursor.fetchall()]

        self.cursor.execute("SELECT id FROM locations LIMIT 30")
        location_ids = [row[0] for row in self.cursor.fetchall()]

        suppliers = ['中国矿业集团', '矿山设备有限公司', '煤炭机械厂', '安全设备供应商', '润滑油公司']

        inbound_data = []
        for i in range(30):
            inbound_no = f"RK2026{random.randint(4,5):02d}{random.randint(1,30):02d}{i+1:03d}"
            material_id = random.choice(material_ids)
            location_id = random.choice(location_ids)
            quantity = round(random.uniform(10, 200), 2)
            supplier = random.choice(suppliers)
            warehouse_manager_id = random.choice(manager_ids)

            inbound_data.append((
                inbound_no, material_id, location_id, quantity, supplier, warehouse_manager_id
            ))

        try:
            self.cursor.executemany("""
                INSERT INTO inbound_orders (inbound_no, material_id, location_id, quantity,
                                          supplier, warehouse_manager_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, inbound_data)
            self.connection.commit()
            print(f"✓ 成功插入 {len(inbound_data)} 条入库单")
        except Error as e:
            print(f"✗ 插入入库单失败: {e}")

    def run_all_inserts(self):
        """运行所有插入操作"""
        if not self.connect():
            return

        try:
            self.insert_users()
            self.insert_materials()
            self.insert_inventory()
            self.insert_requests()
            self.insert_inbound_orders()
            print("✓ 所有测试数据插入完成！")
        except Exception as e:
            print(f"✗ 数据插入过程中发生错误: {e}")
        finally:
            self.disconnect()

if __name__ == "__main__":
    inserter = TestDataInserter()
    inserter.run_all_inserts()