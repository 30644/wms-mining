"""
Comprehensive end-to-end test of all inventory-changing operations and ledger creation.
Dynamically discovers materials with stock at each location.
"""
import urllib.request, json, sys, traceback
from datetime import datetime

BASE = "http://localhost:8765"
PASS = "Admin@123456"

OUTBOUND = "/api/outbound-business"
INBOUND = "/api/inbound-business"
TRANSFER = "/api/transfer"
SCRAP = "/api/scrap"
RETURN = "/api/return"
INV = "/api/inventory"
LEDGER = "/api/inventory-ledger"
MAT = "/api/materials"
WH = "/api/warehouse"
AUTH = "/api/auth"
SUPPLIER = "/api/supplier"


def api(method, path, data=None, token=None):
    url = f"{BASE}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return json.loads(body)
        except:
            return {"code": e.code, "error": body}


def extract_list(r):
    data = r.get("data", r)
    if isinstance(data, list):
        return data
    return data.get("list") or data.get("items") or []


def check_ledger(token, business_type=None, business_no=None, min_count=1):
    r = api("GET", f"{LEDGER}/records?page=1&page_size=200", token=token)
    assert r["code"] == 0, f"Ledger query failed: {r}"
    records = extract_list(r)
    if business_type:
        records = [rec for rec in records if rec.get("business_type") == business_type]
    if business_no:
        records = [rec for rec in records if rec.get("business_no") == business_no]
    assert len(records) >= min_count, \
        f"Expected >= {min_count} ledger for {business_type}/{business_no}, got {len(records)}"
    return records


def get_total_inv(token, material_id):
    r = api("GET", f"{INV}/query?material_id={material_id}&page=1&page_size=100", token=token)
    if r["code"] == 0:
        return sum(float(item["quantity"]) for item in extract_list(r) if item["material_id"] == material_id)
    return 0.0


# Map location_code to location_id
loc_code_to_id = {}

results = {"pass": 0, "fail": 0, "tests": []}


def test(name, fn):
    try:
        fn()
        results["pass"] += 1
        results["tests"].append((name, "PASS", ""))
        print(f"  V {name}")
    except Exception as e:
        results["fail"] += 1
        results["tests"].append((name, "FAIL", str(e)))
        print(f"  X {name}: {e}")
        traceback.print_exc()


print("=" * 60)
print("COMPREHENSIVE FLOW TESTS")
print("=" * 60)

TOKEN = api("POST", f"{AUTH}/login", {"username": "admin", "password": PASS})["data"]["access_token"]
print(f"  Token obtained")

# Build location_code → id map
r = api("GET", f"{WH}/locations", token=TOKEN)
loc_list = extract_list(r)
for loc in loc_list:
    loc_code_to_id[loc.get("code")] = loc["id"]
LOC1 = loc_list[0]["id"]
LOC2 = loc_list[1]["id"] if len(loc_list) > 1 else LOC1
print(f"  Location count: {len(loc_list)}, LOC1={LOC1}, LOC2={LOC2}")

# Get inventory per material per location_code -> map to location_id
r = api("GET", f"{INV}/query?page=1&page_size=200", token=TOKEN)
inv_items = extract_list(r)

# Build: material_id -> [(location_id, qty)]
mat_locs = {}
for item in inv_items:
    mid = item["material_id"]
    qty = float(item["quantity"])
    avail = float(item.get("available_quantity", qty))
    loc_code = item.get("location_code", "")
    loc_id = loc_code_to_id.get(loc_code)
    if loc_id and avail > 0:
        mat_locs.setdefault(mid, []).append((loc_id, avail))

print(f"  Materials with stock: {list(mat_locs.keys())}")

# Pick test materials: need 3 different ones with enough stock at least one location
test_mats = []
for mid in sorted(mat_locs.keys()):
    max_qty = max(q for _, q in mat_locs[mid])
    if max_qty >= 5:
        test_mats.append((mid, mat_locs[mid]))
    if len(test_mats) >= 3:
        break

MAT1, LOCS1 = test_mats[0]
MAT2, LOCS2 = test_mats[1]
MAT3, LOCS3 = test_mats[2]
# Get the first location with most stock for each material
LOC_M1 = max(LOCS1, key=lambda x: x[1])[0]
LOC_M2 = max(LOCS2, key=lambda x: x[1])[0]
LOC_M3 = max(LOCS3, key=lambda x: x[1])[0]
print(f"  MAT1={MAT1} at LOC={LOC_M1} (stock={max(q for _,q in LOCS1)})")
print(f"  MAT2={MAT2} at LOC={LOC_M2} (stock={max(q for _,q in LOCS2)})")
print(f"  MAT3={MAT3} at LOC={LOC_M3} (stock={max(q for _,q in LOCS3)})")

# Get warehouses
r = api("GET", f"{WH}/warehouses", token=TOKEN)
whs = extract_list(r)
WH1 = whs[0]["id"]
WH2 = whs[1]["id"] if len(whs) > 1 else WH1
print(f"  WH1={WH1}, WH2={WH2}")

# Get a supplier
r = api("GET", f"{SUPPLIER}/list", token=TOKEN)
suppliers = extract_list(r)
SUPP = suppliers[0]["id"] if suppliers else 1
print(f"  Supplier: {SUPP}")

today = datetime.now().strftime("%Y-%m-%d")

# =========================================================
# TEST 1: Inbound
# =========================================================
print("\n" + "=" * 60)
print("TEST 1: Inbound + Ledger")
print("=" * 60)

def test_inbound():
    mid, loc = MAT1, LOC_M1
    before = get_total_inv(TOKEN, mid)

    r = api("POST", f"{INBOUND}/orders", token=TOKEN, data={
        "inbound_type": "procurement",
        "material_id": mid, "quantity": 10.0,
        "location_id": loc, "supplier": "测试供应商"
    })
    assert r["code"] == 0, f"Create: {r}"
    oid, ono = r["data"]["id"], r["data"]["inbound_no"]
    print(f"    Created #{oid}: {ono}")

    api("POST", f"{INBOUND}/orders/{oid}/submit", token=TOKEN)
    print(f"    Submitted")

    r = api("POST", f"{INBOUND}/orders/{oid}/receiving-review", token=TOKEN,
            data={"action": "approve", "comment": "合格"})
    assert r["code"] == 0, f"Review: {r}"
    print(f"    Review passed")

    # warehouse-confirm triggers inventory update + ledger
    r = api("POST", f"{INBOUND}/orders/{oid}/warehouse-confirm", token=TOKEN,
            data={"location_id": loc, "comment": "入库确认"})
    assert r["code"] == 0, f"Wh confirm: {r}"
    print(f"    Warehouse confirmed")

    after = get_total_inv(TOKEN, mid)
    assert after == before + 10.0, f"Expected {before}+10={before+10}, got {after}"
    print(f"    Inventory: {before} -> {after} (+10) OK")

    recs = check_ledger(TOKEN, business_type="inbound", business_no=ono)
    assert float(recs[0]["change_quantity"]) == 10.0
    print(f"    Ledger: change={recs[0]['change_quantity']} OK")

test("Inbound", test_inbound)

# =========================================================
# TEST 2: Outbound Single-Item (backward compat)
# =========================================================
print("\n" + "=" * 60)
print("TEST 2: Outbound Single-Item + Ledger")
print("=" * 60)

def test_outbound_single():
    mid, loc = MAT1, LOC_M1
    before = get_total_inv(TOKEN, mid)

    r = api("POST", f"{OUTBOUND}/orders", token=TOKEN, data={
        "outbound_type": "requisition",
        "applicant_name": "测试", "department": "测试部",
        "material_id": mid, "quantity": 3.0, "location_id": loc
    })
    assert r["code"] == 0, f"Create: {r}"
    oid, ono = r["data"]["id"], r["data"]["outbound_no"]
    print(f"    Created #{oid}: {ono} (single-item)")

    r = api("POST", f"{OUTBOUND}/orders/{oid}/approve", token=TOKEN,
            data={"action": "approve", "comment": "批准"})
    assert r["code"] == 0, f"Approve: {r}"
    print(f"    Approved")

    after = get_total_inv(TOKEN, mid)
    assert after == before - 3.0, f"Expected {before}-3={before-3}, got {after}"
    print(f"    Inventory: {before} -> {after} (-3) OK")

    recs = check_ledger(TOKEN, business_type="outbound", business_no=ono)
    assert float(recs[0]["change_quantity"]) == -3.0
    print(f"    Ledger: change={recs[0]['change_quantity']} OK")

test("Outbound single-item", test_outbound_single)

# =========================================================
# TEST 3: Outbound Multi-Item
# =========================================================
print("\n" + "=" * 60)
print("TEST 3: Outbound Multi-Item + Ledger")
print("=" * 60)

def test_outbound_multi():
    before1 = get_total_inv(TOKEN, MAT1)
    before2 = get_total_inv(TOKEN, MAT2)

    r = api("POST", f"{OUTBOUND}/orders", token=TOKEN, data={
        "outbound_type": "requisition",
        "applicant_name": "测试", "department": "测试部",
        "items": [
            {"material_id": MAT1, "quantity": 2.0, "location_id": LOC_M1},
            {"material_id": MAT2, "quantity": 1.5, "location_id": LOC_M2}
        ]
    })
    assert r["code"] == 0, f"Create multi: {r}"
    oid, ono = r["data"]["id"], r["data"]["outbound_no"]
    print(f"    Created #{oid}: {ono} (multi-item)")

    r = api("POST", f"{OUTBOUND}/orders/{oid}/approve", token=TOKEN,
            data={"action": "approve", "comment": "批准"})
    assert r["code"] == 0, f"Approve: {r}"
    print(f"    Approved")

    after1 = get_total_inv(TOKEN, MAT1)
    after2 = get_total_inv(TOKEN, MAT2)
    assert after1 == before1 - 2.0, f"MAT1: {before1}-2 != {after1}"
    assert after2 == before2 - 1.5, f"MAT2: {before2}-1.5 != {after2}"
    print(f"    MAT1: {before1}->{after1} (-2) OK | MAT2: {before2}->{after2} (-1.5) OK")

    recs = check_ledger(TOKEN, business_type="outbound", business_no=ono, min_count=2)
    changes = sorted([float(r["change_quantity"]) for r in recs])
    assert changes == [-2.0, -1.5], f"Changes: {changes}"
    print(f"    Ledger: {len(recs)} records, {changes} OK")

test("Outbound multi-item", test_outbound_multi)

# =========================================================
# TEST 4: OutboundOrderItem Detail
# =========================================================
print("\n" + "=" * 60)
print("TEST 4: OutboundOrderItem Check")
print("=" * 60)

def test_outbound_items():
    r = api("GET", f"{OUTBOUND}/orders?page=1&page_size=50", token=TOKEN)
    assert r["code"] == 0, f"List: {r}"
    orders = extract_list(r)
    for o in reversed(orders):
        if o.get("outbound_items") and len(o["outbound_items"]) >= 2:
            print(f"    Order #{o['id']}: {len(o['outbound_items'])} items: "
                  f"{[(i['material_id'], i['quantity']) for i in o['outbound_items']]}")
            return
    print(f"    Checking detail endpoint...")
    # Try getting detail for last multi-item order
    multi = [o for o in orders if o.get("outbound_type") == "requisition"]
    if multi:
        r = api("GET", f"{OUTBOUND}/orders/{multi[-1]['id']}", token=TOKEN)
        if r["code"] == 0 and r.get("data", {}).get("outbound_items"):
            items = r["data"]["outbound_items"]
            assert len(items) >= 2, f"Got {len(items)} items"
            print(f"    Order #{multi[-1]['id']}: {len(items)} items OK")

test("OutboundOrderItem records", test_outbound_items)

# =========================================================
# TEST 5: Outbound Cancel
# =========================================================
print("\n" + "=" * 60)
print("TEST 5: Outbound Cancel")
print("=" * 60)

def test_cancel():
    mid, loc = MAT1, LOC_M1
    r = api("POST", f"{OUTBOUND}/orders", token=TOKEN, data={
        "outbound_type": "requisition",
        "applicant_name": "测试", "department": "测试部",
        "material_id": mid, "quantity": 0.5, "location_id": loc
    })
    assert r["code"] == 0, f"Create: {r}"
    oid = r["data"]["id"]
    print(f"    Created #{oid}")

    r = api("POST", f"{OUTBOUND}/orders/{oid}/cancel", token=TOKEN,
            data={"reason": "测试作废"})
    assert r["code"] == 0, f"Cancel: {r}"
    print(f"    Cancelled OK")

test("Outbound cancel", test_cancel)

# =========================================================
# TEST 6: Transfer
# =========================================================
print("\n" + "=" * 60)
print("TEST 6: Transfer + Ledger")
print("=" * 60)

def test_transfer():
    mid = MAT1
    before = get_total_inv(TOKEN, mid)

    r = api("POST", f"{TRANSFER}", token=TOKEN, data={
        "from_warehouse_id": WH1, "to_warehouse_id": WH2,
        "reason": "调拨测试",
        "items": [{"material_id": mid, "quantity": 5.0}]
    })
    assert r["code"] == 0, f"Create: {r}"
    oid, ono = r["data"]["order_id"], r["data"]["order_no"]
    print(f"    Created #{oid}: {ono}")

    api("POST", f"{TRANSFER}/{oid}/submit", token=TOKEN)
    api("POST", f"{TRANSFER}/{oid}/approve", token=TOKEN)
    r = api("POST", f"{TRANSFER}/{oid}/execute", token=TOKEN)
    assert r["code"] == 0, f"Execute: {r}"
    print(f"    Executed")

    after = get_total_inv(TOKEN, mid)
    assert after == before, f"Total inv should be same: {before} != {after}"
    print(f"    Total inventory unchanged: {after} OK")

    out_r = check_ledger(TOKEN, business_type="transfer_out", business_no=ono)
    in_r = check_ledger(TOKEN, business_type="transfer_in", business_no=ono)
    assert float(out_r[0]["change_quantity"]) == -5.0
    assert float(in_r[0]["change_quantity"]) == 5.0
    print(f"    Ledger: out={out_r[0]['change_quantity']} in={in_r[0]['change_quantity']} OK")

test("Transfer", test_transfer)

# =========================================================
# TEST 7: Scrap
# =========================================================
print("\n" + "=" * 60)
print("TEST 7: Scrap + Ledger")
print("=" * 60)

def test_scrap():
    # Use a material that has stock in WH1 (material 1 is in WH1 locations)
    mid = MAT1
    before = get_total_inv(TOKEN, mid)

    r = api("POST", f"{SCRAP}", token=TOKEN, data={
        "warehouse_id": WH1, "scrap_date": today,
        "reason": "报废测试",
        "items": [{"material_id": mid, "quantity": 2.0, "unit_price": 0}]
    })
    assert r["code"] == 0, f"Create: {r}"
    oid, ono = r["data"]["order_id"], r["data"]["order_no"]
    print(f"    Created #{oid}: {ono}")

    api("POST", f"{SCRAP}/{oid}/submit", token=TOKEN)
    api("POST", f"{SCRAP}/{oid}/approve", token=TOKEN)
    r = api("POST", f"{SCRAP}/{oid}/execute", token=TOKEN)
    assert r["code"] == 0, f"Execute: {r}"
    print(f"    Executed")

    after = get_total_inv(TOKEN, mid)
    assert after == before - 2.0, f"Expected {before}-2={before-2}, got {after}"
    print(f"    Inventory: {before} -> {after} (-2) OK")

    recs = check_ledger(TOKEN, business_type="inventory_loss", business_no=ono)
    assert float(recs[0]["change_quantity"]) == -2.0
    print(f"    Ledger: change={recs[0]['change_quantity']} OK")

test("Scrap", test_scrap)

# =========================================================
# TEST 8: Return
# =========================================================
print("\n" + "=" * 60)
print("TEST 8: Return + Ledger")
print("=" * 60)

def test_return():
    mid = MAT1
    before = get_total_inv(TOKEN, mid)

    r = api("POST", f"{RETURN}", token=TOKEN, data={
        "supplier_id": SUPP, "warehouse_id": WH1,
        "return_date": today, "reason": "退货测试",
        "items": [{"material_id": mid, "quantity": 4.0}]
    })
    assert r["code"] == 0, f"Create: {r}"
    oid, ono = r["data"]["order_id"], r["data"]["order_no"]
    print(f"    Created #{oid}: {ono}")

    api("POST", f"{RETURN}/{oid}/submit", token=TOKEN)
    api("POST", f"{RETURN}/{oid}/approve", token=TOKEN)
    r = api("POST", f"{RETURN}/{oid}/execute", token=TOKEN)
    assert r["code"] == 0, f"Execute: {r}"
    print(f"    Executed")

    after = get_total_inv(TOKEN, mid)
    assert after == before + 4.0, f"Expected {before}+4={before+4}, got {after}"
    print(f"    Inventory: {before} -> {after} (+4) OK")

    recs = check_ledger(TOKEN, business_type="return_in", business_no=ono)
    assert float(recs[0]["change_quantity"]) == 4.0
    print(f"    Ledger: change={recs[0]['change_quantity']} OK")

test("Return", test_return)

# =========================================================
# TEST 9: Password Verify
# =========================================================
print("\n" + "=" * 60)
print("TEST 9: Password Verify")
print("=" * 60)

def test_pw_ok():
    r = api("POST", f"{AUTH}/verify-password", token=TOKEN, data={"password": PASS})
    assert r["code"] == 0 and r["data"]["valid"] is True, f"Failed: {r}"
    print(f"    Correct: valid=True OK")

def test_pw_bad():
    r = api("POST", f"{AUTH}/verify-password", token=TOKEN, data={"password": "wrong!"})
    assert r["code"] == 0 and r["data"]["valid"] is False, f"Failed: {r}"
    print(f"    Wrong: valid=False OK")

test("Verify correct", test_pw_ok)
test("Verify wrong", test_pw_bad)

# =========================================================
# SUMMARY
# =========================================================
print("\n" + "=" * 60)
print("RESULTS")
print("=" * 60)
passed, failed = results["pass"], results["fail"]
print(f"  Total: {passed+failed} | Passed: {passed} | Failed: {failed}")
if failed:
    for n, s, e in results["tests"]:
        if s == "FAIL":
            print(f"    X {n}: {e}")
    sys.exit(1)
print("  All tests passed!")
