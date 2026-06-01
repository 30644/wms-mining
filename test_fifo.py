"""Test FIFO recommendation endpoint"""
import http.client
import json

conn = http.client.HTTPConnection('localhost', 8765)

# Login
body = json.dumps({'username': 'admin', 'password': 'Admin@123456'})
conn.request('POST', '/api/auth/login', body, {'Content-Type': 'application/json'})
resp = conn.getresponse()
data = json.loads(resp.read())
token = data['data']['access_token']
print(f'Login OK, token: {token[:30]}...')
conn.close()

# Test FIFO
conn = http.client.HTTPConnection('localhost', 8765)
conn.request('GET', '/api/outbound-business/fifo-recommend?material_id=1&quantity=10',
    headers={'Authorization': f'Bearer {token}'})
resp = conn.getresponse()
result = json.loads(resp.read())
print(f'Status: {resp.status}')
print(json.dumps(result, ensure_ascii=False, indent=2))
conn.close()
