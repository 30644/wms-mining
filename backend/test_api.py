#!/usr/bin/env python3
"""
API功能测试脚本
测试所有主要功能模块
"""

import requests
import json
import sys

def test_api():
    """测试API功能"""
    base_url = 'http://localhost:8000'
    login_url = f'{base_url}/api/auth/login'

    print("="*60)
    print("开始测试仓库管理系统API功能")
    print("="*60)

    try:
        # 1. 登录获取token
        print("\n[1/8] 测试登录功能...")
        login_data = {'username': 'admin', 'password': 'adm123'}

        response = requests.post(login_url, json=login_data)
        if response.status_code == 200:
            data = response.json()
            token = data['data']['access_token']
            print(f"✓ 管理员登录成功，获取到访问令牌")
            headers = {'Authorization': f'Bearer {token}'}
        else:
            print(f"✗ 登录失败: {response.status_code} - {response.text}")
            return

        # 2. 测试物资列表
        print("\n[2/8] 测试物资列表API...")
        materials_url = f'{base_url}/api/materials'
        resp = requests.get(materials_url, headers=headers)
        if resp.status_code == 200:
            materials = resp.json()['data']['items']
            print(f"✓ 获取到 {len(materials)} 个物资")
            if materials:
                material = materials[0]
                print(f"  示例物资: {material['name']} (ID: {material['id']}, 编码: {material.get('code', 'N/A')})")
                # 检查是否有lead_time_days字段
                if 'lead_time_days' in material:
                    print(f"  ✓ lead_time_days字段存在: {material['lead_time_days']}")
                else:
                    print("  ✗ lead_time_days字段缺失")
        else:
            print(f"✗ 物资列表API失败: {resp.status_code}")

        # 3. 测试用户列表
        print("\n[3/8] 测试用户列表API...")
        users_url = f'{base_url}/api/users'
        resp = requests.get(users_url, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            # 用户列表API返回的是直接的对象，不是{'data': {...}}格式
            users = data.get('items', [])
            print(f"✓ 获取到 {len(users)} 个用户")
            for user in users[:3]:  # 显示前3个
                print(f"  - {user['username']} ({user['role']}) - {user['real_name']}")
        else:
            print(f"✗ 用户列表API失败: {resp.status_code}")

        # 4. 测试库存列表API
        print("\n[4/8] 测试库存列表API...")
        inventory_url = f'{base_url}/api/inventory/inventory'
        resp = requests.get(inventory_url, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            inventory = data.get('items', data.get('inventory', []))
            print(f"✓ 获取到 {len(inventory)} 条库存记录")
            if inventory and isinstance(inventory, list) and len(inventory) > 0:
                inv = inventory[0]
                print(f"  示例库存: 物资ID {inv.get('material_id', 'N/A')}")
        else:
            print(f"✗ 库存列表API失败: {resp.status_code}")

        # 5. 测试创建物资 (包含lead_time_days)
        print("\n[5/8] 测试创建物资API (包含lead_time_days)...")
        import time
        create_material_url = f'{base_url}/api/materials'
        test_code = f'TEST-API-{int(time.time())}'
        test_name = f'测试物资-{int(time.time())}'
        new_material = {
            'category_id': 1,
            'name': test_name,
            'code': test_code,
            'unit': '件',
            'safety_stock': 10.0,
            'warning_threshold': 5.0,
            'lead_time_days': 7,
            'description': '通过API创建的测试物资'
        }
        resp = requests.post(create_material_url, json=new_material, headers=headers)
        if resp.status_code == 201:
            created = resp.json()['data']
            print(f"✓ 物资创建成功: {created['name']} (ID: {created['id']}, lead_time_days: {created['lead_time_days']})")
            test_material_id = created['id']
        else:
            print(f"✗ 创建物资失败: {resp.status_code} - {resp.text}")
            test_material_id = None

        # 6. 测试更新物资 (测试lead_time_days更新)
        if test_material_id:
            print("\n[6/8] 测试更新物资API...")
            update_url = f'{base_url}/api/materials/{test_material_id}'
            update_data = {
                'lead_time_days': 14,
                'description': '更新后的测试物资描述'
            }
            resp = requests.put(update_url, json=update_data, headers=headers)
            if resp.status_code == 200:
                updated = resp.json()['data']
                print(f"✓ 物资更新成功: lead_time_days 从 7 更新为 {updated['lead_time_days']}")
            else:
                print(f"✗ 更新物资失败: {resp.status_code} - {resp.text}")

        # 7. 测试角色别名功能
        print("\n[7/8] 测试角色别名功能...")
        # 使用viewer角色登录 (应该有team_leader权限)
        viewer_login = requests.post(login_url, json={'username': 'viewer', 'password': 'view123'})
        if viewer_login.status_code == 200:
            viewer_token = viewer_login.json()['data']['access_token']
            viewer_headers = {'Authorization': f'Bearer {viewer_token}'}

            # viewer应该能查看物资列表 (因为viewer映射到team_leader)
            resp = requests.get(materials_url, headers=viewer_headers)
            if resp.status_code == 200:
                print("✓ viewer角色可以查看物资列表 (角色别名工作正常: viewer -> team_leader)")
            else:
                print(f"✗ viewer角色权限检查失败: {resp.status_code}")

            # 测试approver角色
            approver_login = requests.post(login_url, json={'username': 'approver', 'password': 'app123'})
            if approver_login.status_code == 200:
                approver_token = approver_login.json()['data']['access_token']
                approver_headers = {'Authorization': f'Bearer {approver_token}'}

                resp = requests.get(materials_url, headers=approver_headers)
                if resp.status_code == 200:
                    print("✓ approver角色可以查看物资列表 (角色别名工作正常: approver -> department_leader)")
                else:
                    print(f"✗ approver角色权限检查失败: {resp.status_code}")
            else:
                print("✗ approver用户登录失败")
        else:
            print("✗ viewer用户登录失败")

        # 8. 测试仓库和库位
        print("\n[8/8] 测试仓库和库位API...")
        warehouses_url = f'{base_url}/api/warehouse/warehouses'
        resp = requests.get(warehouses_url, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            warehouses = data.get('data', {}).get('items', [])
            print(f"✓ 获取到 {len(warehouses)} 个仓库")
            for wh in warehouses[:2]:
                print(f"  - {wh['name']} ({wh['code']}) - {wh['total_shelves']} 个货架")
        else:
            print(f"✗ 仓库列表API失败: {resp.status_code}")

        print("\n" + "="*60)
        print("🎉 API功能测试完成!")
        print("="*60)

    except Exception as e:
        print(f"\n❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api()