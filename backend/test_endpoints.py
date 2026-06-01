#!/usr/bin/env python3
"""
测试API端点
"""

import requests

base_url = 'http://localhost:8000'

# 登录
login_data = {'username': 'admin', 'password': 'adm123'}
response = requests.post(f'{base_url}/api/auth/login', json=login_data)
token = response.json()['data']['access_token']
headers = {'Authorization': f'Bearer {token}'}

# 测试其他inventory相关的端点
test_endpoints = [
    '/api/inventory/inventory',
    '/api/inventory/materials',
    '/api/warehouse',
    '/api/warehouse/list',
    '/api/inventory',
    '/api/inventories'
]

print("测试API端点:")
for endpoint in test_endpoints:
    try:
        resp = requests.get(f'{base_url}{endpoint}', headers=headers, timeout=2)
        print(f'{endpoint}: {resp.status_code}')
        if resp.status_code == 200:
            try:
                data = resp.json()
                if isinstance(data, dict) and 'items' in data:
                    print(f'  items count: {len(data["items"])}')
                elif isinstance(data, list):
                    print(f'  list items count: {len(data)}')
                else:
                    print(f'  response type: {type(data).__name__}')
            except:
                pass
    except Exception as e:
        print(f'{endpoint}: 连接失败 - {str(e)[:50]}')
