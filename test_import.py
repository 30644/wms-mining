"""Test CSV import endpoint"""
import http.client
import json

BASE = 'localhost:8765'

def login():
    conn = http.client.HTTPConnection('localhost', 8765)
    body = json.dumps({"username": "admin", "password": "Admin@123456"})
    conn.request('POST', '/api/auth/login', body=body, headers={'Content-Type': 'application/json'})
    resp = conn.getresponse()
    data = json.loads(resp.read())
    conn.close()
    return data['data']['access_token']

def get_materials(token):
    conn = http.client.HTTPConnection('localhost', 8765)
    conn.request('GET', '/api/materials/list', headers={'Authorization': f'Bearer {token}'})
    resp = conn.getresponse()
    data = json.loads(resp.read())
    conn.close()
    return data

token = login()
print(f'Token: {token[:30]}...')

# Get first material code
mat_data = get_materials(token)
print(f'Materials response: {json.dumps(mat_data, ensure_ascii=False)[:200]}')

# Extract material code
material_code = None
if isinstance(mat_data, dict):
    d = mat_data.get('data', mat_data)
    if isinstance(d, dict):
        items = d.get('list', d.get('items', d.get('records', [])))
        if not items:
            items = [v for k, v in d.items() if isinstance(v, list) and k != 'total']
    elif isinstance(d, list):
        items = d
    else:
        items = []
    if items:
        material_code = items[0].get('code') or items[0].get('material_code', '')

if not material_code:
    # Try alternate endpoint
    conn = http.client.HTTPConnection('localhost', 8765)
    conn.request('GET', '/api/materials?page=1&page_size=5', headers={'Authorization': f'Bearer {token}'})
    resp = conn.getresponse()
    mat_data2 = json.loads(resp.read())
    conn.close()
    print(f'Alt materials: {json.dumps(mat_data2, ensure_ascii=False)[:300]}')

print(f'Using material_code: {material_code}')

if material_code:
    boundary = '----TestBoundary123'
    csv_content = f'material_code,quantity,location_code,supplier\n{material_code},50,,TestSupplier\n'
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="test.csv"\r\nContent-Type: text/csv\r\n\r\n{csv_content}\r\n--{boundary}--\r\n').encode()

    conn = http.client.HTTPConnection('localhost', 8765)
    conn.request('POST', '/api/inbound-business/orders/import', body=body, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': f'multipart/form-data; boundary={boundary}'
    })
    resp = conn.getresponse()
    result = json.loads(resp.read())
    print(f'Import result: {json.dumps(result, ensure_ascii=False, indent=2)}')
    conn.close()
else:
    print('No materials found, skipping import test')
