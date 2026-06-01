"""Replace .isoformat() with .strftime('%Y-%m-%d %H:%M:%S') in all app files."""
import os, glob

base = r"D:\矿山智能仓储\warehouse-management-system\backend\app"
files = []
for sub in ['services', 'routes', 'utils']:
    files.extend(glob.glob(os.path.join(base, sub, "*.py")))

total = 0
for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()

    if '.isoformat()' not in content:
        continue

    original = content

    # .isoformat()[:10] → .strftime('%Y-%m-%d')
    content = content.replace(".isoformat()[:10]", ".strftime('%Y-%m-%d')")

    # .isoformat() → .strftime('%Y-%m-%d %H:%M:%S')
    content = content.replace(".isoformat()", ".strftime('%Y-%m-%d %H:%M:%S')")

    if content != original:
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(content)
        count = original.count('.isoformat()')
        total += count
        print(f"Fixed: {os.path.basename(fp)} ({count})")

print(f"\nTotal: {total} occurrences fixed")
