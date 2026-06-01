#!/usr/bin/env python3
"""
清理测试数据脚本
"""

import requests

base_url = 'http://localhost:8000'

# 登录
login_data = {'username': 'admin', 'password': 'adm123'}
response = requests.post(f'{base_url}/api/auth/login', json=login_data)
token = response.json()['data']['access_token']
headers = {'Authorization': f'Bearer {token}'}

# 获取物资列表，找到测试物资
resp = requests.get(f'{base_url}/api/materials', headers=headers)
materials = resp.json()['data']['items']

# 删除所有TEST-API开头的物资
for material in materials:
    if 'TEST-API' in material.get('code', ''):
        material_id = material['id']
        delete_url = f'{base_url}/api/materials/{material_id}'
        resp = requests.delete(delete_url, headers=headers)
        if resp.status_code == 200:
            print(f"✓ 删除测试物资: {material['name']} (ID: {material_id})")
        else:
            print(f"✗ 删除失败: {resp.status_code}")

print("清理完成")
