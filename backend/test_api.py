import requests

r = requests.post('http://localhost:9786/api/auth/login', json={'username':'admin','password':'admin123'})
token = r.json()['data']['access_token']
h = {'Authorization': f'Bearer {token}'}

# Clean up test data
requests.delete('http://localhost:9786/api/materials/46', headers=h)
requests.delete('http://localhost:9786/api/materials/categories/23', headers=h)

# === Test QR Code endpoints ===
print('=== QR Code Tests ===')

# 1. Single QR
r = requests.post('http://localhost:9786/api/utils/qrcode/single', headers=h, json={'text':'TEST-QR-001'})
ok = r.status_code == 200 and 'image' in r.headers.get('content-type', '')
print(f'[{"OK" if ok else "FAIL"}] Single QR: status={r.status_code}, content-type={r.headers.get("content-type","?")}, size={len(r.content)} bytes')

# 2. Batch QR (ZIP)
r = requests.post('http://localhost:9786/api/utils/qrcode/batch', headers=h, json={'texts':['MAT-001','MAT-002','MAT-003']})
ok = r.status_code == 200 and 'zip' in r.headers.get('content-type', '')
print(f'[{"OK" if ok else "FAIL"}] Batch QR: status={r.status_code}, content-type={r.headers.get("content-type","?")}, size={len(r.content)} bytes')

# 3. Print sheet (PDF)
r = requests.post('http://localhost:9786/api/utils/qrcode/print-sheet', headers=h, json={'texts':['MAT-001','MAT-002','MAT-003','MAT-004']})
ok = r.status_code == 200 and 'pdf' in r.headers.get('content-type', '')
print(f'[{"OK" if ok else "FAIL"}] Print sheet: status={r.status_code}, content-type={r.headers.get("content-type","?")}, size={len(r.content)} bytes')

# === Test Backup endpoints ===
print()
print('=== Backup Tests ===')

# 1. Create backup
r = requests.post('http://localhost:9786/api/system/backup', headers=h)
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] Create backup: {r.json()}')
backup_filename = r.json().get('data', {}).get('filename', '')

# 2. List backups
r = requests.get('http://localhost:9786/api/system/backup/list', headers=h)
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] List backups: count={len(r.json().get("data",{}).get("list",[]))}')

# 3. Download backup
if backup_filename:
    r = requests.get(f'http://localhost:9786/api/system/backup/download/{backup_filename}', headers=h)
    ok = r.status_code == 200 and len(r.content) > 0
    print(f'[{"OK" if ok else "FAIL"}] Download backup: status={r.status_code}, size={len(r.content)} bytes')

# 4. Delete backup
if backup_filename:
    r = requests.delete(f'http://localhost:9786/api/system/backup/{backup_filename}', headers=h)
    ok = r.status_code == 200 and r.json()["code"] == 0
    print(f'[{"OK" if ok else "FAIL"}] Delete backup: {r.json()}')

# === Test Notification endpoints ===
print()
print('=== Notification Tests ===')

# 1. List notifications
r = requests.get('http://localhost:9786/api/notifications', headers=h, params={'page': 1, 'page_size': 5})
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] List notifications: {r.json()}')

# 2. Unread count
r = requests.get('http://localhost:9786/api/notifications/unread-count', headers=h)
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] Unread count: {r.json()}')

# 3. Mark all read
r = requests.put('http://localhost:9786/api/notifications/read-all', headers=h)
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] Mark all read: {r.json()}')

# === Test Emergency Materials endpoint ===
print()
print('=== Emergency Materials Test ===')
r = requests.get('http://localhost:9786/api/materials/emergency', headers=h)
ok = r.status_code == 200 and r.json()["code"] == 0
print(f'[{"OK" if ok else "FAIL"}] Emergency list: status={r.status_code}, total={r.json().get("data",{}).get("total",0)}')

# === Test Low-Value Auto-Approval ===
print()
print('=== Low-Value Auto-Approval Test ===')
# First check if there's a low-value material (price <= 500)
r = requests.get('http://localhost:9786/api/materials', headers=h, params={'page': 1, 'page_size': 5})
materials = r.json().get('data', {}).get('list', [])
print(f'Materials: {len(materials)} found')
for m in materials:
    print(f'  {m["name"]}: unit_price={m.get("unit_price")}, is_emergency={m.get("is_emergency")}')

print()
print('=== All Tests Complete ===')
