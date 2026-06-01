/**
 * 仓库管理系统 E2E 自动化测试
 * 使用 Playwright 模拟真实用户操作
 * 编写者: 自动化测试工程师
 * 日期: 2026-05-20
 */
const { chromium } = require("playwright");

const BASE = "http://localhost:8080";
const API = "http://localhost:8766";

let token = null;
let browser, page;

// ==================== 辅助函数 ====================
async function apiLogin() {
  const res = await fetch(`${API}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: "admin", password: "admin123" }),
  });
  const data = await res.json();
  token = data.data.token;
  console.log("[API] 登录成功 token=" + token.slice(0, 20) + "...");
}

async function apiPost(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(`API ${path} 失败: ${data.message}`);
  return data;
}

async function apiGet(path) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await res.json();
  if (data.code !== 0) throw new Error(`API GET ${path} 失败: ${data.message}`);
  return data;
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

let testPassed = 0;
let testFailed = 0;

async function assert(condition, msg) {
  if (condition) {
    testPassed++;
    console.log(`  ✅ ${msg}`);
  } else {
    testFailed++;
    console.error(`  ❌ ${msg}`);
  }
}

// ==================== UI 测试用例 ====================

async function testLogin() {
  console.log("\n📋 测试: 用户登录");
  await page.goto(`${BASE}/login`);
  await page.waitForSelector('input', { timeout: 10000 });
  await sleep(1000);

  // 输入登录凭证
  const inputs = page.locator('input');
  const count = await inputs.count();
  await assert(count >= 2, `找到 ${count} 个输入框`);

  await inputs.nth(0).fill('admin');
  await inputs.nth(1).fill('admin123');

  // 点击登录按钮
  await page.locator('button').filter({ hasText: /登录/ }).first().click();
  await page.waitForURL('**/dashboard', { timeout: 15000 }).catch(() => {});
  await sleep(2000);

  const url = page.url();
  const loginSuccess = url.includes('dashboard') || !url.includes('login');
  await assert(loginSuccess, `登录后页面: ${url}`);
}

async function testSidebarAndNavigation() {
  console.log("\n📋 测试: 侧边栏导航");
  await sleep(1000);

  // 检查侧边栏菜单
  const menuItems = page.locator('.el-menu-item, .el-sub-menu__title');
  const menuCount = await menuItems.count();
  await assert(menuCount > 0, `侧边栏菜单项: ${menuCount}`);

  // 尝试导航到出库管理
  const outboundLinks = page.locator('a, .el-menu-item, span').filter({ hasText: /出库/ });
  const outboundCount = await outboundLinks.count();
  await assert(outboundCount > 0, `找到"出库"相关导航项: ${outboundCount}`);

  await page.screenshot({ path: "e2e-dashboard.png", fullPage: true });
  console.log("  📸 截图: e2e-dashboard.png");
}

async function testOutboundList() {
  console.log("\n📋 测试: 出库单列表");
  await page.goto(`${BASE}/outbound`);
  await page.waitForTimeout(2000);

  // 检查表格
  const table = page.locator('.el-table');
  const tableVisible = await table.isVisible().catch(() => false);
  await assert(tableVisible, "出库单列表表格已加载");

  // 检查搜索表单
  const searchBtn = page.locator('button').filter({ hasText: '搜索' });
  await assert(await searchBtn.isVisible().catch(() => false), "搜索按钮可见");

  // 检查新增出库按钮
  const addBtn = page.locator('button').filter({ hasText: '新增出库' });
  await assert(await addBtn.isVisible().catch(() => false), "新增出库按钮可见");

  await page.screenshot({ path: "e2e-outbound-list.png", fullPage: true });
  console.log("  📸 截图: e2e-outbound-list.png");
}

async function testInboundList() {
  console.log("\n📋 测试: 入库单列表");
  await page.goto(`${BASE}/inbound`);
  await page.waitForTimeout(2000);

  // 检查表格
  const table = page.locator('.el-table');
  const tableVisible = await table.isVisible().catch(() => false);
  await assert(tableVisible, "入库单列表表格已加载");

  // 确认没有 pending_arrival 相关 UI 元素
  const pendingArrivalText = page.locator('text=待确认到货');
  const hasPendingArrival = await pendingArrivalText.isVisible().catch(() => false);
  await assert(!hasPendingArrival, "待确认到货已从入库列表移除");

  // 检查筛选 Tab（不应包含待确认到货）
  const tabs = page.locator('.el-radio-button');
  const tabCount = await tabs.count();
  console.log(`  筛选Tab数量: ${tabCount}`);

  await page.screenshot({ path: "e2e-inbound-list.png", fullPage: true });
  console.log("  📸 截图: e2e-inbound-list.png");
}

// ==================== API 级测试 ====================

async function testInboundFullFlow() {
  console.log("\n📋 测试: 入库单全流程状态流转");

  // 1. 创建入库单（草稿）
  const createRes = await apiPost("/api/inbound-business/orders", {
    inbound_type: "procurement",
    material_id: 1,
    location_id: 1,
    quantity: 10,
    supplier: "自动化测试供应商",
    batch_info: "E2E-BATCH-001",
    reason: "E2E自动化测试-入库",
  });
  await assert(createRes.data.status === "draft", `创建入库单 draft，单号: ${createRes.data.inbound_no}`);
  const orderId = createRes.data.id;

  // 2. 提交审核（draft → pending_review）
  const submitRes = await apiPost(`/api/inbound-business/orders/${orderId}/submit`, {});
  await assert(submitRes.data.status === "pending_review", "提交审核 → pending_review");

  // 3. 验收审核（pending_review → approved）
  const reviewRes = await apiPost(`/api/inbound-business/orders/${orderId}/receiving-review`, {
    action: "approve",
    comment: "E2E测试通过",
  });
  await assert(reviewRes.data.status === "approved", "验收通过 → approved");

  // 4. 执行入库（approved → completed）
  const execRes = await apiPost(`/api/inbound-business/orders/${orderId}/warehouse-confirm`, {
    location_id: 1,
    comment: "已上架E2E测试",
  });
  await assert(execRes.data.status === "completed", "执行入库 → completed");

  // 5. 验证库存
  const invRes = await apiGet(`/api/inventory/query?material_id=1`);
  console.log(`  📊 物料1库存信息查询完成`);
}

async function testOutboundFullFlow() {
  console.log("\n📋 测试: 出库单全流程状态流转");

  const materialsRes = await apiGet("/api/materials?page=1&page_size=5");
  const materials = materialsRes.data.list || [];
  if (materials.length === 0) {
    console.log("  ⚠️ 无物料可测试出库，跳过");
    return;
  }
  const materialId = materials[0].id;
  console.log(`  使用物料: ${materials[0].material_name || materials[0].name} (ID: ${materialId})`);

  // 获取库位
  const locRes = await apiGet("/api/warehouse/locations?limit=10");
  const locations = locRes.data.list || locRes.data || [];
  const locationId = locations.length > 0 ? locations[0].id : null;

  // 1. 创建出库草稿
  const createRes = await apiPost("/api/outbound-business/orders", {
    outbound_type: "requisition",
    items: [{ material_id: materialId, quantity: 2, location_id: locationId }],
    recipient_name: "E2E测试员",
    recipient_department: "E2E测试部",
    reason: "E2E自动化测试-出库",
    save_as_draft: true,
  });
  await assert(createRes.data.status === "draft", `创建出库草稿 draft，单号: ${createRes.data.outbound_no}`);
  const orderId = createRes.data.id;

  // 2. 提交审核（draft → pending_approval）
  const submitRes = await apiPost(`/api/outbound-business/orders/${orderId}/submit`);
  await assert(submitRes.data.status === "pending_approval", "提交审核 → pending_approval");

  // 3. 审批通过（pending_approval → approved）
  const approveRes = await apiPost(`/api/outbound-business/orders/${orderId}/approve`, {
    action: "approve",
    comment: "E2E同意出库",
  });
  await assert(approveRes.data.status === "approved", "审批通过 → approved");

  // 4. 执行出库（approved → out_of_stock）
  const execRes = await apiPost(`/api/outbound-business/orders/${orderId}/execute`);
  await assert(execRes.data.status === "out_of_stock", "执行出库 → out_of_stock");

  // 5. 验证出库单详情含领用人信息
  const detailRes = await apiGet(`/api/outbound-business/orders/${orderId}`);
  await assert(detailRes.data.recipient_name === "E2E测试员", "领用人姓名正确");
  await assert(detailRes.data.recipient_department === "E2E测试部", "领用部门正确");
}

async function testOutboundSaveVsSubmit() {
  console.log("\n📋 测试: 出库单保存 vs 提交审核");
  const materialId = (await apiGet("/api/materials?page=1&page_size=1")).data.list[0].id;

  // 测试保存（草稿）
  const draftRes = await apiPost("/api/outbound-business/orders", {
    outbound_type: "requisition",
    items: [{ material_id: materialId, quantity: 1 }],
    recipient_name: "保存测试",
    recipient_department: "测试部",
    reason: "保存测试不提交",
    save_as_draft: true,
  });
  await assert(draftRes.data.status === "draft", "保存为草稿成功");

  // 测试直接创建并提交
  const submitRes = await apiPost("/api/outbound-business/orders/create-and-submit", {
    outbound_type: "requisition",
    items: [{ material_id: materialId, quantity: 1 }],
    recipient_name: "提交测试",
    recipient_department: "测试部",
    reason: "提交测试直达审核",
    save_as_draft: false,
  });
  await assert(submitRes.data.status === "pending_approval", "创建并提交 → pending_approval（跳过草稿阶段）");
}

async function testOutboundBatchExecute() {
  console.log("\n📋 测试: 出库单批量执行");

  const materialId = (await apiGet("/api/materials?page=1&page_size=1")).data.list[0].id;

  // 创建 N 个已批准的出库单
  const N = 3;
  const ids = [];
  for (let i = 0; i < N; i++) {
    const res = await apiPost("/api/outbound-business/orders/create-and-submit", {
      outbound_type: "requisition",
      items: [{ material_id: materialId, quantity: 1 }],
      recipient_name: "批量测试",
      recipient_department: `批量-${i + 1}`,
      reason: `批量测试-${i + 1}`,
    });
    if (res.data.status === "pending_approval") {
      const approved = await apiPost(`/api/outbound-business/orders/${res.data.id}/approve`, {
        action: "approve",
      });
      if (approved.data.status === "approved") ids.push(res.data.id);
    }
  }
  await assert(ids.length === N, `创建 ${N} 个已批准出库单`);

  // 批量执行
  let successCount = 0;
  for (const id of ids) {
    try {
      await apiPost(`/api/outbound-business/orders/${id}/execute`);
      successCount++;
    } catch (e) {
      console.log(`  出库单 ${id} 执行失败: ${e.message}`);
    }
  }
  await assert(successCount === N, `批量执行成功: ${successCount}/${N}`);
}

async function testDIFlow() {
  console.log("\n📋 测试: 越库领用（DI）入库创建");
  const materialId = (await apiGet("/api/materials?page=1&page_size=1")).data.list[0].id;

  // 创建 DI 入库单（全部越库）
  const createRes = await apiPost("/api/inbound-business/orders", {
    inbound_type: "procurement",
    material_id: materialId,
    location_id: 1,
    quantity: 20,
    supplier: "DI供应商",
    is_direct_issue: true,
    direct_issue_quantity: 20,
    direct_issue_recipient: "E2E测试/自动化部",
    batch_info: "DI-E2E-001",
    reason: "E2E测试-越库",
  });
  await assert(createRes.code === 0, `越库入库单创建成功，单号: ${createRes.data.inbound_no}`);
}

async function testCancelFlow() {
  console.log("\n📋 测试: 出库单取消（无需密码）");
  const materialId = (await apiGet("/api/materials?page=1&page_size=1")).data.list[0].id;

  // 创建草稿
  const createRes = await apiPost("/api/outbound-business/orders", {
    outbound_type: "requisition",
    items: [{ material_id: materialId, quantity: 1 }],
    recipient_name: "取消测试",
    recipient_department: "测试部",
    reason: "取消测试",
    save_as_draft: true,
  });

  // 取消
  const cancelRes = await apiPost(`/api/outbound-business/orders/${createRes.data.id}/cancel`, {
    reason: "E2E测试取消",
  });
  await assert(cancelRes.data.status === "cancelled", "取消出库单 → cancelled");
}

async function testStatusSearch() {
  console.log("\n📋 测试: 出库单列表搜索筛选");

  // 按状态搜索
  const listRes = await apiGet("/api/outbound-business/orders?status=out_of_stock&page=1&page_size=5");
  await assert(listRes.code === 0, `按状态(out_of_stock)搜索成功，命中 ${listRes.data.total} 条`);
}

// ==================== 主流程 ====================
async function run() {
  console.log("🚀 仓库管理系统 E2E 自动化测试");
  console.log("⏳ 测试环境: ");
  console.log("   - 前端: " + BASE);
  console.log("   - 后端: " + API);
  console.log("   - 浏览器: Chromium (headless)");
  console.log("=".repeat(60));

  browser = await chromium.launch({
    headless: true,
    executablePath: "C:\\Users\\zhu\\AppData\\Local\\ms-playwright\\chromium-1223\\chrome-win64\\chrome.exe",
  });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "zh-CN",
  });
  page = await context.newPage();

  try {
    // API 预登录（获取 token）
    await apiLogin();

    // ---- UI 级测试 ----
    console.log("\n" + "=".repeat(60));
    console.log("📱 UI 级测试");
    console.log("=".repeat(60));
    await testLogin();
    await testSidebarAndNavigation();
    await testOutboundList();
    await testInboundList();

    // ---- API 级测试 ----
    console.log("\n" + "=".repeat(60));
    console.log("⚙️ API 级测试 (全流程状态流转)");
    console.log("=".repeat(60));
    await testInboundFullFlow();
    await testOutboundFullFlow();
    await testOutboundSaveVsSubmit();
    await testOutboundBatchExecute();
    await testDIFlow();
    await testCancelFlow();
    await testStatusSearch();

  } catch (e) {
    console.error(`\n💥 测试过程异常:`, e.message);
    console.error(e.stack);
    testFailed++;
    await page.screenshot({ path: "e2e-error.png", fullPage: true }).catch(() => {});
  } finally {
    console.log("\n" + "=".repeat(60));
    const total = testPassed + testFailed;
    console.log(`📊 测试报告`);
    console.log(`   总计: ${total} 用例`);
    console.log(`   ✅ 通过: ${testPassed}`);
    console.log(`   ❌ 失败: ${testFailed}`);
    if (testFailed === 0) {
      console.log(`   🏆 结论: 所有测试通过`);
    } else {
      console.log(`   ⚠️ 结论: 存在 ${testFailed} 个失败用例`);
    }
    console.log("=".repeat(60));

    if (browser) await browser.close();
  }
}

run().catch((e) => {
  console.error("Fatal:", e);
  process.exit(1);
});
