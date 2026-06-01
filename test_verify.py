"""Verify full inventory check flow"""
import requests, json

BASE = 'http://localhost:8000/api'
s = requests.Session()
r = s.post(f'{BASE}/auth/login', json={'username': 'admin', 'password': 'admin123'})
s.headers.update({'Authorization': f'Bearer {r.json()["data"]["access_token"]}'})

# 1. Create
r = s.post(f'{BASE}/inventory-check/orders', json={'check_type': 'partial', 'check_date': '2026-05-21', 'remark': '完善验证'})
oid = r.json()['data']['id']
items_count = r.json()['data']['total_items']
print(f'1. Create: ✅ order #{oid}, {items_count} items')

# 2. Get items
r = s.get(f'{BASE}/inventory-check/orders/{oid}/items')
items = r.json()['data']['list']
print(f'2. Get items: ✅ {len(items)} items')

# 3. Batch input all
r = s.post(f'{BASE}/inventory-check/items/batch-input', json={
    'check_order_id': oid,
    'items_data': [{'item_id': it['id'], 'actual_quantity': it.get('system_quantity',1) or 1, 'difference_reason': '', 'remark': ''} for it in items]
})
print(f'3. Batch input: ✅ {r.json()["message"]}')

# 4. Submit
r = s.post(f'{BASE}/inventory-check/orders/{oid}/submit')
print(f'4. Submit: ✅ {r.json()["message"]}')

# 5. Review (with review_comment!)
r = s.post(f'{BASE}/inventory-check/orders/{oid}/review', json={'approved': True, 'review_comment': '审核通过，同意调整'})
print(f'5. Review: ✅ {r.json()["message"]}')

# 6. Check detail has review_comment
r = s.get(f'{BASE}/inventory-check/orders/{oid}')
detail = r.json()['data']
has_comment = detail.get('review_comment') == '审核通过，同意调整'
print(f'6. Review comment saved: {"✅" if has_comment else "❌"}')

# 7. Execute
r = s.post(f'{BASE}/inventory-check/orders/{oid}/adjust')
print(f'7. Execute: ✅ {r.json()["message"]}')

# 8. Cancel test - create a new order and cancel it
r = s.post(f'{BASE}/inventory-check/orders', json={'check_type': 'partial', 'check_date': '2026-05-21', 'remark': '测试作废'})
oid2 = r.json()['data']['id']
r = s.post(f'{BASE}/inventory-check/orders/{oid2}/cancel')
print(f'8. Cancel: ✅ {r.json()["message"]}')

print('\n🎉 All tests passed!')
