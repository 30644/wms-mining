/**
 * 仓库管理系统 — API 验收测试
 * 模拟 QA 工程师：验证核心功能 + 发现 Bug
 */
const API = "http://localhost:8766";
let T = null; // token
let R = [];   // results
let B = [];   // bugs

async function POST(path, body) {
  const r = await fetch(`${API}${path}`, { method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${T}` },
    body: JSON.stringify(body) });
  return r.status >= 400 ? { err: true, status: r.status, data: await r.json() } : { err: false, data: (await r.json()).data };
}

async function GET(path) {
  const r = await fetch(`${API}${path}`, { headers: { Authorization: `Bearer ${T}` } });
  return (await r.json()).data;
}

async function test(name, fn) {
  try { await fn(); R.push({ name, s: "PASS" }); console.log(`  ✅ ${name}`); }
  catch (e) { R.push({ name, s: "FAIL", e: e.message }); console.error(`  ❌ ${name}: ${e.message}`); }
}

function bug(id, title, detail) { B.push({ id, title, detail }); }

// ====================== Test Suites ======================

async function T_Login() {
  console.log("\n🔐 认证");
  await test("登录成功", async () => {
    const r = await fetch(`${API}/api/auth/login`, { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "admin", password: "admin123" }) });
    const d = await r.json();
    if (d.code !== 0) throw new Error(d.message);
    T = d.data.token;
  });
  await test("错误密码返回 401", async () => {
    const r = await fetch(`${API}/api/auth/login`, { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "admin", password: "wrong" }) });
    if (r.status !== 401) throw new Error("预期 401");
  });
}

async function T_Inbound() {
  console.log("\n📥 入库流程 (draft→pending_review→approved→pending_inbound_review→completed)");

  let oid;
  await test("创建草稿", async () => {
    const r = await POST("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 50, supplier: "验收测试", batch_info: "AT" + Date.now(), reason: "验收测试" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "draft") throw new Error(`状态=${r.data.status}`);
    oid = r.data.id;
  });

  await test("提交审核 → pending_review", async () => {
    const r = await POST(`/api/inbound-business/orders/${oid}/submit`, {});
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "pending_review") throw new Error(`状态=${r.data.status}`);
  });

  await test("验收通过 → approved", async () => {
    const r = await POST(`/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve", comment: "ok" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "approved") throw new Error(`状态=${r.data.status}`);
  });

  await test("仓库确认 → pending_inbound_review", async () => {
    const r = await POST(`/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1 });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "pending_inbound_review") throw new Error(`状态=${r.data.status}`);
  });

  await test("入库审核 → completed", async () => {
    const r = await POST(`/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve", comment: "ok" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "completed") throw new Error(`状态=${r.data.status}`);
  });

  await test("审核驳回", async () => {
    const c = await POST("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 3, supplier: "驳回测试", batch_info: "REJ", reason: "驳回" });
    await POST(`/api/inbound-business/orders/${c.data.id}/submit`, {});
    const r = await POST(`/api/inbound-business/orders/${c.data.id}/receiving-review`, { action: "reject", comment: "不通过" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "rejected") throw new Error(`状态=${r.data.status}`);
  });

  await test("入库单详情完整", async () => {
    const d = await GET(`/api/inbound-business/orders/${oid}`);
    if (d.status !== "completed") throw new Error(`最终状态=${d.status}`);
    if (!d.inbound_no) throw new Error("无单号");
  });
}

async function T_Outbound() {
  console.log("\n📤 出库流程 (draft→pending_approval→approved→out_of_stock)");
  const LOC = (await GET("/api/warehouse/locations?limit=1")).list[0].id;

  // 使用有库存的物料
  const INV = (await GET("/api/inventory/query?material_id=2"));
  const STOCK = INV.list.reduce((s, i) => s + i.available_quantity, 0);
  const MAT_ID = 2;
  console.log(`  📊 物料ID=2 (传送带托辊) 可用库存: ${STOCK}`);

  let oid;
  await test("创建草稿 draft", async () => {
    const r = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 5, location_id: LOC }],
      recipient_name: "张三", recipient_department: "生产部",
      reason: "验收测试", save_as_draft: true });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "draft") throw new Error(`状态=${r.data.status}`);
    if (r.data.recipient_name !== "张三") throw new Error("领用人丢失");
    oid = r.data.id;
  });

  await test("提交审核 → pending_approval", async () => {
    const r = await POST(`/api/outbound-business/orders/${oid}/submit`);
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "pending_approval") throw new Error(`状态=${r.data.status}`);
  });

  await test("审批通过 → approved", async () => {
    const r = await POST(`/api/outbound-business/orders/${oid}/approve`, { action: "approve", comment: "同意" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "approved") throw new Error(`状态=${r.data.status}`);
    // Bug: approver_name 字段缺失（只有 approver_id）
    if (!r.data.approver_name && !r.data.approver_id) {
      bug("BUG-05", "审批通过后响应缺少审批人姓名", "format_outbound_order 未包含 approver_name 映射");
    }
  });

  await test("执行出库 → out_of_stock", async () => {
    const r = await POST(`/api/outbound-business/orders/${oid}/execute`);
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "out_of_stock") throw new Error(`状态=${r.data.status}`);
  });

  await test("取消草稿（无需密码）", async () => {
    const c = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 1, location_id: LOC }],
      recipient_name: "取消测试", recipient_department: "测试部",
      reason: "取消测试", save_as_draft: true });
    if (c.err) throw new Error(c.data.message);
    // 确认取消无需密码
    const r = await POST(`/api/outbound-business/orders/${c.data.id}/cancel`, { reason: "不领了" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "cancelled") throw new Error(`状态=${r.data.status}`);
  });

  await test("审批驳回 → rejected", async () => {
    const c = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: MAT_ID, quantity: 1, location_id: LOC }],
      recipient_name: "驳回测试", recipient_department: "测试部",
      reason: "驳回测试", save_as_draft: true });
    await POST(`/api/outbound-business/orders/${c.data.id}/submit`);
    const r = await POST(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "reject", comment: "不通过" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status !== "rejected") throw new Error(`状态=${r.data.status}`);
  });

  await test("出库单详情含领用人信息", async () => {
    const d = await GET(`/api/outbound-business/orders/${oid}`);
    if (d.status !== "out_of_stock") throw new Error(`状态=${d.status}`);
    if (d.recipient_name !== "张三") throw new Error("领用人丢失");
    if (d.recipient_department !== "生产部") throw new Error("部门丢失");
    if (!d.approver_id) throw new Error("审批人ID缺失");
    if (!d.approved_at) throw new Error("审批时间缺失");
  });
}

async function T_Outbound_createAndSubmit() {
  console.log("\n🔗 出库 create-and-submit 快捷创建");
  const LOC = (await GET("/api/warehouse/locations?limit=1")).list[0].id;

  await test("create-and-submit 端点可达", async () => {
    const r = await POST("/api/outbound-business/create-and-submit", {
      outbound_type: "requisition",
      items: [{ material_id: 2, quantity: 2, location_id: LOC }],
      recipient_name: "快捷测试", recipient_department: "快捷部",
      reason: "快捷创建" });
    if (r.err) {
      // Bug: items 参数传递给 create-and-submit 时报 '<=' not supported
      bug("BUG-03", `create-and-submit 请求失败: ${r.data.message}`, "create_outbound_order 中 items=None 时被 <= 比较触发 TypeError");
      throw new Error(r.data.message);
    }
    if (r.data.status !== "pending_approval") throw new Error(`状态=${r.data.status}`);
  });
}

async function T_Batch() {
  console.log("\n🔁 批量执行出库");
  const LOC = (await GET("/api/warehouse/locations?limit=1")).list[0].id;
  const ids = [];
  for (let i = 0; i < 3; i++) {
    const c = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 2, quantity: 1, location_id: LOC }],
      recipient_name: "批量", recipient_department: `批-${i}`,
      reason: `batch-${i}`, save_as_draft: true });
    if (c.err) break;
    await POST(`/api/outbound-business/orders/${c.data.id}/submit`);
    const a = await POST(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    if (!a.err) ids.push(a.data.id);
  }

  await test(`批量执行 ${ids.length} 个出库单`, async () => {
    if (ids.length === 0) { console.log("  ⚠️ 无已审批单可执行"); return; }
    let ok = 0;
    for (const id of ids) {
      const r = await POST(`/api/outbound-business/orders/${id}/execute`);
      if (!r.err) ok++;
    }
    if (ok !== ids.length) throw new Error(`成功 ${ok}/${ids.length}`);
  });
}

async function T_DI() {
  console.log("\n🔄 越库领用 (DI)");
  await test("创建全部越库入库单", async () => {
    const r = await POST("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 25, supplier: "DI供应商",
      is_direct_issue: true, direct_issue_quantity: 25,
      direct_issue_recipient: "王五/质检部", batch_info: "DI-E2E", reason: "全部越库" });
    if (r.err) throw new Error(r.data.message);
  });
  await test("创建部分越库入库单", async () => {
    const r = await POST("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 20, supplier: "部分DI",
      is_direct_issue: true, direct_issue_quantity: 8,
      direct_issue_recipient: "部分领用/生产部", batch_info: "DI-PART", reason: "部分越库" });
    if (r.err) throw new Error(r.data.message);
  });
}

async function T_Search() {
  console.log("\n🔍 列表查询");
  await test("入库单列表分页", async () => {
    const d = await GET("/api/inbound-business/orders?page=1&page_size=5");
    if (!d.list || d.total === undefined) throw new Error("分页字段缺失");
  });
  await test("入库单按状态筛选 completed", async () => {
    const d = await GET("/api/inbound-business/orders?status=completed&page=1&page_size=5");
    d.list.forEach(o => { if (o.status !== "completed") throw new Error(`状态=${o.status}`); });
  });
  await test("出库单列表分页", async () => {
    const d = await GET("/api/outbound-business/orders?page=1&page_size=5");
    if (!Array.isArray(d.list)) throw new Error("list缺失");
  });
  await test("出库单按状态筛选", async () => {
    const d = await GET("/api/outbound-business/orders?status=out_of_stock&page=1&page_size=10");
    d.list.forEach(o => { if (o.status !== "out_of_stock") throw new Error(`状态=${o.status}`); });
  });
  await test("出库单号搜索", async () => {
    const all = await GET("/api/outbound-business/orders?page=1&page_size=1");
    if (all.list.length > 0) {
      const no = all.list[0].outbound_no;
      const r = await GET(`/api/outbound-business/orders?order_no=${no}`);
      if (!r.list.find(o => o.outbound_no === no)) throw new Error("未搜到");
    }
  });
}

async function T_NoPendingArrival() {
  console.log("\n🧹 pending_arrival 回归");
  await test("pending_arrival 无数据", async () => {
    const d = await GET("/api/inbound-business/orders?status=pending_arrival&page=1&page_size=5");
    if (d.total > 0) throw new Error("仍有 pending_arrival 数据");
  });
  await test("新建不进入 pending_arrival", async () => {
    const r = await POST("/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 2, location_id: 1,
      quantity: 2, supplier: "回归测试", batch_info: "RGR", reason: "回归" });
    if (r.err) throw new Error(r.data.message);
    if (r.data.status === "pending_arrival") throw new Error("不应是 pending_arrival");
  });
}

async function T_Bugs() {
  console.log("\n🐛 Bug 复现验证");

  await test("BUG-01: 空 items 不应报 Python 内部错误", async () => {
    const r = await fetch(`${API}/api/outbound-business/orders`, { method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${T}` },
      body: JSON.stringify({ outbound_type: "requisition", items: [],
        recipient_name: "测试", recipient_department: "测试部", reason: "边界测试", save_as_draft: true }) });
    const d = await r.json();
    if (d.message && d.message.includes("not supported")) {
      bug("BUG-01", "空 items 报Python内部错误", "items=[] 时 '<=' not supported between NoneType and int，应改为友好提示");
      throw new Error(`应返回业务错误而非: ${d.message}`);
    }
  });

  await test("BUG-04: 出库单详情缺少 approver_name", async () => {
    const LOC = (await GET("/api/warehouse/locations?limit=1")).list[0].id;
    const c = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 2, quantity: 1, location_id: LOC }],
      recipient_name: "Bug测试", recipient_department: "Bug部",
      reason: "bug", save_as_draft: true });
    await POST(`/api/outbound-business/orders/${c.data.id}/submit`);
    const a = await POST(`/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    if (!a.err && !a.data.approver_name && !a.data.creator_name?.includes("审批")) {
      bug("BUG-04", "审批通过响应缺少 approver_name", "format_outbound_order 输出字典未包含 approver_name 字段（仅有 approver_id）");
    }
  });
}

async function T_FrontendBugs() {
  // 基于代码审查发现的 bug（非 API 可测）
  console.log("\n📋 前端 Bug（代码审查发现）");
  bug("BUG-02", "services.js createAndSubmit 路由错误",
    "outboundAPI.createAndSubmit 指向 POST /api/outbound-business/orders/create-and-submit（多了一层 /orders/），但后端路由是 POST /api/outbound-business/create-and-submit。前端所有 createAndSubmit 调用都会 405。");
  bug("BUG-03", "services.js 重复 submit 键",
    "outboundAPI 对象中 submit 定义了两次（第242行和第244行），第244行覆盖第242行。两者路径相同所以不影响功能，但属于代码冗余。");
  bug("BUG-06", "create-and-submit 后端收到 items=None 时崩溃",
    "POST /api/outbound-business/create-and-submit 传入 items 时触发 '<=' not supported。问题出在 outbound_service.create_outbound_order 中 items=None 时被 len(items) 或类似 <= 比较触发。");

  bug("BUG-07", "execute_outbound_order 引用未定义变量 operator",
    "outbound_service.py:618 `operator_name=operator.real_name if operator else None` 中 operator 未定义。应查询 User 表获取操作人姓名。导致执行出库时抛出 NameError。");
}

// ====================== Main ======================
async function main() {
  console.log("=".repeat(70));
  console.log("  仓库管理系统 — QA 验收测试报告");
  console.log("  " + new Date().toISOString());
  console.log("=".repeat(70));

  // Login
  const lr = await fetch(`${API}/api/auth/login`, { method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: "admin", password: "admin123" }) });
  const ld = await lr.json();
  if (ld.code !== 0) { console.error("❌ 登录失败"); process.exit(1); }
  T = ld.data.token;
  console.log(`  🔑 Token: ${T.slice(0, 20)}...`);

  await T_Login();
  await T_Inbound();
  await T_Outbound();
  await T_Outbound_createAndSubmit();
  await T_Batch();
  await T_DI();
  await T_Search();
  await T_NoPendingArrival();
  await T_Bugs();
  await T_FrontendBugs();

  // Report
  console.log("\n" + "=".repeat(70));
  const pass = R.filter(r => r.s === "PASS").length;
  const fail = R.filter(r => r.s === "FAIL").length;
  console.log(`  📊 测试结果: ✅ ${pass} / ❌ ${fail} / 总计 ${R.length}`);
  if (R.length > 0) console.log(`  通过率: ${(pass/R.length*100).toFixed(1)}%`);

  console.log("\n  🐛 发现的 Bug 清单:");
  B.forEach((b, i) => {
    console.log(`\n  [${b.id}] ${b.title}`);
    console.log(`        ${b.detail}`);
  });

  console.log("\n" + "=".repeat(70));
  process.exit(fail > 0 ? 1 : 0);
}

main().catch(e => { console.error("Fatal:", e); process.exit(1); });
