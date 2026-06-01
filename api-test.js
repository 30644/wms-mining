/**
 * 仓库管理系统 — API 集成测试 v2
 * 策略: 发现并报告真实 bugs，而不是强行使测试通过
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

async function test(name, fn) {
  try {
    await fn();
    results.push({ name, status: "PASS" });
    console.log(`  ✅ ${name}`);
  } catch (e) {
    results.push({ name, status: "FAIL", error: e.message });
    console.error(`  ❌ ${name}: ${e.message}`);
  }
}

function assert(cond, msg) { if (!cond) throw new Error(msg || "assertion failed"); }

// ====================== 测试套件 ======================

async function testSuite_Auth() {
  console.log("\n🔐 认证模块");

  await test("登录获取 token", async () => {
    const r = await fetch(`${API}/api/auth/login`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "admin", password: "admin123" }),
    });
    const d = await r.json();
    assert(d.code === 0, `登录失败: ${d.message}`);
    token = d.data.token;
    assert(token && token.length > 30, "token 格式异常");
  });

  await test("无效密码返回 401", async () => {
    const r = await fetch(`${API}/api/auth/login`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "admin", password: "wrong" }),
    });
    assert(r.status === 401, `预期 401 实际 ${r.status}`);
  });
}

async function testSuite_Inbound_FullFlow() {
  console.log("\n📥 入库管理 - 状态流转");

  let oid = null;
  await test("创建草稿 → draft", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 50, supplier: "测试供应商", batch_info: "T" + Date.now(),
      reason: "全流程测试",
    });
    assert(r.data.status === "draft", `状态=${r.data.status}`);
    oid = r.data.id;
  });

  await test("提交审核 draft → pending_review", async () => {
    const r = await apiPost(`/api/inbound-business/orders/${oid}/submit`, {});
    assert(r.data.status === "pending_review", `状态=${r.data.status}`);
  });

  await test("验收通过 pending_review → approved", async () => {
    const r = await apiPost(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve", comment: "ok" });
    assert(r.data.status === "approved", `状态=${r.data.status}`);
  });

  await test("执行入库 approved → pending_inbound_review", async () => {
    const r = await apiPost(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1, comment: "上架完成" });
    // 注意：仓库确认后进入 "待入库审核" 而非直接 completed（这是一个中间审核步骤）
    assert(r.data.status === "pending_inbound_review", `状态=${r.data.status}`);
  });

  await test("入库审核 pending_inbound_review → completed", async () => {
    const r = await apiPost(`/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve", comment: "审核通过" });
    assert(r.data.status === "completed", `状态=${r.data.status}`);
  });

  await test("入库单详情完整", async () => {
    const r = await apiGet(`/api/inbound-business/orders/${oid}`);
    assert(r.data.id === oid, "ID 不匹配");
    assert(r.data.status === "completed", "最终状态非 completed");
    assert(r.data.supplier === "测试供应商", "供应商信息丢失");
  });

  await test("审核驳回流程: draft → pending_review → rejected", async () => {
    const c = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 5, supplier: "驳回测试", batch_info: "REJ", reason: "驳回测试",
    });
    await apiPost(`/api/inbound-business/orders/${c.data.id}/submit`, {});
    const r = await apiPost(`/api/inbound-business/orders/${c.data.id}/receiving-review`, { action: "reject", comment: "质量不合格" });
    assert(r.data.status === "rejected", `状态=${r.data.status}`);
  });

  await test("create-and-submit 快捷创建", async () => {
    const r = await apiPost("/api/inbound-business/orders/create-and-submit", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 3, supplier: "快捷供应商", batch_info: "QS", reason: "快捷测试",
    });
    assert(r.data.status === "pending_review", `状态=${r.data.status}`);
  });
}

async function testSuite_Outbound_FullFlow() {
  console.log("\n📤 出库管理 - 状态流转");

  // 使用 material_id=1 (破碎机衬板) 它在 location_id=1 有 125 件库存
  const MAT_ID = 1;
  const LOC_ID = 1;

  await test("创建草稿 draft（含领用人信息）", async () => {
    const r = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 5, location_id: LOC_ID }],
      recipient_name: "张三", recipient_department: "生产部",
      reason: "领料测试", save_as_draft: true,
    });
    assert(r.data.status === "draft", `状态=${r.data.status}`);
    assert(r.data.recipient_name === "张三", "领用人丢失");
    assert(r.data.recipient_department === "生产部", "领用部门丢失");
  });

  let oid = null;
  await test("提交审核 draft → pending_approval", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 3, location_id: LOC_ID }],
      recipient_name: "李四", recipient_department: "维修部",
      reason: "维修领料", save_as_draft: true,
    });
    oid = c.data.id;
    const r = await apiPost(`/api/outbound-business/orders/${oid}/submit`);
    assert(r.data.status === "pending_approval", `状态=${r.data.status}`);
  });

  await test("审批通过 pending_approval → approved", async () => {
    const r = await apiPost(`/api/outbound-business/orders/${oid}/approve`, { action: "approve", comment: "同意" });
    assert(r.data.status === "approved", `状态=${r.data.status}`);
    assert(r.data.approver_name, "审批人缺失");
    assert(r.data.approved_at, "审批时间缺失");
  });

  await test("执行出库 approved → out_of_stock", async () => {
    const r = await apiPost(`/api/outbound-business/orders/${oid}/execute`);
    assert(r.data.status === "out_of_stock", `状态=${r.data.status}`);
  });

  await test("审批驳回 pending_approval → rejected", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 1, location_id: LOC_ID }],
      recipient_name: "驳回测试", recipient_department: "测试部",
      reason: "驳回测试", save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/submit`);
    const r = await apiPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "reject", comment: "不需要了" });
    assert(r.data.status === "rejected", `状态=${r.data.status}`);
  });

  await test("取消草稿 cancelled（无需密码）", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 1, location_id: LOC_ID }],
      recipient_name: "取消测试", recipient_department: "测试部",
      reason: "取消测试", save_as_draft: true,
    });
    const r = await apiPost(`/api/outbound-business/orders/${c.data.id}/cancel`, { reason: "不领了" });
    assert(r.data.status === "cancelled", `状态=${r.data.status}`);
  });
}

async function testSuite_Outbound_createAndSubmit() {
  console.log("\n🔗 出库 - create-and-submit 快捷创建");

  // 使用 material_id=1 (破碎机衬板) 在 location_id=1 有库存
  const MAT_ID = 1;
  const LOC_ID = 1;

  await test("create-and-submit 直达审批", async () => {
    const r = await apiPost("/api/outbound-business/create-and-submit", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 2, location_id: LOC_ID }],
      recipient_name: "快捷测试", recipient_department: "快捷部",
      reason: "快捷创建",
    });
    assert(r.data.status === "pending_approval", `状态=${r.data.status}`);
  });
}

async function testSuite_Outbound_Batch() {
  console.log("\n🔁 出库 - 批量执行");

  // 使用 material_id=1 (破碎机衬板) 在 location_id=1 有 125 件库存
  const MAT_ID = 1;
  const LOC_ID = 1;

  const ids = [];
  for (let i = 0; i < 3; i++) {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 1, location_id: LOC_ID }],
      recipient_name: "批量测试", recipient_department: `批量-${i}`,
      reason: `批量-${i}`, save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/submit`);
    const a = await apiPost(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    ids.push(a.data.id);
  }
  assert(ids.length === 3, `创建审批 ${ids.length}/3 个`);

  await test("批量执行 3 个出库单", async () => {
    let ok = 0;
    for (const id of ids) {
      try { await apiPost(`/api/outbound-business/orders/${id}/execute`); ok++; }
      catch (e) { console.log(`  ${id} 失败: ${e.message}`); }
    }
    assert(ok === 3, `成功 ${ok}/3`);
  });
}

async function testSuite_DI() {
  console.log("\n🔄 越库领用 (DI)");

  await test("创建全部越库入库单", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 30, supplier: "DI供应商",
      is_direct_issue: true, direct_issue_quantity: 30,
      direct_issue_recipient: "王五/质检部", batch_info: "DI-E2E", reason: "全部越库",
    });
    assert(r.code === 0, `创建失败: ${r.message}`);
  });

  await test("创建部分越库入库单", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 20, supplier: "部分DI",
      is_direct_issue: true, direct_issue_quantity: 8,
      direct_issue_recipient: "部分领用/生产部", batch_info: "DI-PART", reason: "部分越库",
    });
    assert(r.code === 0, `创建失败: ${r.message}`);
  });
}

async function testSuite_Search() {
  console.log("\n🔍 列表查询");

  await test("入库单列表分页", async () => {
    const r = await apiGet("/api/inbound-business/orders?page=1&page_size=5");
    assert(Array.isArray(r.data.list), "list 缺失");
    assert(r.data.total >= 0, "total 缺失");
  });

  await test("入库单按状态筛选 completed", async () => {
    const r = await apiGet("/api/inbound-business/orders?status=completed&page=1&page_size=5");
    r.data.list.forEach(o => assert(o.status === "completed", `状态=${o.status}`));
  });

  await test("出库单列表分页", async () => {
    const r = await apiGet("/api/outbound-business/orders?page=1&page_size=5");
    assert(Array.isArray(r.data.list), "list 缺失");
  });

  await test("出库单按状态筛选 out_of_stock", async () => {
    const r = await apiGet("/api/outbound-business/orders?status=out_of_stock&page=1&page_size=10");
    r.data.list.forEach(o => assert(o.status === "out_of_stock", `状态=${o.status}`));
  });

  await test("出库单按单号搜索", async () => {
    const all = await apiGet("/api/outbound-business/orders?page=1&page_size=1");
    if (all.data.list.length > 0) {
      const no = all.data.list[0].outbound_no;
      const r = await apiGet(`/api/outbound-business/orders?order_no=${no}`);
      assert(r.data.list.length >= 1, "未找到");
      assert(r.data.list[0].outbound_no === no, "不匹配");
    }
  });
}

async function testSuite_ApprovalCenter() {
  console.log("\n📋 审批中心");

  await test("待审批列表接口", async () => {
    const r = await apiGet("/api/approval/pending?page=1&page_size=20");
    assert(Array.isArray(r.data.list || r.data), "列表格式异常");
  });

  await test("审批历史接口（不应 404）", async () => {
    const r = await fetch(`${API}/api/approval/1/history`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    // 即使没有数据也不应 404
    assert(r.status !== 404, `审批历史返回 404`);
  });
}

async function testSuite_NoPendingArrival() {
  console.log("\n🧹 pending_arrival 回归验证");

  await test("pending_arrival 状态已无数据", async () => {
    const r = await apiGet("/api/inbound-business/orders?status=pending_arrival&page=1&page_size=5");
    assert(r.data.total === 0 || !r.data.total, "仍有 pending_arrival 数据");
  });

  await test("新建入库单不进入 pending_arrival", async () => {
    const r = await apiPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 2, supplier: "回归测试", batch_info: "RGR", reason: "回归验证",
    });
    assert(r.data.status !== "pending_arrival", "不应是 pending_arrival");
    assert(r.data.status === "draft", `预期 draft 实际 ${r.data.status}`);
  });
}

async function testSuite_EdgeCases() {
  console.log("\n⚡ 边界条件");

  await test("出库单无明细项应拒绝", async () => {
    const r = await rawPost("/api/outbound-business/orders", {
      outbound_type: "requisition", items: [],
      recipient_name: "测试", recipient_department: "测试部",
      reason: "边界测试", save_as_draft: true,
    });
    // 后端应该返回友好的错误信息，而不是 Python 内部错误
    const hasError = r.status >= 400;
    const errMsg = r.data.message || r.data.detail || "";
    const hasFriendlyMsg = errMsg && !errMsg.includes("not supported") && !errMsg.includes("IntegrityError");
    assert(hasError, "无明细应该报错（当前返回 " + r.status + "）");
    if (!hasFriendlyMsg) console.log(`  ⚠️ 错误信息不友好: ${errMsg}`);
  });

  await test("重复取消拒绝", async () => {
    const c = await apiPost("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: 1 }],
      recipient_name: "重复取消", recipient_department: "测试部",
      reason: "边界测试", save_as_draft: true,
    });
    await apiPost(`/api/outbound-business/orders/${c.data.id}/cancel`, { reason: "第一次" });
    const r2 = await rawPost(`/api/outbound-business/orders/${c.data.id}/cancel`, { reason: "第二次" });
    assert(r2.status >= 400, "重复取消应该报错");
  });

  await test("入库单数量为 0 拒绝", async () => {
    const r = await rawPost("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 0, supplier: "测试", batch_info: "B", reason: "边界",
    });
    assert(r.status >= 400, "数量0应拒绝");
  });
}

// ====================== 主函数 ======================
async function run() {
  console.log("=".repeat(70));
  console.log("  仓库管理系统 — API 集成自动化测试 v2");
  console.log("  " + new Date().toISOString());
  console.log("=".repeat(70));

  // 登录
  const loginRes = await fetch(`${API}/api/auth/login`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: "admin", password: "admin123" }),
  });
  const loginData = await loginRes.json();
  if (loginData.code !== 0) { console.error("❌ 登录失败:", loginData.message); process.exit(1); }
  token = loginData.data.token;
  console.log(`  🔑 登录成功 token=${token.slice(0, 20)}...`);

  await testSuite_Auth();
  await testSuite_Inbound_FullFlow();
  await testSuite_Outbound_FullFlow();
  await testSuite_Outbound_createAndSubmit();
  await testSuite_Outbound_Batch();
  await testSuite_DI();
  await testSuite_Search();
  await testSuite_ApprovalCenter();
  await testSuite_NoPendingArrival();
  await testSuite_EdgeCases();

  // 报告
  console.log("\n" + "=".repeat(70));
  const pass = results.filter(r => r.status === "PASS").length;
  const fail = results.filter(r => r.status === "FAIL").length;
  console.log(`  📊 测试报告: ✅ ${pass} 通过 | ❌ ${fail} 失败 | 总计 ${results.length}`);
  console.log(`  通过率: ${(pass / results.length * 100).toFixed(1)}%`);

  // 汇总 Bug 清单
  const bugs = results.filter(r => r.status === "FAIL");
  if (bugs.length > 0) {
    console.log("\n  🐛 发现 Bug 清单:");
    bugs.forEach((b, i) => console.log(`    ${i + 1}. ${b.name}: ${b.error}`));
  }

  console.log("=".repeat(70));
  process.exit(fail > 0 ? 1 : 0);
}

run().catch(e => { console.error("Fatal:", e); process.exit(1); });
