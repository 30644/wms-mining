import os, glob

base = r"D:\矿山智能仓储\warehouse-management-system\backend\app"

files = []
for ext in ['services/*.py', 'routes/*.py', 'utils/*.py']:
    files.extend(glob.glob(os.path.join(base, ext)))

for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()

    if 'datetime.utcnow()' in content:
        new_content = content.replace('datetime.utcnow()', 'datetime.now()')
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Fixed: {os.path.basename(fp)} ({content.count('datetime.utcnow()')} occurrences)")
