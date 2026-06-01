import re, os

ROOT = r"c:\Users\zhu\Desktop\python\warehouse-management-system\web-admin\src\views"

files = {
    'dashboard/Dashboard.vue': ['onBeforeUnmount'],
    'inbound/InboundCreate.vue': ['onBeforeUnmount', 'nextTick'],
    'inventory/DemandForecast.vue': ['onBeforeUnmount', 'nextTick'],
    'inventory/InventoryQuery.vue': ['onBeforeUnmount'],
    'layout/MainLayout.vue': ['onBeforeUnmount'],
    'procurement/ProcurementDashboard.vue': ['onBeforeUnmount', 'nextTick'],
    'warehouse/LocationManage.vue': ['onBeforeUnmount'],
    'warehouse/MaterialDistribution.vue': ['onBeforeUnmount', 'nextTick'],
}

for fp_rel, missing in files.items():
    fp = os.path.join(ROOT, fp_rel)
    if not os.path.exists(fp):
        print(f"NOT FOUND: {fp}")
        continue
    with open(fp, encoding='utf-8') as f:
        content = f.read()
    match = re.search(r'''import \{([^}]+)\} from ['"]vue['"]''', content)
    if not match:
        print(f"NO VUE IMPORT: {fp_rel}")
        continue
    existing = [x.strip() for x in match.group(1).split(',') if x.strip()]
    added = []
    for m in missing:
        if m not in existing:
            existing.append(m)
            added.append(m)
    if not added:
        print(f"ALREADY OK: {fp_rel}")
        continue
    new_line = "import { " + ", ".join(sorted(existing)) + " } from 'vue'"
    content = content.replace(match.group(0), new_line)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"FIXED: {fp_rel} added {added}")
