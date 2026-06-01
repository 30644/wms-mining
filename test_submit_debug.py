"""Debug submit_for_review session issue"""
import requests, json, sys, time

BASE = 'http://localhost:8000/api'

s = requests.Session()
r = s.post(f'{BASE}/auth/login', json={'username': 'admin', 'password': 'admin123'})
token = r.json()['data']['access_token']
s.headers.update({'Authorization': f'Bearer {token}'})
print('Login OK')

# Create a new check order
r = s.post(f'{BASE}/inventory-check/orders', json={
    'check_type': 'partial',
    'check_date': '2026-05-21',
    'remark': 'debug test'
})
od = r.json()['data']
oid = od['id']
total = od['total_items']
print(f'Created order #{oid} with {total} items')

# Get items
r = s.get(f'{BASE}/inventory-check/orders/{oid}/items')
items = r.json()['data']['list']
print(f'Got {len(items)} items')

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
print(f'Batch input: {r.status_code} {r.json()["message"]}')

# Submit - if this fails, also check operation logs
r = s.post(f'{BASE}/inventory-check/orders/{oid}/submit')
print(f'Submit: {r.status_code} {r.json()["message"]}')
if r.status_code != 200:
    print(f'ERROR: {json.dumps(r.json(), ensure_ascii=False)}')

    # Try to query operation logs to see if any were created
    time.sleep(0.5)
    print('Check what happened...')

# Get order detail to check status
r = s.get(f'{BASE}/inventory-check/orders/{oid}')
print(f'Detail: {r.json()["data"]["status"]}')

if r.json()['data']['status'] == 'pending_review':
    print('Status WAS changed despite error! Try review...')
    r = s.post(f'{BASE}/inventory-check/orders/{oid}/review', json={
        'approved': True,
        'review_comment': '通过'
    })
    print(f'Review: {r.status_code} {r.json()["message"]}')

    if r.status_code == 200:
        r = s.post(f'{BASE}/inventory-check/orders/{oid}/adjust')
        print(f'Execute: {r.status_code} {r.json()["message"]}')
        if r.status_code == 200:
            print('\n*** FULL FLOW SUCCESS ***')
