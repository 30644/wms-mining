const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: true, channel: 'msedge' });
  const context = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    locale: 'zh-CN'
  });
  const page = await context.newPage();

  console.log('[1] Login...');
  await page.goto('http://localhost:8080/login', { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(2000);
  await page.fill('input[placeholder="请输入用户名"]', 'admin');
  await page.fill('input[placeholder="请输入密码"]', 'admin123');
  await page.click('button:has-text("登 录")');
  await page.waitForTimeout(3000);
  console.log('  URL:', page.url());

  console.log('[2] Go to /request/create...');
  await page.goto('http://localhost:8080/request/create', { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(3000);

  console.log('[3] Open material dialog...');
  const materialInput = await page.$('input[placeholder="点击搜索物料"]');
  if (!materialInput) { console.log('FAIL'); await browser.close(); return; }
  await materialInput.click();
  await page.waitForTimeout(1500);

  console.log('[4] Click AI拍照识物...');
  const aiBtn = await page.$('button:has-text("AI拍照识物")');
  if (!aiBtn) { console.log('FAIL: AI button'); await browser.close(); return; }
  await aiBtn.click();
  await page.waitForTimeout(2000);

  console.log('[5] Create synthetic photo + call backend (new API: sends base64 image)...');
  // Create a dark metallic-looking image and send as base64
  const result = await page.evaluate(async () => {
    const canvas = document.createElement('canvas');
    canvas.width = 200; canvas.height = 150;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#2a2a2a'; ctx.fillRect(0, 0, 200, 150);
    ctx.fillStyle = '#3d3d3d'; ctx.fillRect(50, 30, 100, 90);
    ctx.fillStyle = '#555555'; ctx.fillRect(70, 45, 15, 60);
    return canvas.toDataURL('image/jpeg', 0.9);
  });

  const token = await page.evaluate(() => {
    try { return localStorage.getItem('wms_token') || ''; } catch(e) { return ''; }
  });

  // Test new API: send base64 image directly
  const apiResp = await page.evaluate(async ({ image, token }) => {
    const resp = await fetch('/api/materials/image-features', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token },
      body: JSON.stringify({ image })
    });
    return await resp.json();
  }, { image: result, token });

  console.log('  API code:', apiResp.code);
  console.log('  Message:', apiResp.message);
  console.log('  Keywords:', JSON.stringify(apiResp.data?.keywords));
  console.log('  Data keys:', Object.keys(apiResp.data || {}));

  // Inject into Vue component
  console.log('[6] Inject keywords into Vue state...');
  const kw = apiResp.data?.keywords || [];
  await page.evaluate((keywords) => {
    const el = document.querySelector('.request-create');
    if (!el || !el.__vueParentComponent) return;
    const ctx = el.__vueParentComponent.setupState;
    ctx.capturedImage = ''; // Already in camera dialog
    ctx.suggestKeywords = keywords;
    if (keywords.length > 0) ctx.cameraKeyword = keywords[0];
  }, kw);

  await page.waitForTimeout(1000);
  await page.screenshot({ path: '/tmp/e2e_01_keywords.png', fullPage: false });

  if (kw.length > 0) {
    console.log('[7] Click keyword + confirm...');
    try {
      const tags = await page.$$('.el-tag');
      for (const tag of tags) {
        const text = (await tag.textContent()).trim();
        if (text && text.length > 1 && text.length < 15) {
          console.log('  Clicking:', text);
          await tag.click();
          await page.waitForTimeout(500);
          break;
        }
      }
      const confirmBtn = await page.$('button:has-text("确认AI搜索")');
      if (confirmBtn) {
        await confirmBtn.click();
        await page.waitForTimeout(4000);
        console.log('  Confirmed!');
      }
    } catch(e) {
      console.log('  Error:', e.message);
    }
    await page.screenshot({ path: '/tmp/e2e_02_result.png', fullPage: false });

    console.log('[8] Table rows...');
    const rows = await page.$$('.el-table__row');
    console.log('  Rows:', rows.length);
    for (let i = 0; i < Math.min(3, rows.length); i++) {
      const cells = await rows[i].$$('td');
      const texts = [];
      for (const c of cells.slice(0, 4)) {
        texts.push((await c.textContent()).trim().substring(0, 25));
      }
      console.log('  Row', i+1, ':', texts.join(' | '));
    }
  } else {
    console.log('[7] No keywords - check backend');
  }

  await browser.close();
  console.log('\nDone!');
})();
