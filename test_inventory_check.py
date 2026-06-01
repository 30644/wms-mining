import requests, json, sys

BASE = 'http://localhost:8000/api'

s = requests.Session()

# Login
r = s.post(f'{BASE}/auth/login', json={'username': 'admin', 'password': 'admin123'})
rj = r.json()
d = rj.get('data', {})
token = d.get('access_token')
s.headers.update({'Authorization': f'Bearer {token}'})
print(f'Login OK')

# Create a new check order (partial type = less items)
r = s.post(f'{BASE}/inventory-check/orders', json={
    'check_type': 'partial',
    'check_date': '2026-05-21',
    'remark': '测试盘点-完整流程'
})
oj = r.json()
print(f'Create: {r.status_code}')
od = oj.get('data', {})
oid = od.get('id')
total = od.get('total_items', 0)
print(f'  Order #{oid}, items: {total}')

# Get items
r = s.get(f'{BASE}/inventory-check/orders/{oid}/items')
items = r.json().get('data', {}).get('list', [])
print(f'Items: {len(items)}')

# Enter ALL items
items_data = [{
    'item_id': item['id'],
    'actual_quantity': item.get('system_quantity', 1) or 1,
    'difference_reason': '',
    'remark': ''
} for item in items]

r = s.post(f'{BASE}/inventory-check/items/batch-input', json={
    'check_order_id': oid,
    'items_data': items_data
})
print(f'Batch input ({len(items_data)} items): {r.status_code}')
print(f'  {json.dumps(r.json(), ensure_ascii=False)[:200]}')
if r.status_code != 200:
    print('FAIL at batch input')
    sys.exit(1)

# Submit
r = s.post(f'{BASE}/inventory-check/orders/{oid}/submit')
print(f'Submit: {r.status_code}')
print(f'  {json.dumps(r.json(), ensure_ascii=False)[:200]}')
if r.status_code != 200:
    print('FAIL at submit')
    sys.exit(1)

# Review
r = s.post(f'{BASE}/inventory-check/orders/{oid}/review', json={
    'approved': True,
    'review_comment': '审核通过'
})
print(f'Review: {r.status_code}')
print(f'  {json.dumps(r.json(), ensure_ascii=False)[:200]}')
if r.status_code != 200:
    print('FAIL at review')
    sys.exit(1)

# Execute
r = s.post(f'{BASE}/inventory-check/orders/{oid}/adjust')
print(f'Execute: {r.status_code}')
print(f'  {json.dumps(r.json(), ensure_ascii=False)[:200]}')
if r.status_code != 200:
    print('FAIL at execute')
    sys.exit(1)

# Cancel test: create a new order then cancel
r = s.post(f'{BASE}/inventory-check/orders', json={
    'check_type': 'partial',
    'check_date': '2026-05-21',
    'remark': '测试取消'
})
oj2 = r.json().get('data', {})
oid2 = oj2.get('id')
r = s.post(f'{BASE}/inventory-check/orders/{oid2}/cancel')
print(f'Cancel: {r.status_code}')
print(f'  {json.dumps(r.json(), ensure_ascii=False)[:200]}')

print(f'\n=== FULL FLOW SUCCESS ===')
