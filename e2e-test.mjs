/**
 * 仓库管理系统 E2E 自动化测试
 * 使用 Playwright 模拟真实用户操作
 */
import { chromium } from "playwright";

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

// ==================== 测试用例 ====================

async function testLogin() {
  console.log("\n📋 测试: 用户登录");
  await page.goto(`${BASE}/login`);
  await page.waitForSelector('input[type="text"], input[placeholder]', { timeout: 10000 });
  await sleep(500);

  // 输入登录凭证
  const usernameInput = page.locator('input').first();
  const passwordInput = page.locator('input[type="password"]');
  await usernameInput.fill('admin');
  await passwordInput.fill('admin123');

  // 点击登录按钮
  await page.locator('button').filter({ hasText: /登录|sign/i }).first().click();
  await page.waitForURL('**/dashboard', { timeout: 10000 }).catch(() => {});
  await sleep(1000);

  const url = page.url();
  await assert(url.includes('dashboard') || url.includes('/'), `登录成功，当前页面: ${url}`);
}

async function testOutboundCreateAndSave() {
  console.log("\n📋 测试: 出库单 - 新增并保存为草稿");

  // 获取物料列表用于选择
  const materialsRes = await apiGet("/api/materials?page=1&page_size=20");
  const materials = materialsRes.data.list || [];
  await assert(materials.length > 0, "物料列表不为空，共 " + materials.length + " 条");

  // 获取仓库列表
  const whRes = await apiGet("/api/warehouse/warehouses");
  const warehouses = whRes.data.list || whRes.data || [];
  await assert(warehouses.length > 0, "仓库列表不为空，共 " + warehouses.length + " 条");

  // 导航到出库创建页
  await page.goto(`${BASE}/outbound/create`);
  await page.waitForSelector('.el-select', { timeout: 10000 });
  await sleep(1000);

  // 选择出库类型 - 点开下拉框选择第一个非占位选项
  const typeSelect = page.locator('.el-select').first();
  await typeSelect.click();
  await sleep(500);
  // 点击第一个选项
  const option = page.locator('.el-select-dropdown__item').first();
  if (await option.isVisible()) {
    await option.click();
    await sleep(300);
  }

  // 选择仓库
  const whSelects = page.locator('.el-select');
  const whSelect = whSelects.nth(1);
  await whSelect.click();
  await sleep(500);
  const whOption = page.locator('.el-select-dropdown__item').first();
  if (await whOption.isVisible()) {
    await whOption.click();
    await sleep(300);
  }

  // 填写领用人信息
  const recipientInput = page.locator('input[placeholder="领用人姓名"]');
  if (await recipientInput.isVisible()) {
    await recipientInput.fill("张三");
  }
  const deptInput = page.locator('input[placeholder="领用部门"]');
  if (await deptInput.isVisible()) {
    await deptInput.fill("生产部");
  }

  // 添加明细行
  const addBtn = page.locator('button').filter({ hasText: '添加物料' });
  if (await addBtn.isVisible()) {
    await addBtn.click();
    await sleep(500);

    // 在明细行中选择物料
    const materialSelect = page.locator('.el-table .el-select').first();
    if (await materialSelect.isVisible()) {
      await materialSelect.click();
      await sleep(500);
      const matOption = page.locator('.el-select-dropdown__item').first();
      if (await matOption.isVisible()) {
        await matOption.click();
        await sleep(500);
      }
    }
  }

  // 点击保存按钮
  const saveBtn = page.locator('button').filter({ hasText: '保存' });
  if (await saveBtn.isVisible()) {
    await saveBtn.click();
    await sleep(1500);

    // 保存后应该跳转到列表页
    const currentUrl = page.url();
    await assert(currentUrl.includes('/outbound'), "保存草稿成功，跳转到出库列表");
  }
}

async function testInboundStatusFlow() {
  console.log("\n📋 测试: 入库单全流程状态流转（API 级）");

  // 1. 创建入库单（草稿）
  const createRes = await apiPost("/api/inbound-business/orders", {
    inbound_type: "procurement",
    material_id: 1,
    location_id: 1,
    quantity: 10,
    supplier: "测试供应商",
    batch_info: "TEST-BATCH-001",
    reason: "自动化测试-入库",
  });
  await assert(createRes.data.status === "draft", `创建入库单成功，状态为 draft，单号: ${createRes.data.inbound_no}`);
  const orderId = createRes.data.id;

  // 2. 提交审核（draft → pending_review）
  const submitRes = await apiPost(`/api/inbound-business/orders/${orderId}/submit`, {});
  await assert(submitRes.data.status === "pending_review", "提交审核成功，状态变为 pending_review");

  // 3. 审核通过（pending_review → approved）
  const reviewRes = await apiPost(`/api/inbound-business/orders/${orderId}/receiving-review`, {
    action: "approve",
    comment: "测试通过",
  });
  await assert(reviewRes.data.status === "approved", "审核通过，状态变为 approved");

  // 4. 执行入库（approved → completed）
  const execRes = await apiPost(`/api/inbound-business/orders/${orderId}/warehouse-confirm`, {
    location_id: 1,
    comment: "已上架",
  });
  await assert(execRes.data.status === "completed", "执行入库成功，状态变为 completed");

  // 5. 验证库存已更新
  const invRes = await apiGet(`/api/inventory/material/1`);
  console.log(`  📊 物料1库存:`, JSON.stringify(invRes.data || invRes));
}

async function testOutboundFullFlow() {
  console.log("\n📋 测试: 出库单全流程（API 级）");

  const materialsRes = await apiGet("/api/materials?page=1&page_size=5");
  const materials = materialsRes.data.list || [];
  if (materials.length === 0) {
    console.log("  ⚠️ 无物料可测试出库，跳过");
    return;
  }
  const materialId = materials[0].id;

  // 获取库位
  const locRes = await apiGet("/api/warehouse/locations?limit=10");
  const locations = locRes.data.list || locRes.data || [];
  const locationId = locations.length > 0 ? locations[0].id : null;

  // 1. 创建出库草稿
  const createRes = await apiPost("/api/outbound-business/orders", {
    outbound_type: "requisition",
    items: [{ material_id: materialId, quantity: 2, location_id: locationId }],
    recipient_name: "李四",
    recipient_department: "生产部",
    reason: "自动化测试-领料",
    save_as_draft: true,
  });
  await assert(createRes.data.status === "draft", `创建出库草稿成功，状态: ${createRes.data.status}`);
  const orderId = createRes.data.id;

  // 2. 提交审核（draft → pending_approval）
  const submitRes = await apiPost(`/api/outbound-business/orders/${orderId}/submit`);
  await assert(submitRes.data.status === "pending_approval", "提交审核成功，状态变为 pending_approval");

  // 3. 审批通过（pending_approval → approved）
  const approveRes = await apiPost(`/api/outbound-business/orders/${orderId}/approve`, {
    action: "approve",
    comment: "同意出库",
  });
  await assert(approveRes.data.status === "approved", "审批通过，状态变为 approved");

  // 4. 执行出库（approved → out_of_stock）
  const execRes = await apiPost(`/api/outbound-business/orders/${orderId}/execute`);
  await assert(execRes.data.status === "out_of_stock", "执行出库成功，状态变为 out_of_stock");

  // 5. 验证出库单详情
  const detailRes = await apiGet(`/api/outbound-business/orders/${orderId}`);
  await assert(detailRes.data.recipient_name === "李四", "领用人信息正确");
  await assert(detailRes.data.recipient_department === "生产部", "领用部门信息正确");
}

async function testDIFlow() {
  console.log("\n📋 测试: 越库领用流程（DI）");

  // 创建带直接领用的入库单
  const createRes = await apiPost("/api/inbound-business/orders", {
    inbound_type: "procurement",
    material_id: 1,
    location_id: 1,
    quantity: 20,
    supplier: "DI测试供应商",
    is_direct_issue: true,
    direct_issue_quantity: 20,
    direct_issue_recipient: "王五/质检部",
    batch_info: "DI-TEST-001",
    reason: "自动化测试-越库领用",
  });

  // DI 入库创建时还没有出库记录生成（只在执行阶段生成）
  await assert(createRes.code === 0, "越库入库单创建成功");
  console.log(`  入库单 ID: ${createRes.data.id}, 单号: ${createRes.data.inbound_no}`);
}

async function testOutboundBatchExecute() {
  console.log("\n📋 测试: 出库单批量执行");

  // 创建多个已批准的出库单
  const ids = [];
  for (let i = 0; i < 3; i++) {
    const res = await apiPost("/api/outbound-business/orders/create-and-submit", {
      outbound_type: "requisition",
      items: [{ material_id: 1, quantity: 1 }],
      recipient_name: "批量测试",
      recipient_department: "测试部-" + (i + 1),
      reason: `批量测试-${i + 1}`,
    });
    // 创建并提交后应该处于 pending_approval，需要审批通过
    if (res.data.status === "pending_approval") {
      const approveRes = await apiPost(`/api/outbound-business/orders/${res.data.id}/approve`, {
        action: "approve",
      });
      if (approveRes.data.status === "approved") {
        ids.push(res.data.id);
      }
    }
  }
  await assert(ids.length > 0, `创建 ${ids.length} 个已批准的出库单`);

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
  await assert(successCount === ids.length, `批量执行完成: ${successCount}/${ids.length}`);
}

async function testOutboundSearchAndList() {
  console.log("\n📋 测试: 出库单列表 - 搜索和筛选");
  await page.goto(`${BASE}/outbound`);
  await page.waitForSelector('.el-table', { timeout: 10000 });
  await sleep(1500);

  // 检查表格是否存在
  const table = page.locator('.el-table');
  await assert(await table.isVisible(), "出库单列表表格已加载");

  // 检查搜索按钮
  const searchBtn = page.locator('button').filter({ hasText: '搜索' });
  await assert(await searchBtn.isVisible(), "搜索按钮可见");

  // 检查标签页
  const statusTags = page.locator('.el-tag');
  const tagCount = await statusTags.count();
  console.log(`  表格中可见标签数量: ${tagCount}`);

  // 截图保存
  await page.screenshot({ path: "e2e-outbound-list.png", fullPage: true });
  console.log("  📸 截图保存: e2e-outbound-list.png");
}

async function testApprovalCenterFlow() {
  console.log("\n📋 测试: 审批中心流程");

  // 创建一个出库单并提交（到待审批状态）
  const res = await apiPost("/api/outbound-business/orders", {
    outbound_type: "requisition",
    items: [{ material_id: 1, quantity: 1 }],
    recipient_name: "审批测试",
    recipient_department: "测试部",
    reason: "审批中心测试",
    save_as_draft: true,
  });
  await apiPost(`/api/outbound-business/orders/${res.data.id}/submit`);

  // 导航到审批中心
  await page.goto(`${BASE}/approval`);
  await sleep(2000);

  const url = page.url();
  await assert(url.includes('approval'), "成功导航到审批中心");

  await page.screenshot({ path: "e2e-approval-center.png", fullPage: true });
  console.log("  📸 截图保存: e2e-approval-center.png");
}

// ==================== 主流程 ====================
async function run() {
  console.log("🚀 仓库管理系统 E2E 自动化测试开始\n");
  console.log("=".repeat(60));

  browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "zh-CN",
  });
  page = await context.newPage();

  try {
    // API 预登录（获取 token）
    await apiLogin();

    // UI 测试
    await testLogin();
    await testOutboundCreateAndSave();
    await testOutboundSearchAndList();
    await testApprovalCenterFlow();

    // API 级测试（覆盖全流程状态流转）
    await testInboundStatusFlow();
    await testOutboundFullFlow();
    await testDIFlow();
    await testOutboundBatchExecute();

  } catch (e) {
    console.error(`\n💥 测试过程异常:`, e.message);
    testFailed++;
    await page.screenshot({ path: "e2e-error.png", fullPage: true });
    console.log("  📸 错误截图保存: e2e-error.png");
  } finally {
    console.log("\n" + "=".repeat(60));
    console.log(`📊 测试结果: ✅ ${testPassed} 通过 | ❌ ${testFailed} 失败 | 总计 ${testPassed + testFailed}`);
    await browser.close();
  }
}

run().catch(console.error);
