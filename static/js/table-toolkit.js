/* ==========================================================================
   WMS 表格增强（全局，无需改动各个页面）
   --------------------------------------------------------------------------
   1) 一屏自适应列宽：所有 Element Plus 表格自动按内容分配列宽，
      保证整个表格在一屏内横向铺满、不出现横向滚动条；
   2) 单行省略：单元格超出列宽时省略号显示，鼠标悬停显示完整内容；
   3) 按列筛选：每张表格上方生成筛选条，可选择列名 + 关键字（空格分隔多词）
      进行多条件筛选，条件以标签形式展示，可逐个删除；
   4) 关键列模式 / 列设置：一键只看关键列，或自由勾选要显示的列；
   5) 设置在同一个浏览器会话内按页面记住（sessionStorage）。
   ========================================================================== */
(function () {
  'use strict';

  if (window.__wmsTableToolkitReady) return;
  window.__wmsTableToolkitReady = true;

  var MO_OPTS = {
    childList: true,
    subtree: true,
    characterData: true,
    attributes: true,
    attributeFilter: ['class']
  };

  var UID = 0;
  var instances = new WeakMap();
  var enhancing = new WeakSet();

  /* 关键列关键字：命中这些词的列在“关键列”模式下保留 */
  var KEY_RE = /(编码|编号|单号|名称|品名|物料|物资|规格|型号|单位|数量|库存|结存|状态|日期|时间|仓库|库区|库位|货位|部门|申请人|领料人|经办|供应商|金额|单价|批次|类别|分类)/;

  function text(node) {
    return (node && node.textContent ? node.textContent : '').replace(/\s+/g, ' ').trim();
  }

  function isDialog(el) {
    return !!(el.closest && el.closest('.el-dialog, .el-drawer, .el-message-box'));
  }

  /* ------------------------------------------------------------------ */
  /* 表格增强主体                                                        */
  /* ------------------------------------------------------------------ */

  function enhance(el) {
    if (!el || el.__wmsTT || enhancing.has(el)) return;
    enhancing.add(el);

    var st = {
      el: el,
      uid: 'wms-tt-' + (++UID),
      cols: [],
      conds: [],
      hidden: {},          /* label -> true */
      keyMode: false,
      bar: null,
      panel: null,
      mo: null,
      ro: null,
      timer: null,
      fitTimer: null,
      busy: false,
      signature: '',
      lastColsKey: ''
    };
    el.__wmsTT = st;
    instances.set(el, st);
    el.classList.add('wms-tt-fit');
    el.classList.add(st.uid);
    var scrollHost = el.closest('.tsw-container');
    if (scrollHost) scrollHost.classList.add('wms-tt-fit');

    var showBar = !isDialog(el);
    if (showBar) buildBar(st);

    st.mo = new MutationObserver(function (muts) {
      if (st.busy) return;
      for (var i = 0; i < muts.length; i++) {
        var m = muts[i];
        if (st.bar && (st.bar === m.target || st.bar.contains(m.target))) continue;
        schedule(st);
        return;
      }
    });
    st.mo.observe(el, MO_OPTS);

    if (window.ResizeObserver) {
      st.ro = new ResizeObserver(function () {
        scheduleFit(st);
      });
      st.ro.observe(el);
    }

    schedule(st);
    setTimeout(function () { schedule(st); }, 260);
    setTimeout(function () { schedule(st); }, 900);
  }

  function schedule(st) {
    if (st.timer) clearTimeout(st.timer);
    st.timer = setTimeout(function () {
      st.timer = null;
      refresh(st);
    }, 60);
  }

  function scheduleFit(st) {
    if (st.fitTimer) clearTimeout(st.fitTimer);
    st.fitTimer = setTimeout(function () {
      st.fitTimer = null;
      silently(st, function () { fit(st); });
    }, 120);
  }

  function silently(st, fn) {
    var mo = st.mo;
    if (mo) mo.disconnect();
    st.busy = true;
    try {
      fn();
    } finally {
      st.busy = false;
      if (mo) {
        mo.observe(st.el, MO_OPTS);
        try { mo.takeRecords(); } catch (e) { /* ignore */ }
      }
    }
  }

  /* ---------------------------- 列信息 ------------------------------ */

  function headerCells(el) {
    var wrap = el.querySelector('.el-table__header-wrapper') || el;
    var table = wrap.querySelector('table.el-table__header') || wrap.querySelector('table');
    if (!table) return [];
    var tr = table.querySelector('thead tr');
    if (!tr) return [];
    return Array.prototype.slice.call(tr.children).filter(function (c) {
      return c.tagName === 'TH';
    });
  }

  function readColumns(el) {
    var ths = headerCells(el);
    var cols = [];
    for (var i = 0; i < ths.length; i++) {
      var th = ths[i];
      var cell = th.querySelector('.cell');
      var label = text(cell || th);
      var structural = th.classList.contains('el-table-column--selection') ||
        (!!th.querySelector('.el-checkbox') && !label);
      cols.push({
        index: i,
        label: label,
        structural: structural,
        isAction: /操作|Actions?/i.test(label)
      });
    }
    return cols;
  }

  /* 表头文字所需的最小列宽（用 canvas 量文字，避免依赖渲染状态） */
  var _measureCtx = null;
  function headerNeed(st, idx) {
    var ths = headerCells(st.el);
    var th = ths[idx];
    if (!th) return 60;
    var cell = th.querySelector('.cell') || th;
    var label = text(cell);
    if (!label) return 40;
    var cs = window.getComputedStyle(cell);
    if (!_measureCtx) _measureCtx = document.createElement('canvas').getContext('2d');
    _measureCtx.font = [cs.fontStyle, cs.fontWeight, cs.fontSize, cs.fontFamily].join(' ');
    var w = 0;
    try { w = _measureCtx.measureText(label).width; } catch (e) { w = label.length * 13; }
    var pad = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0);
    var icon = th.querySelector('.caret-wrapper') || /sortable/.test(th.className) ? 18 : 0;
    return Math.ceil(w + pad + icon + 4);
  }

  function colsKey(cols) {
    return cols.map(function (c) { return c.label + ':' + (c.structural ? 1 : 0); }).join('|');
  }

  /* ---------------------------- 工具栏 ------------------------------ */

  function buildBar(st) {
    var el = st.el;
    var host = el.closest('.tsw-container') || el.parentElement;
    if (!host) return;

    var bar = document.createElement('div');
    bar.className = 'wms-tt-bar';
    bar.innerHTML =
      '<span class="wms-tt-title">筛选</span>' +
      '<select class="wms-tt-select" title="选择要筛选的列"><option value="">全部列</option></select>' +
      '<input class="wms-tt-input" type="text" placeholder="输入关键字，空格分隔多个" />' +
      '<button type="button" class="wms-tt-btn is-primary wms-tt-add">添加条件</button>' +
      '<div class="wms-tt-chips"></div>' +
      '<button type="button" class="wms-tt-btn wms-tt-clear">清空</button>' +
      '<span class="wms-tt-spacer"></span>' +
      '<span class="wms-tt-count"></span>' +
      '<button type="button" class="wms-tt-btn wms-tt-key" title="只显示编号/名称/规格/数量/状态等关键列">关键列</button>' +
      '<button type="button" class="wms-tt-btn wms-tt-cols">列设置</button>';

    var select = bar.querySelector('.wms-tt-select');
    var input = bar.querySelector('.wms-tt-input');
    var addBtn = bar.querySelector('.wms-tt-add');
    var clearBtn = bar.querySelector('.wms-tt-clear');
    var keyBtn = bar.querySelector('.wms-tt-key');
    var colsBtn = bar.querySelector('.wms-tt-cols');

    addBtn.addEventListener('click', function () {
      addCondition(st, select.value, input.value);
      input.value = '';
      input.focus();
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.keyCode === 13) {
        e.preventDefault();
        addCondition(st, select.value, input.value);
        input.value = '';
      }
    });
    clearBtn.addEventListener('click', function () {
      st.conds = [];
      renderChips(st);
      silently(st, function () { applyFilter(st); });
      updateCount(st);
    });
    keyBtn.addEventListener('click', function () {
      st.keyMode = !st.keyMode;
      keyBtn.classList.toggle('is-active', st.keyMode);
      if (st.keyMode) applyKeyPreset(st);
      else st.hidden = {};
      savePrefs(st);
      silently(st, function () {
        applyVisibility(st);
        fit(st);
        applyFilter(st);
      });
      updateCount(st);
    });
    colsBtn.addEventListener('click', function () {
      togglePanel(st, colsBtn);
    });

    if (host.classList && host.classList.contains('tsw-container')) {
      host.insertBefore(bar, host.firstChild);
    } else {
      host.insertBefore(bar, el);
    }
    st.bar = bar;

    /* 点击下拉时刷新列名，避免数据/列变化后不同步 */
    select.addEventListener('mousedown', function () {
      fillSelect(st);
    });
  }

  function fillSelect(st) {
    var select = st.bar && st.bar.querySelector('.wms-tt-select');
    if (!select) return;
    var current = select.value;
    var html = '<option value="">全部列</option>';
    st.cols.forEach(function (c) {
      if (c.structural || !c.label || c.isAction) return;
      html += '<option value="' + c.index + '">' + escapeHtml(c.label) + '</option>';
    });
    select.innerHTML = html;
    if (current && select.querySelector('option[value="' + current + '"]')) {
      select.value = current;
    }
  }

  function addCondition(st, indexStr, raw) {
    var kw = (raw || '').trim();
    if (!kw) return;
    var idx = indexStr === '' ? -1 : parseInt(indexStr, 10);
    var label = '全部列';
    if (idx >= 0) {
      var col = st.cols[idx];
      label = col && col.label ? col.label : ('第' + (idx + 1) + '列');
    }
    /* 相同列相同关键字不重复添加 */
    for (var i = 0; i < st.conds.length; i++) {
      if (st.conds[i].index === idx && st.conds[i].kw === kw) return;
    }
    st.conds.push({ index: idx, label: label, kw: kw });
    renderChips(st);
    silently(st, function () { applyFilter(st); });
    updateCount(st);
  }

  function renderChips(st) {
    if (!st.bar) return;
    var box = st.bar.querySelector('.wms-tt-chips');
    box.innerHTML = '';
    st.conds.forEach(function (cond, i) {
      var chip = document.createElement('span');
      chip.className = 'wms-tt-chip';
      var t = document.createElement('span');
      t.className = 'wms-tt-chip-text';
      t.textContent = cond.label + ' 含 “' + cond.kw + '”';
      var x = document.createElement('button');
      x.type = 'button';
      x.className = 'wms-tt-chip-x';
      x.title = '移除该条件';
      x.textContent = '×';
      x.addEventListener('click', function () {
        st.conds.splice(i, 1);
        renderChips(st);
        silently(st, function () { applyFilter(st); });
        updateCount(st);
      });
      chip.appendChild(t);
      chip.appendChild(x);
      box.appendChild(chip);
    });
  }

  /* ---------------------------- 列设置 ------------------------------ */

  function togglePanel(st, anchor) {
    if (st.panel) {
      closePanel(st);
      return;
    }
    var panel = document.createElement('div');
    panel.className = 'wms-tt-panel';

    var head = document.createElement('div');
    head.className = 'wms-tt-panel-head';
    head.innerHTML = '<span>显示列</span><span style="font-weight:400;color:#94a3b8">勾选后立即生效</span>';

    var body = document.createElement('div');
    body.className = 'wms-tt-panel-body';
    st.cols.forEach(function (c) {
      if (c.structural || !c.label) return;
      var item = document.createElement('label');
      item.className = 'wms-tt-panel-item';
      var cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = !st.hidden[c.label];
      cb.addEventListener('change', function () {
        if (cb.checked) delete st.hidden[c.label];
        else {
          var rest = st.cols.filter(function (x) { return !st.hidden[x.label] && x.label !== c.label; });
          if (!rest.length) { /* 至少留一列，避免整表消失 */
            cb.checked = true;
            return;
          }
          st.hidden[c.label] = true;
        }
        st.keyMode = false;
        var kb = st.bar && st.bar.querySelector('.wms-tt-key');
        if (kb) kb.classList.remove('is-active');
        savePrefs(st);
        silently(st, function () {
          applyVisibility(st);
          fit(st);
        });
      });
      var span = document.createElement('span');
      span.textContent = c.label;
      item.appendChild(cb);
      item.appendChild(span);
      body.appendChild(item);
    });

    var foot = document.createElement('div');
    foot.className = 'wms-tt-panel-foot';
    var allBtn = document.createElement('button');
    allBtn.type = 'button';
    allBtn.className = 'wms-tt-btn';
    allBtn.textContent = '显示全部';
    allBtn.addEventListener('click', function () {
      st.hidden = {};
      st.keyMode = false;
      var kb = st.bar && st.bar.querySelector('.wms-tt-key');
      if (kb) kb.classList.remove('is-active');
      body.querySelectorAll('input[type=checkbox]').forEach(function (c) { c.checked = true; });
      savePrefs(st);
      silently(st, function () {
        applyVisibility(st);
        fit(st);
      });
    });
    var keyBtn2 = document.createElement('button');
    keyBtn2.type = 'button';
    keyBtn2.className = 'wms-tt-btn';
    keyBtn2.textContent = '仅看关键列';
    keyBtn2.addEventListener('click', function () {
      st.keyMode = true;
      applyKeyPreset(st);
      var kb = st.bar && st.bar.querySelector('.wms-tt-key');
      if (kb) kb.classList.add('is-active');
      body.querySelectorAll('.wms-tt-panel-item').forEach(function (item, i) {
        var label = text(item.querySelector('span'));
        var cb = item.querySelector('input');
        if (cb) cb.checked = !st.hidden[label];
      });
      savePrefs(st);
      silently(st, function () {
        applyVisibility(st);
        fit(st);
      });
    });
    foot.appendChild(allBtn);
    foot.appendChild(keyBtn2);

    panel.appendChild(head);
    panel.appendChild(body);
    panel.appendChild(foot);
    document.body.appendChild(panel);
    st.panel = panel;

    var rect = anchor.getBoundingClientRect();
    var pw = 232;
    var left = Math.min(Math.max(8, rect.right - pw), window.innerWidth - pw - 8);
    var top = rect.bottom + 6;
    if (top + 320 > window.innerHeight) top = Math.max(8, rect.top - 326);
    panel.style.left = left + 'px';
    panel.style.top = top + 'px';

    setTimeout(function () {
      document.addEventListener('mousedown', onDocDown, true);
      window.addEventListener('scroll', onWinChange, true);
      window.addEventListener('resize', onWinChange);
    }, 0);

    function onDocDown(e) {
      if (panel.contains(e.target) || anchor.contains(e.target)) return;
      closePanel(st);
    }
    function onWinChange() {
      closePanel(st);
    }
    st._closeHandlers = function () {
      document.removeEventListener('mousedown', onDocDown, true);
      window.removeEventListener('scroll', onWinChange, true);
      window.removeEventListener('resize', onWinChange);
    };
  }

  function closePanel(st) {
    if (st._closeHandlers) {
      st._closeHandlers();
      st._closeHandlers = null;
    }
    if (st.panel && st.panel.parentNode) st.panel.parentNode.removeChild(st.panel);
    st.panel = null;
  }

  function applyKeyPreset(st) {
    st.hidden = {};
    var normal = st.cols.filter(function (c) { return !c.structural && c.label; });
    var kept = 0;
    normal.forEach(function (c) {
      if (/^(序号|行号|No\.?)$/i.test(c.label)) return; /* 序号始终保留 */
      var keep = KEY_RE.test(c.label) || c.isAction;
      if (keep && kept < 8) {
        kept++;
      } else if (keep && c.isAction) {
        /* 操作列永远保留 */
      } else {
        st.hidden[c.label] = true;
      }
    });
    /* 关键列太少时，退化为“前 6 列 + 序号 + 操作” */
    if (kept < 4) {
      st.hidden = {};
      var shown = 0;
      normal.forEach(function (c) {
        if (/^(序号|行号|No\.?)$/i.test(c.label) || c.isAction) return;
        if (shown < 6) {
          shown++;
          return;
        }
        st.hidden[c.label] = true;
      });
    }
  }

  function savePrefs(st) {
    try {
      var sig = st.signature || st.uid;
      sessionStorage.setItem('wmsTT:' + sig, JSON.stringify({
        hidden: Object.keys(st.hidden),
        keyMode: st.keyMode
      }));
    } catch (e) { /* ignore */ }
  }

  function loadPrefs(st) {
    try {
      var raw = sessionStorage.getItem('wmsTT:' + st.signature);
      if (!raw) return;
      var data = JSON.parse(raw);
      if (!data) return;
      var labels = {};
      st.cols.forEach(function (c) { labels[c.label] = true; });
      st.hidden = {};
      (data.hidden || []).forEach(function (l) {
        if (labels[l]) st.hidden[l] = true;
      });
      st.keyMode = !!data.keyMode;
      var kb = st.bar && st.bar.querySelector('.wms-tt-key');
      if (kb) kb.classList.toggle('is-active', st.keyMode);
    } catch (e) { /* ignore */ }
  }

  /* ---------------------------- 筛选逻辑 ---------------------------- */

  function cellText(tr, index) {
    var td = tr.children[index];
    if (!td) return '';
    var cell = td.querySelector('.cell') || td;
    return text(cell).toLowerCase();
  }

  function matchRow(st, tr) {
    for (var i = 0; i < st.conds.length; i++) {
      var cond = st.conds[i];
      var hay;
      if (cond.index < 0) {
        var all = [];
        for (var j = 0; j < tr.children.length; j++) all.push(text(tr.children[j]).toLowerCase());
        hay = all.join(' ');
      } else {
        hay = cellText(tr, cond.index);
      }
      var words = cond.kw.toLowerCase().split(/\s+/).filter(Boolean);
      for (var k = 0; k < words.length; k++) {
        if (hay.indexOf(words[k]) === -1) return false;
      }
    }
    return true;
  }

  function applyFilter(st) {
    var rows = bodyRows(st.el);
    var shown = 0;
    for (var i = 0; i < rows.length; i++) {
      var ok = matchRow(st, rows[i]);
      if (ok) shown++;
      if (rows[i].style.display !== (ok ? '' : 'none')) {
        rows[i].style.display = ok ? '' : 'none';
      }
    }
    st.stats = { shown: shown, total: rows.length };
  }

  function bodyRows(el) {
    var table = el.querySelector('table.el-table__body');
    if (!table) return [];
    var tbody = table.querySelector('tbody');
    if (!tbody) return [];
    return Array.prototype.slice.call(tbody.children).filter(function (tr) {
      return tr.tagName === 'TR';
    });
  }

  function updateCount(st) {
    if (!st.bar) return;
    var box = st.bar.querySelector('.wms-tt-count');
    var rows = bodyRows(st.el);
    var total = rows.length;
    var shown = total;
    if (st.conds.length) {
      shown = 0;
      for (var i = 0; i < rows.length; i++) {
        if (matchRow(st, rows[i])) shown++;
      }
    }
    var extra = '';
    var pageTotal = paginationTotal(st.el);
    if (pageTotal && pageTotal > total) {
      extra = ' · 共 ' + pageTotal + ' 条';
    }
    box.innerHTML = st.conds.length
      ? '本页命中 <b>' + shown + '</b>/' + total + ' 条' + extra
      : '本页 <b>' + total + '</b> 条' + extra;
    box.title = pageTotal && pageTotal > total
      ? '筛选对当前页 ' + total + ' 条记录生效，合计 ' + pageTotal + ' 条；可用表格上方的查询条件精确检索。'
      : '筛选对当前表格数据实时生效';
  }

  function paginationTotal(el) {
    var root = el.closest('.crud-table') || el.parentElement;
    if (!root) return 0;
    var totalEl = root.querySelector('.el-pagination__total');
    if (!totalEl) return 0;
    var m = text(totalEl).match(/(\d[\d,]*)/);
    return m ? parseInt(m[1].replace(/,/g, ''), 10) : 0;
  }

  /* ---------------------------- 列显示 ------------------------------ */

  function applyVisibility(st) {
    /* Vue 重新渲染时会整体覆盖 className，这里每次都补回自己的标记类 */
    st.el.classList.add(st.uid);
    st.el.classList.add('wms-tt-fit');
    var host0 = st.el.closest('.tsw-container');
    if (host0) host0.classList.add('wms-tt-fit');
    var styleEl = document.getElementById(st.uid + '-style');
    if (!styleEl) {
      styleEl = document.createElement('style');
      styleEl.id = st.uid + '-style';
      document.head.appendChild(styleEl);
    }
    var rules = [];
    var hasHidden = false;
    st.cols.forEach(function (c) {
      if (!st.hidden[c.label]) return;
      hasHidden = true;
      var n = c.index + 1;
      rules.push('.' + st.uid + ' col:nth-child(' + n + '){width:0 !important;min-width:0 !important;max-width:0 !important}');
      /* 不能对 th/td 用 display:none：表格是 table-layout:fixed，
         少一个单元格会让后面的列整体错位（宽度串列）。这里保持单元格存在、
         宽度压到 0 并去掉内边距/边框，视觉上完全消失又不破坏列映射。 */
      rules.push('.' + st.uid + ' .el-table__header-wrapper th:nth-child(' + n + '),' +
        '.' + st.uid + ' .el-table__body-wrapper td:nth-child(' + n + '),' +
        '.' + st.uid + ' .el-table__footer-wrapper td:nth-child(' + n + '){' +
        'padding:0 !important;border:0 !important;overflow:hidden !important}');
      rules.push('.' + st.uid + ' .el-table__header-wrapper th:nth-child(' + n + ') .cell,' +
        '.' + st.uid + ' .el-table__body-wrapper td:nth-child(' + n + ') .cell,' +
        '.' + st.uid + ' .el-table__footer-wrapper td:nth-child(' + n + ') .cell{' +
        'display:none !important}');
    });
    styleEl.textContent = hasHidden ? rules.join('\n') : '';
  }

  /* ---------------------------- 自适应列宽 -------------------------- */

  function fit(st) {
    var el = st.el;
    var bodyTable = el.querySelector('table.el-table__body');
    var headTable = el.querySelector('table.el-table__header');
    if (!bodyTable) return;

    var avail = el.clientWidth - 2;
    if (avail < 120) return;

    var ths = headerCells(el);
    var colCount = ths.length;
    if (!colCount) return;

    var colGroups = [];
    el.querySelectorAll('table.el-table__header > colgroup, table.el-table__body > colgroup, table.el-table__footer > colgroup').forEach(function (g) {
      colGroups.push(g);
    });

    var prev = {
      bl: bodyTable.style.tableLayout,
      bw: bodyTable.style.width,
      hl: headTable ? headTable.style.tableLayout : '',
      hw: headTable ? headTable.style.width : ''
    };
    var prevColWidths = colGroups.map(function (g) {
      return Array.prototype.map.call(g.children, function (c) { return c.style.width; });
    });

    var naturals = new Array(colCount);
    var i;

    el.classList.add('wms-tt-measuring');
    bodyTable.style.tableLayout = 'auto';
    bodyTable.style.width = 'max-content';
    if (headTable) {
      headTable.style.tableLayout = 'auto';
      headTable.style.width = 'max-content';
    }
    colGroups.forEach(function (g) {
      Array.prototype.forEach.call(g.children, function (c) { c.style.width = ''; });
    });

    var rows = bodyRows(el).slice(0, 40);
    for (i = 0; i < colCount; i++) {
      var w = 0;
      var th = ths[i];
      if (th) w = th.getBoundingClientRect().width;
      for (var r = 0; r < rows.length; r++) {
        var td = rows[r].children[i];
        if (td) {
          var cw = td.getBoundingClientRect().width;
          if (cw > w) w = cw;
        }
      }
      if (!isFinite(w) || w < 36) w = 36;
      if (w > 300) w = 300;
      naturals[i] = w;
    }

    /* 还原测量前的样式 */
    el.classList.remove('wms-tt-measuring');
    bodyTable.style.tableLayout = prev.bl;
    bodyTable.style.width = prev.bw;
    if (headTable) {
      headTable.style.tableLayout = prev.hl;
      headTable.style.width = prev.hw;
    }
    colGroups.forEach(function (g, gi) {
      Array.prototype.forEach.call(g.children, function (c, ci) {
        c.style.width = (prevColWidths[gi] && prevColWidths[gi][ci]) || '';
      });
    });

    /* 隐藏列不参与分配 */
    var visible = [];
    for (i = 0; i < colCount; i++) {
      var col = st.cols[i];
      var label = col ? col.label : '';
      if (label && st.hidden[label]) continue;
      visible.push(i);
    }
    if (!visible.length) return;

    var widths = visible.map(function (idx) {
      var colInfo = st.cols[idx];
      return Math.min(naturals[idx] || 72, 300);
    });

    var sum = widths.reduce(function (a, b) { return a + b; }, 0);
    if (sum <= 0) return;

    /* 每个列的最低宽度：至少要放得下表头文字（含排序图标），
       这样“安全库存”“单位”这类表头不会被压成“安全库…”。 */
    var floors = visible.map(function (idx) {
      var colInfo = st.cols[idx];
      if (colInfo && colInfo.structural) return 36;
      var need = headerNeed(st, idx);
      if (colInfo && colInfo.isAction) need = Math.max(need, 96);
      return Math.min(Math.max(need, 40), 132);
    });

    var finalW = floors.slice();
    var baseSum = floors.reduce(function (a, b) { return a + b; }, 0);
    if (baseSum >= avail) {
      /* 列太多，表头也放不下：等比压缩，保证仍是一屏铺满 */
      var fs = avail / baseSum;
      floors.forEach(function (w, k) { finalW[k] = w * fs; });
    } else {
      var extra = widths.map(function (w, k) { return Math.max(0, w - finalW[k]); });
      var extraSum = extra.reduce(function (a, b) { return a + b; }, 0);
      var room = avail - baseSum;
      if (extraSum <= room) {
        /* 内容都能放下，剩余空间按内容宽度比例摊给各列 */
        var left = room - extraSum;
        extra.forEach(function (w, k) { finalW[k] += w; });
        widths.forEach(function (w, k) {
          finalW[k] += left * (w / sum);
        });
      } else {
        var ratio = room / extraSum;
        extra.forEach(function (w, k) { finalW[k] += w * ratio; });
      }
    }

    widths = finalW;

    var total = widths.reduce(function (a, b) { return a + b; }, 0);
    var pct = widths.map(function (w) { return (w / total) * 100; });

    var idxToPct = {};
    visible.forEach(function (idx, k) { idxToPct[idx] = pct[k]; });

    colGroups.forEach(function (g) {
      Array.prototype.forEach.call(g.children, function (c, ci) {
        var p = idxToPct[ci];
        c.style.width = (p === undefined ? '0' : p.toFixed(3)) + (p === undefined ? 'px' : '%');
      });
    });

    el.classList.add('wms-tt-fit');
    var host = el.closest('.tsw-container');
    if (host) host.classList.add('wms-tt-fit');
    var bw = el.querySelector('.el-table__body-wrapper');
    if (bw && bw.scrollLeft) bw.scrollLeft = 0;
    var hw2 = el.querySelector('.el-table__header-wrapper');
    if (hw2 && hw2.scrollLeft) hw2.scrollLeft = 0;
    st._lastAvail = avail;
  }

  /* ---------------------------- 刷新入口 ---------------------------- */

  function refresh(st) {
    if (!document.body.contains(st.el)) {
      if (st.mo) st.mo.disconnect();
      if (st.ro) st.ro.disconnect();
      return;
    }

    var cols = readColumns(st.el);
    if (!cols.length) return;

    var key = colsKey(cols);
    if (key !== st.lastColsKey) {
      st.lastColsKey = key;
      st.cols = cols;
      var ordinal = Array.prototype.indexOf.call(document.querySelectorAll('.el-table'), st.el);
      st.signature = location.pathname + '#' + (ordinal < 0 ? 0 : ordinal) + '#' + key;
      /* 首次或列变化时：修正已失效的筛选条件，恢复列显示设置 */
      st.conds = st.conds.filter(function (c) {
        return c.index < 0 || (cols[c.index] && cols[c.index].label === c.label);
      });
      var isFirst = !st._prefsLoaded;
      if (isFirst) {
        st._prefsLoaded = true;
        loadPrefs(st);
      } else {
        /* 列变化后旧设置可能失效，清理不存在的列 */
        var labels = {};
        cols.forEach(function (c) { labels[c.label] = true; });
        Object.keys(st.hidden).forEach(function (l) {
          if (!labels[l]) delete st.hidden[l];
        });
      }
      if (st.bar) {
        fillSelect(st);
        var kb = st.bar.querySelector('.wms-tt-key');
        if (kb) kb.classList.toggle('is-active', st.keyMode);
      }
      renderChips(st);
    } else {
      st.cols = cols;
    }

    silently(st, function () {
      applyVisibility(st);
      applyFilter(st);
      fit(st);
      var ths = headerCells(st.el);
      ths.forEach(function (th) {
        var cell = th.querySelector('.cell');
        if (cell && !cell.getAttribute('title')) cell.setAttribute('title', text(cell));
      });
    });
    updateCount(st);
  }

  /* ---------------------------- 悬停看全文 -------------------------- */

  document.addEventListener('mouseover', function (e) {
    var cell = e.target && e.target.closest ? e.target.closest('.wms-tt-fit td .cell') : null;
    if (!cell) return;
    if (cell.scrollWidth > cell.clientWidth + 2 && !cell.getAttribute('title')) {
      cell.setAttribute('title', text(cell));
    }
  }, true);

  /* ---------------------------- 全局扫描 ---------------------------- */

  function scan(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.classList && root.classList.contains('el-table')) enhance(root);
    if (root.querySelectorAll) {
      var list = root.querySelectorAll('.el-table');
      for (var i = 0; i < list.length; i++) enhance(list[i]);
    }
  }

  function boot() {
    scan(document.body);
    var bodyObserver = new MutationObserver(function (muts) {
      for (var i = 0; i < muts.length; i++) {
        var added = muts[i].addedNodes;
        for (var j = 0; j < added.length; j++) {
          if (added[j].nodeType === 1) scan(added[j]);
        }
      }
    });
    bodyObserver.observe(document.body, { childList: true, subtree: true });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
