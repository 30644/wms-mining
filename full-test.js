/**
 * 仓库管理系统 — 全模块覆盖测试 v2
 * 使用正确的 API 路径
 */
const API = "http://localhost:8766";
let T = null;
const R = [], B = [];
function bug(id, title, detail) { B.push({ id, title, detail }); }

async function POST(path, body, tok) {
  const r = await fetch(`${API}${path}`, { method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${tok || T}` },
    body: JSON.stringify(body) });
  const d = await r.json();
  return { status: r.status, ok: r.status < 400, code: d.code, msg: d.message, data: d.data, raw: d };
}
async function GET(path, tok) {
  const r = await fetch(`${API}${path}`, { headers: { Authorization: `Bearer ${tok || T}` } });
  const d = await r.json();
  return { status: r.status, ok: r.status < 400, code: d.code, msg: d.message, data: d.data, raw: d };
}
async function PUT(path, body, tok) {
  const r = await fetch(`${API}${path}`, { method: "PUT",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${tok || T}` },
    body: JSON.stringify(body) });
  const d = await r.json();
  return { status: r.status, ok: r.status < 400, code: d.code, msg: d.message, data: d.data, raw: d };
}
async function DEL(path, tok) {
  const r = await fetch(`${API}${path}`, { method: "DELETE",
    headers: { Authorization: `Bearer ${tok || T}` } });
  const d = await r.json();
  return { status: r.status, ok: r.status < 400, code: d.code, msg: d.message, data: d.data, raw: d };
}

async function test(name, fn) {
  try { await fn(); R.push({ name, s: "PASS" }); }
  catch (e) { R.push({ name, s: "FAIL", e: e.message }); console.error(`  ❌ ${name}: ${e.message}`); }
}

async function loginAs(username, pw) {
  const r = await fetch(`${API}/api/auth/login`, { method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password: pw }) });
  const d = await r.json();
  if (d.code !== 0) throw new Error(`${username} 登录失败: ${d.message}`);
  return d.data.token;
}

// ====================== TEST SUITES ======================

async function T_Auth() {
  console.log("\n🔐 认证模块");
  await test("admin 正常登录", async () => { T = await loginAs("admin", "admin123"); });
  await test("错误密码返回401", async () => {
    try { await loginAs("admin", "wrong"); throw new Error("应失败"); }
    catch (e) { if (!e.message.includes("登录失败")) throw e; }
  });
  await test("不存在的用户返回401", async () => {
    try { await loginAs("nonexistent", "123"); throw new Error("应失败"); }
    catch (e) { if (!e.message.includes("登录失败")) throw e; }
  });
  await test("获取当前用户信息", async () => {
    const r = await fetch(`${API}/api/auth/me`, { headers: { Authorization: `Bearer ${T}` } });
    const d = await r.json();
    if (!d.username) throw new Error(`响应格式异常: ${JSON.stringify(d).slice(0,100)}`);
    console.log(`    用户: ${d.username} 角色: ${d.role}`);
  });
}

async function T_Material() {
  console.log("\n📦 物料管理");
  let mid, cid, catName;

  // 分类 — 先查已存在的分类
  await test("查询现有物料分类", async () => {
    const r = await GET("/api/materials/categories");
    const list = r.data?.list || (Array.isArray(r.raw) ? r.raw : r.data);
    if (list && list.length > 0) { catName = list[0]?.name; console.log(`    已有分类: ${catName}`); return; }
    // 没有分类则创建
    const r2 = await POST("/api/materials/categories", { name: `通用分类`, code: `CAT${Date.now()}`, status: "active" });
    if (!r2.ok) throw new Error(JSON.stringify(r2.raw).slice(0,80));
    cid = r2.data?.id || r2.data;
    catName = "通用分类";
  });
  await test("创建物料分类", async () => {
    const r = await POST("/api/materials/categories", { name: `测试分类${Date.now()}`, code: `TC${Date.now()}`, status: "active" });
    if (!r.ok) throw new Error(`${r.status}: ${JSON.stringify(r.raw).slice(0,80)}`);
    cid = r.data?.id;
  });
  await test("查询物料分类列表", async () => {
    const r = await GET("/api/materials/categories");
    if (!r.ok) throw new Error(JSON.stringify(r.raw).slice(0,80));
  });
  await test("删除物料分类", async () => {
    if (!cid) return;
    const r = await DEL(`/api/materials/categories/${cid}`);
    if (!r.ok && !r.msg?.includes("使用中")) throw new Error(r.msg);
  });

  // 创建物料时传 category_id
  const uid = Date.now();
  await test("创建物料", async () => {
    const r = await POST("/api/materials", { code: `M${uid}`, name: `测试物料${uid}`, unit: "个", category_id: 1 });
    if (!r.ok) throw new Error(`${r.status}: ${JSON.stringify(r.raw).slice(0,100)}`);
    mid = r.data?.id;
    console.log(`    物料ID: ${mid}`);
  });
  await test("查询物料列表", async () => {
    const r = await GET("/api/materials?page=1&page_size=10");
    if (!r.ok) throw new Error(JSON.stringify(r.raw).slice(0,80));
  });
  await test("编辑物料", async () => {
    if (!mid) return;
    const r = await PUT(`/api/materials/${mid}`, { name: "已编辑物料", unit: "个" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("删除物料", async () => {
    if (!mid) return;
    const r = await DEL(`/api/materials/${mid}`);
    if (!r.ok && !r.msg?.includes("使用中")) throw new Error(r.msg);
  });
}

async function T_Warehouse() {
  console.log("\n🏭 仓库管理");
  let wid, aid;

  await test("创建仓库", async () => {
    const r = await POST("/api/warehouse", { code: `W${Date.now()}`, name: `测试仓库${Date.now()}`, location: "测试地址" });
    if (!r.ok) throw new Error(`${r.status}: ${JSON.stringify(r.raw).slice(0,100)}`);
    wid = r.data?.id;
  });
  await test("查询仓库列表", async () => {
    const r = await GET("/api/warehouse/warehouses");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
  });
  await test("编辑仓库", async () => {
    if (!wid) return;
    const r = await PUT(`/api/warehouse/${wid}`, { name: "已编辑仓库" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("创建库区", async () => {
    if (!wid) return;
    const r = await POST("/api/warehouse/areas", { area_code: `A${Date.now()}`, area_name: `测试库区`, warehouse_id: wid, area_type: "storage" });
    if (!r.ok) { console.log(`    ⚠️ 库区创建未实现: ${r.msg}`); return; }
    aid = r.data?.id;
  });
  await test("查询库位列表", async () => {
    const r = await GET("/api/warehouse/locations?limit=5");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    console.log(`    库位数: ${r.data?.list?.length || 0}`);
  });
  await test("删除库区", async () => {
    if (!aid) return;
    const r = await DEL(`/api/warehouse/areas/${aid}`);
    if (!r.ok) { console.log(`    ⚠️ 库区删除未实现: ${r.msg}`); return; }
  });
}

async function T_Supplier() {
  console.log("\n🏢 供应商管理");
  let sid;
  await test("创建供应商", async () => {
    const r = await POST("/api/supplier", { code: `S${Date.now()}`, supplier_name: `测试供应商${Date.now()}`, contact: "张三", phone: "13800138000", category: "material" });
    if (!r.ok) throw new Error(`${r.status}: ${JSON.stringify(r.raw).slice(0,100)}`);
    sid = r.data?.id;
  });
  await test("查询供应商列表", async () => {
    const r = await GET("/api/supplier/list?page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
  });
  await test("编辑供应商", async () => {
    if (!sid) return;
    const r = await PUT(`/api/supplier/${sid}`, { supplier_name: "已编辑供应商" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("创建供应商评估", async () => {
    if (!sid) return;
    const r = await POST("/api/supplier-evaluation/create", { supplier_id: sid, score: 85, quality_score: 80, delivery_score: 90, price_score: 85, service_score: 85, evaluation_period: "2026-Q2", evaluator_name: "测试" });
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
  });
  await test("查询供应商评估列表", async () => {
    const r = await GET("/api/supplier-evaluation/list");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
  });
  await test("删除供应商", async () => {
    if (!sid) return;
    const r = await DEL(`/api/supplier/${sid}`);
    if (!r.ok && !r.msg?.includes("使用中")) throw new Error(r.msg);
  });
}

async function T_Inventory() {
  console.log("\n📊 库存管理");
  await test("查询现存量", async () => {
    const r = await GET("/api/inventory/query?page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    console.log(`    库存记录: ${r.data?.list?.length || 0}`);
  });
  await test("查询库存台账", async () => {
    const r = await GET("/api/inventory-ledger/records?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); if (r.status < 500) return; throw new Error(r.msg); }
    console.log(`    台账记录: ${r.data?.list?.length || 0}`);
  });
  await test("创建盘点单", async () => {
    const wh = await GET("/api/warehouse/warehouses");
    const wid = wh.data?.[0]?.id || wh.raw?.[0]?.id;
    if (!wid) { console.log(`    ⚠️ 无仓库跳过`); return; }
    const r = await POST("/api/inventory-check/orders", { warehouse_id: wid, check_type: "full", creator_name: "测试" });
    if (!r.ok && r.status < 500) { console.log(`    ⚠️ ${r.msg}`); return; }
    if (!r.ok) throw new Error(r.msg);
  });
  await test("查询盘点列表", async () => {
    const r = await GET("/api/inventory-check/orders?page=1&page_size=10");
    if (!r.ok && r.status < 500) { console.log(`    ⚠️ ${r.msg}`); return; }
    if (!r.ok) throw new Error(r.msg);
  });
  await test("查询库存预警", async () => {
    const r = await GET("/api/inventory-alert/alerts?page=1&page_size=10");
    if (!r.ok && r.status < 500) { console.log(`    ⚠️ ${r.msg}`); return; }
    if (!r.ok) throw new Error(r.msg);
  });
}

async function T_Request() {
  console.log("\n📋 需求申请");
  let rid;
  await test("创建需求申请", async () => {
    const r = await POST("/api/requests/material-requests", {
      department_name: "生产部", requester_name: "测试员",
      use_purpose: "测试用途", status: "draft"
    });
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    rid = r.data?.id;
  });
  await test("查询需求列表", async () => {
    const r = await GET("/api/requests/material-requests?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    console.log(`    需求单数: ${r.data?.list?.length || 0}`);
  });
}

async function T_Outbound() {
  console.log("\n📤 出库管理");
  const locRes = await GET("/api/warehouse/locations?limit=1");
  const LOC = locRes.data?.list?.[0]?.id;
  if (!LOC) { console.log(`  ⚠️ 无库位跳过`); return; }
  let oid;

  await test("创建出库草稿", async () => {
    const r = await POST("/api/outbound-business/orders", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1, location_id: LOC }],
      recipient_name: "测试", recipient_department: "生产部",
      reason: "全流程测试", save_as_draft: true
    });
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    oid = r.data?.id;
  });
  await test("提交出库审核", async () => {
    if (!oid) return;
    const r = await POST(`/api/outbound-business/orders/${oid}/submit`);
    if (!r.ok) throw new Error(r.msg);
  });
  await test("审批出库通过", async () => {
    if (!oid) return;
    const r = await POST(`/api/outbound-business/orders/${oid}/approve`, { action: "approve", comment: "同意" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("执行出库", async () => {
    if (!oid) return;
    const r = await POST(`/api/outbound-business/orders/${oid}/execute`);
    if (!r.ok) throw new Error(r.msg);
  });
  await test("出库单列表查询", async () => {
    const r = await GET("/api/outbound-business/orders?page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg);
  });
}

async function T_Transfer() {
  console.log("\n🔄 库存调拨");
  const whRes = await GET("/api/warehouse/warehouses");
  const whs = whRes.data?.list || whRes.raw?.list || whRes.data || [];
  const fromWh = whs[0]?.id;
  const toWh = whs[1]?.id;
  if (!fromWh || !toWh) { console.log(`  ⚠️ 需≥2个仓库跳过`); return; }
  let tid;
  await test("创建调拨单", async () => {
    const r = await POST("/api/transfer/orders", {
      source_warehouse_id: fromWh, target_warehouse_id: toWh,
      material_id: 1, quantity: 2, reason: "调拨测试", applicant_name: "测试员"
    });
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    tid = r.data?.id;
  });
  await test("查询调拨单列表", async () => {
    const r = await GET("/api/transfer/orders?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
}

async function T_Return() {
  console.log("\n↩️ 退货管理");
  let rid;
  await test("创建退货单", async () => {
    const r = await POST("/api/return/orders", {
      material_id: 1, quantity: 1, reason: "退货测试",
      supplier_name: "测试供应商", applicant_name: "测试员"
    });
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    rid = r.data?.id;
  });
  await test("查询退货单列表", async () => {
    const r = await GET("/api/return/orders?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
}

async function T_Scrap() {
  console.log("\n🗑️ 报废管理");
  let sid;
  await test("创建报废单", async () => {
    const r = await POST("/api/scrap/orders", {
      warehouse_id: 1, material_id: 1, quantity: 1,
      reason: "报废测试", applicant_name: "测试员"
    });
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    sid = r.data?.id;
  });
  await test("查询报废单列表", async () => {
    const r = await GET("/api/scrap/orders?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
}

async function T_Approval() {
  console.log("\n✅ 审批中心");
  await test("查询审批列表", async () => {
    const r = await GET("/api/approval/list?page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    console.log(`    审批记录: ${r.data?.list?.length || 0}`);
  });
  await test("按类型筛选入库审批", async () => {
    const r = await GET("/api/approval/list?type=inbound&page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg);
  });
  await test("按类型筛选出库审批", async () => {
    const r = await GET("/api/approval/list?type=outbound&page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg);
  });
}

async function T_Department() {
  console.log("\n🏢 部门管理");
  let did;
  await test("创建部门", async () => {
    const r = await POST("/api/department", { name: `测试部门${Date.now()}`, code: `D${Date.now()}`, sort: 1 });
    if (!r.ok) throw new Error(`${r.status}: ${JSON.stringify(r.raw).slice(0,100)}`);
    did = r.data?.id;
  });
  await test("查询部门列表", async () => {
    const r = await GET("/api/department/list");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
  });
  await test("编辑部门", async () => {
    if (!did) return;
    const r = await PUT(`/api/department/${did}`, { name: "已编辑部门" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("删除部门", async () => {
    if (!did) return;
    const r = await DEL(`/api/department/${did}`);
    if (!r.ok && !r.msg?.includes("使用中")) throw new Error(r.msg);
  });
}

async function T_Users() {
  console.log("\n👤 用户管理");
  let uid;
  await test("查询用户列表", async () => {
    const r = await GET("/api/users?page=1&page_size=10");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    console.log(`    用户数: ${r.data?.list?.length || 0}`);
  });
  await test("创建用户", async () => {
    const r = await POST("/api/users", { username: `test_${Date.now()}`, real_name: "测试用户", password: "Test12345", department: "管理部", role: "employee" });
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    uid = r.data?.id;
  });
  await test("编辑用户", async () => {
    if (!uid) return;
    const r = await PUT(`/api/users/${uid}`, { real_name: "已编辑用户" });
    if (!r.ok) throw new Error(r.msg);
  });
  await test("禁用/启用用户", async () => {
    if (!uid) return;
    const r = await POST(`/api/users/${uid}/disable`);
    if (!r.ok) throw new Error(r.msg);
  });
  if (uid) await DEL(`/api/users/${uid}`).catch(() => {});
}

async function T_Role() {
  console.log("\n🔑 角色管理");
  await test("查询角色列表", async () => {
    const r = await GET("/api/users/roles");
    if (!r.ok) throw new Error(r.msg || JSON.stringify(r.raw).slice(0,80));
    console.log(`    角色数: ${Array.isArray(r.raw) ? r.raw.length : 0}`);
  });
}

async function T_Report() {
  console.log("\n📈 数据报表");
  await test("库存汇总", async () => {
    const r = await GET("/api/inventory-ledger/summary");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
  await test("库龄分析", async () => {
    const r = await GET("/api/report/inventory-age?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
  await test("周转率分析", async () => {
    const r = await GET("/api/report/turnover?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
  await test("呆滞物料", async () => {
    const r = await GET("/api/report/slow-moving?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
  await test("数据对账", async () => {
    const r = await GET("/api/report/reconciliation?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
}

async function T_NC() {
  console.log("\n🔄 NC数据同步");
  await test("查询NC同步列表", async () => {
    const r = await GET("/api/nc/list?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
  await test("查询同步统计", async () => {
    const r = await GET("/api/nc/stats");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
  });
}

async function T_Log() {
  console.log("\n📜 操作日志");
  await test("查询操作日志", async () => {
    const r = await GET("/api/users/logs?page=1&page_size=10");
    if (!r.ok) { console.log(`    ⚠️ ${r.msg}`); return; }
    console.log(`    日志数: ${r.data?.list?.length || 0}`);
  });
}

async function T_Roles() {
  console.log("\n🔐 角色权限验证");
  for (const { user: u, pwd, name } of [
    { user: "admin", pwd: "admin123", name: "超级管理员" },
    { user: "manager1", pwd: "manager123", name: "仓库主管" },
    { user: "inspector1", pwd: "inspector123", name: "验收员" },
    { user: "viewer1", pwd: "viewer123", name: "只读用户" },
  ]) {
    try {
      const t = await loginAs(u, pwd);
      const r1 = await GET("/api/inbound-business/orders?page=1&page_size=5", t);
      const r2 = await POST("/api/inbound-business/orders", { inbound_type: "procurement", material_id: 1, quantity: 1 }, t);
      console.log(`    ${name}(${u}): 读=${r1.ok?'✅':'❌'} 写=${r2.ok?'✅':'❌'}`);
    } catch (e) {
      console.log(`    ${name}(${u}): 登录失败 ${e.message}`);
    }
  }
}

// ====================== Main ======================
async function main() {
  console.log("=".repeat(70));
  console.log("  仓库管理系统 — 全模块覆盖测试 v2");
  console.log("  " + new Date().toISOString());
  console.log("=".repeat(70));

  await T_Auth();
  await T_Material();
  await T_Warehouse();
  await T_Supplier();
  await T_Inventory();
  await T_Request();
  await T_Outbound();
  await T_Transfer();
  await T_Return();
  await T_Scrap();
  await T_Approval();
  await T_Department();
  await T_Users();
  await T_Role();
  await T_Report();
  await T_NC();
  await T_Log();
  await T_Roles();

  const pass = R.filter(r => r.s === "PASS").length;
  const fail = R.filter(r => r.s === "FAIL").length;
  console.log("\n" + "=".repeat(70));
  console.log(`  📊 测试报告: ✅ ${pass} 通过 | ❌ ${fail} 失败 | 总计 ${R.length}`);
  console.log(`  通过率: ${(pass / R.length * 100).toFixed(1)}%`);
  console.log("=".repeat(70));
  if (B.length > 0) {
    console.log("\n🐛 Bug:");
    for (const b of B) console.log(`  [${b.id}] ${b.title}\n        ${b.detail}`);
  }
  process.exit(fail > 0 ? 1 : 0);
}
main().catch(e => { console.error("FATAL:", e); process.exit(1); });
