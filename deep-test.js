/**
 * 仓库管理系统 — 深度集成测试 v3
 * 覆盖: 库存流水、权限、并发、审批中心、状态异常流转
 */
const API = "http://localhost:8766";
let token = null;
let results = [];

async function apiPost(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(data.message || `API error (${res.status})`);
  return data;
}

async function apiGet(path) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(data.message || `API error (${res.status})`);
  return data;
}

async function rawPost(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  return { status: res.status, data: await res.json() };
}

async function rawGet(path) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return { status: res.status, data: await res.json() };
}

async function test(name, fn) {
  try {
    await fn();
    results.push({ name, status: "PASS" });
    console.log(`  [PASS] ${name}`);
  } catch (e) {
    results.push({ name, status: "FAIL", error: e.message });
    console.error(`  [FAIL] ${name}: ${e.message}`);
  }
}

function assert(cond, msg) { if (!cond) throw new Error(msg || "assertion failed"); }

// ====================== Test Suites ======================

async function testSuite_InventoryLedger() {
  console.log("\n=== 库存流水（台账）验证 ===");

  /**
   * Inventory ledger endpoint: GET /api/inventory-ledger/records
   * Response format: { code: 0, data: { list: [...], total: N } }
   */
  async function getLedger(materialId) {
    const r = await apiGet(`/api/inventory-ledger/records?material_id=${materialId}&page=1&page_size=50`);
    return r.data.list || [];
  }

  await test("入库后产生库存流水", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 10, supplier: "流水测试", batch_info: "LEDGER" + Date.now(),
      reason: "流水验证",
    });
    const oid = r.data.id;
    await apiPost(`/api/inbound-business/orders/${oid}/submit`, {});
    await apiPost(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve", comment: "ok" });
    await apiPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1, comment: "上架" });
    await apiPost(`/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve", comment: "ok" });

    const records = await getLedger(1);
    const match = records.find(r => String(r.business_id) === String(oid));
    assert(match, `未找到入库单 ${oid} 对应的流水记录`);
    assert(parseFloat(match.change_quantity) === 10, `变更量=10 实际=${match.change_quantity}`);
  });

  await test("出库后库存流水变更量为负", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 2, location_id: 1 }],
      recipient_name: "流水出库", recipient_department: "测试部",
      reason: "出库流水验证", save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve", comment: "ok" });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/execute`);

    const records = await getLedger(1);
    const match = records.find(r => String(r.business_id) === String(c.data.id));
    assert(match, `未找到出库单 ${c.data.id} 对应的流水记录`);
    assert(parseFloat(match.change_quantity) < 0, `出库变更量应为负数，实际=${match.change_quantity}`);
  });
}

async function testSuite_StateTransitions() {
  console.log("\n=== 状态流转异常路径 ===");

  const LOC = 1;
  const MAT = 1;

  let oid;
  await test("草稿不可直接执行", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT, quantity: 1, location_id: LOC }],
      recipient_name: "状态测试", recipient_department: "测试部",
      reason: "状态测试", save_as_draft: true,
    });
    oid = c.data.id;
    const r = await rawPost(`/api/outbound-business/orders/${oid}/execute`);
    assert(r.status >= 400, `草稿执行应拒绝 (status=${r.status})`);
  });

  await test("草稿不可审批", async () => {
    const r = await rawPost(`/api/outbound-business/orders/${oid}/approve`, { action: "approve" });
    assert(r.status >= 400, `草稿审批应拒绝 (status=${r.status})`);
  });

  await test("待审批不可重复提交", async () => {
    await apiPost(`/api/outbound-business/orders/${oid}/submit`);
    const r = await rawPost(`/api/outbound-business/orders/${oid}/submit`);
    assert(r.status >= 400, `重复提交应拒绝 (status=${r.status})`);
  });

  let oid2;
  await test("已审批不可重复审批", async () => {
    oid2 = oid;
    const r = await apiPost(`/api/outbound-business/orders/${oid2}/approve`, { action: "approve", comment: "ok" });
    assert(r.data.status === "approved", `审批后状态=${r.data.status}`);
    const r2 = await rawPost(`/api/outbound-business/orders/${oid2}/approve`, { action: "approve" });
    assert(r2.status >= 400, `重复审批应拒绝 (status=${r2.status})`);
  });

  await test("已执行不可重复执行", async () => {
    await apiPost(`/api/outbound-business/orders/${oid2}/execute`);
    const r = await rawPost(`/api/outbound-business/orders/${oid2}/execute`);
    assert(r.status >= 400, `重复执行应拒绝 (status=${r.status})`);
  });

  await test("已拒绝不可审批", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT, quantity: 1, location_id: LOC }],
      recipient_name: "拒绝状态", recipient_department: "测试部",
      reason: "拒绝状态", save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "reject", comment: "no" });
    const r = await rawPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    assert(r.status >= 400, `已拒绝再次审批应拒绝 (status=${r.status})`);
  });
}

async function testSuite_StockAccuracy() {
  console.log("\n=== 库存准确性验证 ===");

  // 记录出库前的库存量
  const MAT = 1;
  const LOC = 1;

  // 库存查询: /api/inventory/query?material_id=X
  // 返回: data.list[].quantity (各库位库存总和)
  async function getStock(materialId) {
    const r = await apiGet(`/api/inventory/query?material_id=${materialId}`);
    return r.data.list.reduce((s, i) => s + i.quantity, 0);
  }

  await test("出库后库存准确减少", async () => {
    const beforeQty = await getStock(MAT);
    const OUT_QTY = 3;

    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT, quantity: OUT_QTY, location_id: LOC }],
      recipient_name: "库存验证", recipient_department: "测试部",
      reason: "库存验证", save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/execute`);

    const afterQty = await getStock(MAT);
    assert(afterQty === beforeQty - OUT_QTY,
      `库存变化异常: ${beforeQty} - ${OUT_QTY} = ${afterQty} (期望 ${beforeQty - OUT_QTY})`);
  });

  await test("入库后库存准确增加", async () => {
    const beforeQty = await getStock(MAT);
    const IN_QTY = 15;

    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: MAT, location_id: LOC,
      quantity: IN_QTY, supplier: "库存验证", batch_info: "STK" + Date.now(),
      reason: "库存验证",
    });
    const oid = r.data.id;
    await apiPost(`/api/inbound-business/orders/${oid}/submit`, {});
    await apiPost(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve" });
    await apiPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: LOC });
    await apiPost(`/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve" });

    const afterQty = await getStock(MAT);
    assert(afterQty === beforeQty + IN_QTY,
      `库存变化异常: ${beforeQty} + ${IN_QTY} = ${afterQty} (期望 ${beforeQty + IN_QTY})`);
  });
}

async function testSuite_ApprovalCenter() {
  console.log("\n=== 审批中心深度测试 ===");

  await test("审批中心列表返回正常格式", async () => {
    const r = await apiGet("/api/approval/pending?page=1&page_size=20");
    assert(r.data !== undefined, "审批中心返回数据为空");
  });
}

async function testSuite_InboundEdgeCases() {
  console.log("\n=== 入库边界条件 ===");

  await test("入库单不存在的物料应拒绝", async () => {
    const r = await rawPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 99999, location_id: 1,
      quantity: 1, supplier: "不存在", batch_info: "NA", reason: "边界",
    });
    assert(r.status >= 400, `不存在的物料应拒绝 (status=${r.status})`);
  });

  await test("入库单重复提交应拒绝", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 1, supplier: "重复提交", batch_info: "DUP" + Date.now(),
      reason: "边界",
    });
    await apiPost(`/api/inbound-business/orders/${r.data.id}/submit`, {});
    const r2 = await rawPost(`/api/inbound-business/orders/${r.data.id}/submit`, {});
    assert(r2.status >= 400, `重复提交应拒绝 (status=${r2.status})`);
  });

  await test("已入库不可再次执行入库", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 1, supplier: "二次执行测试", batch_info: "DUPEX" + Date.now(),
      reason: "边界",
    });
    const oid = r.data.id;
    await apiPost(`/api/inbound-business/orders/${oid}/submit`, {});
    await apiPost(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve" });
    await apiPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1 });
    await apiPost(`/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve" });
    const r2 = await rawPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1 });
    assert(r2.status >= 400, `已入库不可再次确认 (status=${r2.status})`);
  });
}

async function testSuite_InboundReview() {
  console.log("\n=== 入库审核（inbound-review）功能验证 ===");

  await test("入库审核拒绝流程", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 5, supplier: "入库审核拒绝", batch_info: "INREV" + Date.now(),
      reason: "测试入库审核拒绝",
    });
    const oid = r.data.id;
    await apiPost(`/api/inbound-business/orders/${oid}/submit`, {});
    await apiPost(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve" });
    await apiPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1 });

    // inbound-review 拒绝
    const reject = await apiPost(`/api/inbound-business/orders/${oid}/inbound-review`, {
      action: "reject", comment: "入库验收不合格",
    });
    assert(reject.data.status === "rejected", `拒绝后状态=${reject.data.status}`);
  });
}

// ====================== 主入口 ======================
async function run() {
  console.log("=".repeat(70));
  console.log("  仓库管理系统 — 深度集成测试 v3");
  console.log("  " + new Date().toISOString());
  console.log("=".repeat(70));

  // 登录
  const loginRes = await fetch(`${API}/api/auth/login`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: "admin", password: "admin123" }),
  });
  const loginData = await loginRes.json();
  if (loginData.code !== 0) { console.error("Login failed:", loginData.message); process.exit(1); }
  token = loginData.data.token;
  console.log(`  Token: ${token.slice(0, 20)}...`);

  await testSuite_InventoryLedger();
  await testSuite_StateTransitions();
  await testSuite_StockAccuracy();
  await testSuite_ApprovalCenter();
  await testSuite_InboundEdgeCases();
  await testSuite_InboundReview();

  // Report
  console.log("\n" + "=".repeat(70));
  const pass = results.filter(r => r.status === "PASS").length;
  const fail = results.filter(r => r.status === "FAIL").length;
  console.log(`  Results:  PASS ${pass} / FAIL ${fail} / Total ${results.length}`);
  console.log(`  Pass rate: ${(pass / results.length * 100).toFixed(1)}%`);
  if (fail > 0) {
    console.log("\n  Failures:");
    results.filter(r => r.status === "FAIL").forEach((b, i) => {
      console.log(`    ${i + 1}. ${b.name}: ${b.error}`);
    });
  }
  console.log("=".repeat(70));
  process.exit(fail > 0 ? 1 : 0);
}

run().catch(e => { console.error("Fatal:", e); process.exit(1); });
