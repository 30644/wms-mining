/**
 * 仓库管理系统 — 多角色协同与权限测试 v4
 *
 * 测试策略:
 *  1. 每个角色独立登录，验证权限边界
 *  2. 多角色协同流程（创建→审批→执行→完成）
 *  3. 越权操作应返回 403
 *  4. 验证 permission 配置与实际路由一致性
 */
const API = "http://localhost:8766";
let results = [];

// ==================== 工具函数 ====================

async function login(username, password = "Admin123456") {
  const r = await fetch(`${API}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const d = await r.json();
  if (d.code !== 0) throw new Error(`${username} 登录失败: ${d.message}`);
  return { token: d.data.token, username, role: d.data.role || "unknown" };
}

async function apiPost(token, path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(data.message || `POST ${path} error (${res.status})`);
  return data;
}

async function apiGet(token, path) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(data.message || `GET ${path} error (${res.status})`);
  return data;
}

async function rawAction(token, method, path, body) {
  const opts = { method, headers: { Authorization: `Bearer ${token}` } };
  if (body) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
  const res = await fetch(`${API}${path}`, opts);
  return { status: res.status, data: await res.json() };
}

function test(name, fn) {
  results.push({ name, fn });
}

function assert(cond, msg) { if (!cond) throw new Error(msg || "assertion failed"); }

// ==================== 用户凭证 ====================
const USERS = {
  admin:    { username: "admin",    password: "admin123",    role: "super_admin" },
  leader1:  { username: "leader1",  password: "Admin123456", role: "warehouse_manager" },
  leader2:  { username: "leader2",  password: "Admin123456", role: "warehouse_manager" },
  operator2:{ username: "operator2",password: "Admin123456", role: "warehouse_operator" },
  buyer1:   { username: "buyer1",   password: "Admin123456", role: "procurement_officer" },
  inspector1:{username: "inspector1",password: "Admin123456", role: "receiving_inspector" },
  teamlead1:{ username: "teamlead1",password: "Admin123456", role: "team_leader" },
  emp1:     { username: "emp1",     password: "Admin123456", role: "employee" },
  deptleader1:{username: "deptleader1",password: "Admin123456",role: "department_leader"},
  viewer1:  { username: "viewer1",  password: "Admin123456", role: "viewer" },
  finance1: { username: "finance1", password: "Admin123456", role: "finance" },
};

// ==================== 测试套件 ====================

async function run() {
  console.log("=".repeat(80));
  console.log("  仓库管理系统 — 多角色协同与权限测试 v4");
  console.log("  " + new Date().toISOString());
  console.log("=".repeat(80));

  // ----- 所有用户登录 -----
  const sessions = {};
  for (const [key, cred] of Object.entries(USERS)) {
    const s = await login(cred.username, cred.password);
    sessions[key] = s;
    console.log(`  [LOGIN] ${cred.role.padEnd(22)} ${cred.username}`);
  }
  const A = sessions.admin.token;
  const L1 = sessions.leader1.token;
  const OP = sessions.operator2.token;
  const INSP = sessions.inspector1.token;
  const BUY = sessions.buyer1.token;
  const EMP = sessions.emp1.token;
  const VIEW = sessions.viewer1.token;
  const FIN = sessions.finance1.token;
  const TL = sessions.teamlead1.token;
  const DL = sessions.deptleader1.token;

  console.log("");

  let passed = 0, failed = 0;

  async function runTest(name, fn) {
    try {
      await fn();
      passed++;
      console.log(`  [PASS] ${name}`);
    } catch (e) {
      failed++;
      console.error(`  [FAIL] ${name}: ${e.message}`);
    }
  }

  // ================================================================
  // SECTION 1: 权限边界测试 (Permission Boundary)
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  1. 权限边界测试 — 各角色应只能访问授权的 API");
  console.log("=".repeat(80));

  // 1a. 物资档案查看权限
  await runTest("employee 可查看物资", async () => {
    await apiGet(EMP, "/api/materials?page=1&page_size=3");
  });
  await runTest("viewer 可查看物资", async () => {
    await apiGet(VIEW, "/api/materials?page=1&page_size=3");
  });

  // 1b. 入库创建权限
  const sampleInbound = {
    inbound_type: "procurement", material_id: 1, location_id: 1,
    quantity: 5, supplier: "权限测试", batch_info: "PERM" + Date.now(),
    reason: "权限测试",
  };

  await runTest("operator(warehouse_operator) 可创建入库单", async () => {
    const r = await apiPost(OP, "/api/inbound-business/orders", sampleInbound);
    assert(r.data.status === "draft", `状态=${r.data.status}`);
  });
  await runTest("employee 不可创建入库单 (应 403)", async () => {
    const r = await rawAction(EMP, "POST", "/api/inbound-business/orders", sampleInbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });
  await runTest("viewer 不可创建入库单 (应 403)", async () => {
    const r = await rawAction(VIEW, "POST", "/api/inbound-business/orders", sampleInbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });
  await runTest("buyer(procurement_officer) 不可创建入库单 (应 403)", async () => {
    const r = await rawAction(BUY, "POST", "/api/inbound-business/orders", sampleInbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // 1c. 入库查看权限
  await runTest("viewer 可查看入库单列表", async () => {
    await apiGet(VIEW, "/api/inbound-business/orders?page=1&page_size=3");
  });
  await runTest("finance 可查看入库单列表", async () => {
    await apiGet(FIN, "/api/inbound-business/orders?page=1&page_size=3");
  });
  await runTest("employee 不可查看入库单 (应 403)", async () => {
    const r = await rawAction(EMP, "GET", "/api/inbound-business/orders?page=1&page_size=3");
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // 1d. 出库创建权限
  const sampleOutbound = {
    outbound_type: "requisition",
    items: [{ material_id: 1, quantity: 1, location_id: 1 }],
    recipient_name: "权限测试", recipient_department: "测试部",
    reason: "权限测试", save_as_draft: true,
  };
  await runTest("operator 可创建出库单", async () => {
    const r = await apiPost(OP, "/api/outbound-business/orders", sampleOutbound);
    assert(r.data.status === "draft", `状态=${r.data.status}`);
  });
  await runTest("employee 不可创建出库单 (应 403)", async () => {
    const r = await rawAction(EMP, "POST", "/api/outbound-business/orders", sampleOutbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });
  await runTest("viewer 不可创建出库单 (应 403)", async () => {
    const r = await rawAction(VIEW, "POST", "/api/outbound-business/orders", sampleOutbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // 1e. 出库审批权限
  await runTest("department_leader 可审批出库", async () => {
    // 先创建草稿
    const c = await apiPost(OP, "/api/outbound-business/orders", sampleOutbound);
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/submit`);
    // 以部门领导身份审批
    const r = await apiPost(DL, `/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve", comment: "部门领导审批通过" });
    assert(r.data.status === "approved", `状态=${r.data.status}`);
  });
  await runTest("operator 不可审批出库 (应 403)", async () => {
    const c = await apiPost(OP, "/api/outbound-business/orders", sampleOutbound);
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/submit`);
    const r = await rawAction(OP, "POST", `/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // 1f. 出库执行权限
  await runTest("operator 可执行出库", async () => {
    const c = await apiPost(OP, "/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: 1 }],
      recipient_name: "执行测试", recipient_department: "测试部",
      reason: "执行权限", save_as_draft: true,
    });
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(DL, `/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/execute`);
  });
  await runTest("viewer 不可执行出库 (应 403)", async () => {
    const c = await apiPost(OP, "/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: 1 }],
      recipient_name: "执行拒绝", recipient_department: "测试部",
      reason: "执行拒绝", save_as_draft: true,
    });
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(DL, `/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    const r = await rawAction(VIEW, "POST", `/api/outbound-business/orders/${c.data.id}/execute`);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // 1g. 库存查看权限
  await runTest("viewer 可查看库存", async () => { await apiGet(VIEW, "/api/inventory/query?material_id=1"); });
  await runTest("employee 可查看库存", async () => { await apiGet(EMP, "/api/inventory/query?material_id=1"); });
  await runTest("finance 可查看库存", async () => { await apiGet(FIN, "/api/inventory/query?material_id=1"); });

  // ================================================================
  // SECTION 2: 入库协同流程
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  2. 入库协同流程 — operator(创建) → inspector(验收) → operator(上架) → leader(入库审核)");
  console.log("=".repeat(80));

  let inboundOid = null;
  await runTest("[协同] operator 创建并提交入库单", async () => {
    const r = await apiPost(OP, "/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 20, supplier: "协同测试供应商", batch_info: "COOP" + Date.now(),
      reason: "多角色协同测试",
    });
    assert(r.data.status === "draft", `创建状态=${r.data.status}`);
    inboundOid = r.data.id;
    const s = await apiPost(OP, `/api/inbound-business/orders/${inboundOid}/submit`, {});
    assert(s.data.status === "pending_review", `提交后状态=${s.data.status}`);
  });

  await runTest("[协同] inspector(receiving_inspector) 验收通过", async () => {
    const r = await apiPost(INSP, `/api/inbound-business/orders/${inboundOid}/receiving-review`, {
      action: "approve", comment: "inspector验收合格",
    });
    assert(r.data.status === "approved", `验收后状态=${r.data.status}`);
  });

  // Note: inspector has inbound:confirm now (fix applied), so they CAN do warehouse-confirm
  // This is intentional - receiving_inspector can confirm after review

  await runTest("[协同] operator 执行仓库确认", async () => {
    const r = await apiPost(OP, `/api/inbound-business/orders/${inboundOid}/warehouse-confirm`, {
      location_id: 1, comment: "已上架A区",
    });
    assert(r.data.status === "pending_inbound_review", `确认后状态=${r.data.status}`);
  });

  await runTest("[协同] leader(warehouse_manager) 执行入库审核", async () => {
    const r = await apiPost(L1, `/api/inbound-business/orders/${inboundOid}/inbound-review`, {
      action: "approve", comment: "入库数据核实无误",
    });
    assert(r.data.status === "completed", `入库审核后状态=${r.data.status}`);
  });

  await runTest("[协同] 验证入库单最终状态为 completed", async () => {
    const r = await apiGet(OP, `/api/inbound-business/orders/${inboundOid}`);
    assert(r.data.status === "completed", `最终状态=${r.data.status}`);
    assert(r.data.supplier === "协同测试供应商", "供应商信息丢失");
  });

  // ================================================================
  // SECTION 3: 出库协同流程
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  3. 出库协同流程 — operator(创建) → dept_leader(审批) → operator(执行)");
  console.log("=".repeat(80));

  let outboundOid = null;
  await runTest("[协同] operator 创建出库草稿", async () => {
    const r = await apiPost(OP, "/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 2, location_id: 1 }],
      recipient_name: "协同领用", recipient_department: "采矿部",
      reason: "多角色协同出库", save_as_draft: true,
    });
    assert(r.data.status === "draft", `状态=${r.data.status}`);
    outboundOid = r.data.id;
  });

  await runTest("[协同] operator 提交审核", async () => {
    const r = await apiPost(OP, `/api/outbound-business/orders/${outboundOid}/submit`);
    assert(r.data.status === "pending_approval", `提交后状态=${r.data.status}`);
  });

  await runTest("[协同] dept_leader (department_leader) 审批通过", async () => {
    const r = await apiPost(DL, `/api/outbound-business/orders/${outboundOid}/approve`, {
      action: "approve", comment: "部门领导同意出库",
    });
    assert(r.data.status === "approved", `审批后状态=${r.data.status}`);
    assert(r.data.approver_name, "审批人姓名缺失");
  });

  await runTest("[协同] employee 不可审批 (应 403)", async () => {
    const r = await rawAction(EMP, "POST", `/api/outbound-business/orders/${outboundOid}/approve`, { action: "approve" });
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  await runTest("[协同] operator 执行出库", async () => {
    const r = await apiPost(OP, `/api/outbound-business/orders/${outboundOid}/execute`);
    assert(r.data.status === "out_of_stock", `执行后状态=${r.data.status}`);
  });

  await runTest("[协同] 验证出库单状态 + 领用人信息", async () => {
    const r = await apiGet(OP, `/api/outbound-business/orders/${outboundOid}`);
    assert(r.data.status === "out_of_stock", "状态非 out_of_stock");
    assert(r.data.recipient_name === "协同领用", "领用人信息丢失");
    assert(r.data.approver_name, "审批人信息丢失");
  });

  // ================================================================
  // SECTION 4: 多角色出库拒绝流程
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  4. 审批拒绝流程 — operator(创建) → dept_leader(驳回)");
  console.log("=".repeat(80));

  await runTest("[拒绝] operator 创建并提交出库", async () => {
    const c = await apiPost(OP, "/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: 1 }],
      recipient_name: "驳回测试", recipient_department: "测试部",
      reason: "测试驳回", save_as_draft: true,
    });
    await apiPost(OP, `/api/outbound-business/orders/${c.data.id}/submit`);
    const r = await apiPost(DL, `/api/outbound-business/orders/${c.data.id}/approve`, {
      action: "reject", comment: "部门领导驳回：库存暂不满足",
    });
    assert(r.data.status === "rejected", `驳回后状态=${r.data.status}`);
  });

  // ================================================================
  // SECTION 5: team_leader 验证
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  5. team_leader 权限验证");
  console.log("=".repeat(80));

  await runTest("team_leader 可查看物资", async () => { await apiGet(TL, "/api/materials?page=1&page_size=3"); });
  await runTest("team_leader 不可创建入库 (应 403)", async () => {
    const r = await rawAction(TL, "POST", "/api/inbound-business/orders", sampleInbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });
  await runTest("team_leader 不可创建出库 (应 403)", async () => {
    const r = await rawAction(TL, "POST", "/api/outbound-business/orders", sampleOutbound);
    assert(r.status === 403, `应为 403 实际 ${r.status}`);
  });

  // ================================================================
  // SECTION 6: warehouse_manager 完整权限验证
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  6. warehouse_manager 完整权限 — 可执行全流程");
  console.log("=".repeat(80));

  await runTest("warehouse_manager 创建并执行入库 (不含验收环节)", async () => {
    // warehouse_manager 可以创建、提交、仓库确认、入库审核
    // 但 receiving-review 需要 receiving_inspector 角色
    const r = await apiPost(L1, "/api/inbound-business/orders", {
      inbound_type: "procurement", material_id: 1, location_id: 1,
      quantity: 8, supplier: "领导测试", batch_info: "LDR" + Date.now(),
      reason: "warehouse_manager 全流程",
    });
    const oid = r.data.id;
    await apiPost(L1, `/api/inbound-business/orders/${oid}/submit`, {});
    // 请 inspector 做验收
    assert((await apiPost(INSP, `/api/inbound-business/orders/${oid}/receiving-review`, { action: "approve" })).data.status === "approved");
    assert((await apiPost(L1, `/api/inbound-business/orders/${oid}/warehouse-confirm`, { location_id: 1 })).data.status === "pending_inbound_review");
    assert((await apiPost(L1, `/api/inbound-business/orders/${oid}/inbound-review`, { action: "approve" })).data.status === "completed");
  });

  await runTest("warehouse_manager 创建并执行出库", async () => {
    const c = await apiPost(L1, "/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: 1 }],
      recipient_name: "领导出库", recipient_department: "管理部",
      reason: "manager 全流程", save_as_draft: true,
    });
    await apiPost(L1, `/api/outbound-business/orders/${c.data.id}/submit`);
    await apiPost(L1, `/api/outbound-business/orders/${c.data.id}/approve`, { action: "approve" });
    assert((await apiPost(L1, `/api/outbound-business/orders/${c.data.id}/execute`)).data.status === "out_of_stock");
  });

  // ================================================================
  // SECTION 8: approval 跨角色审批中心验证
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  8. 审批中心 — 不同角色查看待审批");
  console.log("=".repeat(80));

  await runTest("warehouse_manager 可查看待审批", async () => {
    const r = await apiGet(L1, "/api/approval/pending?page=1&page_size=20");
    assert(r.data !== undefined, "无数据");
  });
  await runTest("department_leader 可查看待审批", async () => {
    const r = await apiGet(DL, "/api/approval/pending?page=1&page_size=20");
    assert(r.data !== undefined, "无数据");
  });

  // ================================================================
  // SECTION 9: disabled user 拒绝访问
  // ================================================================
  console.log("\n" + "=".repeat(80));
  console.log("  9. 禁用用户验证 — operator1 (is_active=false) 应拒绝登录");
  console.log("=".repeat(80));

  await runTest("operator1 (已禁用) 登录应失败", async () => {
    const r = await fetch(`${API}/api/auth/login`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "operator1", password: "Admin123456" }),
    });
    const d = await r.json();
    assert(d.code !== 0, `禁用用户不应登录成功 (code=${d.code})`);
  });

  // ================================================================
  // FINAL REPORT
  // ================================================================
  const total = passed + failed;
  console.log("\n" + "=".repeat(80));
  console.log(`  测试报告:  PASS ${passed} / FAIL ${failed} / Total ${total}`);
  console.log(`  通过率: ${(passed / total * 100).toFixed(1)}%`);
  console.log("=".repeat(80));
  process.exit(failed > 0 ? 1 : 0);
}

run().catch(e => { console.error("Fatal:", e); process.exit(1); });
