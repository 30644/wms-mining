#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
库房货架和库位自动生成脚本
生成4个库房下的30个货架和所有库位数据
"""

import mysql.connector
from mysql.connector import Error
from typing import List, Tuple

class WarehouseInitializer:
    def __init__(self, host='localhost', user='warehouse', password='warehouse_password_2026', database='warehouse_db'):
        """初始化数据库连接"""
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """连接到MySQL数据库"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.connection.cursor()
            print("✓ 数据库连接成功")
        except Error as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
        return True
    
    def disconnect(self):
        """断开数据库连接"""
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()
            print("✓ 数据库连接已关闭")
    
    def generate_shelves(self) -> List[Tuple]:
        """
        生成30个货架的数据
        分配规则：WH1(8个)、WH2(8个)、WH3(7个)、WH4(7个)
        编码规则：A01-H08、A01-H08、A01-G07、A01-G07
        """
        shelves = []
        warehouse_shelves = {
            'WH1': 8,
            'WH2': 8,
            'WH3': 7,
            'WH4': 7
        }
        
        shelf_prefixes = {
            'WH1': 'A',
            'WH2': 'B',
            'WH3': 'C',
            'WH4': 'D'
        }
        
        for warehouse_code in ['WH1', 'WH2', 'WH3', 'WH4']:
            count = warehouse_shelves[warehouse_code]
            prefix = shelf_prefixes[warehouse_code]
            
            # 获取库房ID
            self.cursor.execute("SELECT id FROM warehouses WHERE code = %s", (warehouse_code,))
            result = self.cursor.fetchone()
            if not result:
                print(f"✗ 库房 {warehouse_code} 不存在")
                continue
            
            warehouse_id = result[0]
            
            # 生成该库房的货架编码
            for i in range(1, count + 1):
                shelf_code = f"{prefix}{i:02d}"
                shelf_data = (warehouse_id, shelf_code, f"{warehouse_code}的货架{shelf_code}", 3, 2)
                shelves.append(shelf_data)
        
        return shelves
    
    def generate_locations(self) -> List[Tuple]:
        """
        生成库位数据
        规则：3层、每层2个位置（L左、R右）
        编码规则：WH1-A01-1-L、WH1-A01-1-R、WH1-A01-2-L、...
        """
        locations = []
        
        # 获取所有货架信息
        self.cursor.execute("""
            SELECT s.id, w.id, w.code, s.code 
            FROM shelves s 
            JOIN warehouses w ON s.warehouse_id = w.id 
            ORDER BY w.code, s.code
        """)
        
        shelves = self.cursor.fetchall()
        
        for shelf_id, warehouse_id, warehouse_code, shelf_code in shelves:
            # 每个货架3层、每层2个位置
            for level in range(1, 4):  # 1-3层
                for position in ['L', 'R']:  # 左右位
                    location_code = f"{warehouse_code}-{shelf_code}-{level}-{position}"
                    location_data = (shelf_id, warehouse_id, location_code, level, position, 100.00, True)
                    locations.append(location_data)
        
        return locations
    
    def insert_shelves(self, shelves: List[Tuple]) -> bool:
        """批量插入货架数据"""
        try:
            sql = """
            INSERT INTO shelves (warehouse_id, code, description, levels, positions_per_level)
            VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.executemany(sql, shelves)
            self.connection.commit()
            print(f"✓ 成功插入 {len(shelves)} 条货架数据")
            return True
        except Error as e:
            print(f"✗ 插入货架数据失败: {e}")
            self.connection.rollback()
            return False
    
    def insert_locations(self, locations: List[Tuple]) -> bool:
        """批量插入库位数据"""
        try:
            sql = """
            INSERT INTO locations (shelf_id, warehouse_id, code, level, position, capacity, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.executemany(sql, locations)
            self.connection.commit()
            print(f"✓ 成功插入 {len(locations)} 条库位数据")
            return True
        except Error as e:
            print(f"✗ 插入库位数据失败: {e}")
            self.connection.rollback()
            return False
    
    def verify_data(self) -> bool:
        """验证生成的数据"""
        print("\n========== 数据验证 ==========")
        
        # 验证库房
        self.cursor.execute("SELECT COUNT(*) FROM warehouses")
        warehouse_count = self.cursor.fetchone()[0]
        print(f"库房数量: {warehouse_count} (预期: 4)")
        
        # 验证货架
        self.cursor.execute("SELECT COUNT(*) FROM shelves")
        shelf_count = self.cursor.fetchone()[0]
        print(f"货架数量: {shelf_count} (预期: 30)")
        
        # 验证库位
        self.cursor.execute("SELECT COUNT(*) FROM locations")
        location_count = self.cursor.fetchone()[0]
        expected_locations = 30 * 3 * 2  # 30个货架 × 3层 × 2位 = 180
        print(f"库位数量: {location_count} (预期: {expected_locations})")
        
        # 显示库房货架分布
        print("\n库房货架分布:")
        self.cursor.execute("""
            SELECT w.code, COUNT(s.id) as shelf_count, COUNT(l.id) as location_count
            FROM warehouses w
            LEFT JOIN shelves s ON w.id = s.warehouse_id
            LEFT JOIN locations l ON s.id = l.shelf_id
            GROUP BY w.id, w.code
            ORDER BY w.code
        """)
        
        for warehouse_code, shelf_count, location_count in self.cursor.fetchall():
            print(f"  {warehouse_code}: {shelf_count}个货架, {location_count}个库位")
        
        return warehouse_count == 4 and shelf_count == 30 and location_count == expected_locations
    
    def run(self):
        """执行初始化流程"""
        print("========== 库房货架库位初始化 ==========\n")
        
        # 连接数据库
        if not self.connect():
            return False
        
        try:
            # 生成货架数据
            print("正在生成货架数据...")
            shelves = self.generate_shelves()
            print(f"  生成 {len(shelves)} 条货架数据")
            
            # 插入货架数据
            if not self.insert_shelves(shelves):
                return False
            
            # 生成库位数据
            print("\n正在生成库位数据...")
            locations = self.generate_locations()
            print(f"  生成 {len(locations)} 条库位数据")
            
            # 插入库位数据
            if not self.insert_locations(locations):
                return False
            
            # 验证数据
            print("\n")
            if self.verify_data():
                print("\n✓ 初始化完成！所有数据已成功导入")
                return True
            else:
                print("\n✗ 初始化完成，但数据验证失败")
                return False
        
        finally:
            self.disconnect()


def main():
    """主函数"""
    initializer = WarehouseInitializer()
    initializer.run()


if __name__ == "__main__":
    main()
