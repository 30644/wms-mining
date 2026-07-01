<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
/* ===== Design Tokens — WMS 矿区专业主题 ===== */
:root {
  /* 主色 — 钴蓝工业风 */
  --primary: #4f7eff;
  --primary-dark: #3860d6;
  --primary-light: #7b9aff;
  --primary-bg: #edf2ff;
  --primary-50: #f0f4ff;

  /* 辅助色 */
  --success: #0d9488;
  --success-bg: #f0fdfa;
  --warning: #d97706;
  --warning-bg: #fffbeb;
  --danger: #e4493f;
  --danger-bg: #fef5f5;
  --info: #7c6ff7;
  --info-bg: #f5f4ff;

  /* 背景 */
  --bg-page: #f0f2f5;
  --bg-card: #ffffff;
  --bg-hover: #f7f8fa;
  --bg-input: #f7f8fa;

  /* 文字 */
  --text-primary: #111827;
  --text-secondary: #4b5563;
  --text-muted: #9ca3af;

  /* 边框 */
  --border-color: #e5e7eb;
  --border-light: #f3f4f6;

  /* 阴影 — 多层真实感 */
  --shadow-xs: 0 1px 2px rgba(0,0,0,0.03);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03);
  --shadow-md: 0 4px 6px rgba(0,0,0,0.04), 0 2px 4px rgba(0,0,0,0.03);
  --shadow-lg: 0 10px 15px rgba(0,0,0,0.05), 0 4px 6px rgba(0,0,0,0.03);
  --shadow-xl: 0 20px 25px rgba(0,0,0,0.06), 0 8px 10px rgba(0,0,0,0.03);

  /* 圆角 */
  --radius-xs: 4px;
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;

  /* 动画 */
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
  --transition-fast: 0.15s var(--ease-out);
  --transition-base: 0.25s var(--ease-out);
  --transition-slow: 0.4s var(--ease-in-out);
}

/* ===== Base ===== */
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Microsoft YaHei', 'Helvetica Neue', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  height: 100%;
  color: var(--text-primary);
}

/* ===== Scrollbar ===== */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }

/* ===== Card ===== */
.el-card {
  border-radius: var(--radius-xl) !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: var(--shadow-xs) !important;
  transition: box-shadow var(--transition-base), border-color var(--transition-base) !important;
  overflow: hidden;
}
.el-card:hover {
  box-shadow: var(--shadow-sm) !important;
  border-color: #d1d5db !important;
}
.el-card__header {
  padding: 18px 24px !important;
  border-bottom: 1px solid var(--border-light) !important;
  font-weight: 600 !important;
  font-size: 15px !important;
  color: var(--text-primary) !important;
  background: var(--bg-card) !important;
}
.el-card__body { padding: 24px !important; }

/* ===== Table ===== */
.el-table {
  border-radius: var(--radius-md) !important;
  overflow: hidden;
  --el-table-border-color: var(--border-color) !important;
  font-size: 14px !important;
}
.el-table th.el-table__cell {
  background: #f9fafb !important;
  color: var(--text-secondary) !important;
  font-weight: 600 !important;
  font-size: 12px !important;
  letter-spacing: 0.4px;
  text-transform: uppercase;
  border-bottom: 1.5px solid #e5e7eb !important;
  padding: 12px 0 !important;
}
.el-table th.el-table__cell > .cell,
.el-table td.el-table__cell > .cell {
  padding-left: 16px !important;
  padding-right: 16px !important;
}
.el-table .el-table__row { transition: background-color var(--transition-fast); }
.el-table .el-table__row:hover td.el-table__cell {
  background-color: #f8faff !important;
}
.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background-color: #fafbfc;
}

/* ===== Button ===== */
.el-button {
  border-radius: var(--radius-sm) !important;
  font-weight: 500 !important;
  letter-spacing: 0.2px;
  transition: all var(--transition-fast) !important;
  font-size: 13.5px !important;
}
.el-button--primary {
  background: var(--primary) !important;
  border-color: var(--primary) !important;
  box-shadow: 0 1px 3px rgba(79,126,255,0.2), 0 1px 2px rgba(79,126,255,0.1) !important;
}
.el-button--primary:hover {
  background: var(--primary-dark) !important;
  border-color: var(--primary-dark) !important;
  box-shadow: 0 4px 8px rgba(79,126,255,0.25), 0 2px 4px rgba(79,126,255,0.1) !important;
  transform: translateY(-0.5px);
}
.el-button--primary:active { transform: scale(0.98); }
.el-button--success {
  background: var(--success) !important;
  border-color: var(--success) !important;
  box-shadow: 0 1px 3px rgba(13,148,136,0.2) !important;
}
.el-button--danger {
  background: var(--danger) !important;
  border-color: var(--danger) !important;
  box-shadow: 0 1px 3px rgba(228,73,63,0.2) !important;
}
.el-button--warning {
  background: var(--warning) !important;
  border-color: var(--warning) !important;
  box-shadow: 0 1px 3px rgba(217,119,6,0.2) !important;
  color: #fff !important;
}

/* ===== Tag ===== */
.el-tag {
  border-radius: var(--radius-xs) !important;
  font-weight: 500 !important;
  letter-spacing: 0.2px;
  border: none !important;
  font-size: 12px !important;
  padding: 0 8px !important;
  height: 22px !important;
  line-height: 22px !important;
}
.el-tag--success { background: var(--success-bg) !important; color: #0f766e !important; }
.el-tag--danger  { background: var(--danger-bg) !important;  color: #d92d20 !important; }
.el-tag--warning { background: var(--warning-bg) !important; color: #b45309 !important; }
.el-tag--info    { background: #f3f4f6 !important;         color: #4b5563 !important; }
.el-tag--primary { background: var(--primary-bg) !important; color: #3451b2 !important; }

/* ===== Pagination ===== */
.el-pagination { font-weight: 400 !important; }
.el-pagination.is-background .el-pager li:not(.is-disabled).is-active {
  background: var(--primary) !important;
  font-weight: 600 !important;
  border-radius: 4px !important;
  box-shadow: 0 1px 3px rgba(79,126,255,0.25) !important;
}

/* ===== Form Inputs ===== */
.el-input__wrapper, .el-textarea__inner {
  border-radius: var(--radius-sm) !important;
  box-shadow: 0 0 0 1px #d1d5db inset !important;
  transition: all var(--transition-fast) !important;
  background: #fff !important;
}
.el-input__wrapper:hover { box-shadow: 0 0 0 1px #9ca3af inset !important; }
.el-input.is-focus .el-input__wrapper,
.el-select .el-input.is-focus .el-input__wrapper {
  box-shadow: 0 0 0 1.5px var(--primary) inset, 0 0 0 3px rgba(79,126,255,0.08) !important;
}
.el-select-dropdown__item.is-selected {
  color: var(--primary) !important;
  font-weight: 600 !important;
}
.el-select-dropdown__item:hover {
  background-color: var(--primary-bg) !important;
}

/* ===== Dialog ===== */
.el-dialog {
  border-radius: var(--radius-xl) !important;
  box-shadow:
    0 25px 50px rgba(0,0,0,0.12),
    0 0 0 1px rgba(0,0,0,0.04) !important;
  overflow: hidden;
}
.el-dialog__header {
  padding: 24px 28px 18px !important;
  border-bottom: 1px solid var(--border-light) !important;
  margin-right: 0 !important;
  background: #fafbfc !important;
}
.el-dialog__title { font-weight: 600 !important; font-size: 16px !important; color: var(--text-primary) !important; }
.el-dialog__body { padding: 28px !important; }
.el-dialog__footer { padding: 16px 28px !important; border-top: 1px solid var(--border-light) !important; background: #fafbfc !important; }
.el-overlay-dialog { backdrop-filter: blur(3px); background: rgba(0,0,0,0.2) !important; }

/* ===== Search Form ===== */
.search-form {
  margin-bottom: 20px;
  padding: 18px 24px;
  background: #fafbfc;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
}
.search-form .el-form-item { margin-bottom: 0; }

/* ===== Action Buttons in Table ===== */
.action-btns {
  display: inline-flex; align-items: center; gap: 4px; flex-wrap: nowrap;
}

/* 表格操作列小按钮：统一实心小圆角，与搜索按钮同款 */
.el-table .el-button--small.is-link,
.el-table .el-button.is-link {
  border-radius: 3px !important;
  border: none !important;
  background: var(--primary, #4f7eff) !important;
  color: #fff !important;
  font-size: 12px !important;
  padding: 5px 10px !important;
  min-height: auto !important;
  line-height: 1.4 !important;
  box-shadow: 0 1px 3px rgba(79,126,255,0.2) !important;
  transition: all var(--transition-fast) !important;
}
.el-table .el-button--small.is-link:hover,
.el-table .el-button.is-link:hover {
  background: var(--primary-dark, #3860d6) !important;
  color: #fff !important;
  box-shadow: 0 4px 8px rgba(79,126,255,0.25) !important;
  transform: translateY(-0.5px);
}
.el-table .el-button--small.is-link:active,
.el-table .el-button.is-link:active {
  transform: scale(0.98) !important;
}

/* 删除/危险操作按钮保持红色 */
.el-table .el-button--small.is-link.el-button--danger,
.el-table .el-button.is-link.el-button--danger {
  background: var(--danger, #e4493f) !important;
  box-shadow: 0 1px 3px rgba(228,73,63,0.2) !important;
}
.el-table .el-button--small.is-link.el-button--danger:hover,
.el-table .el-button.is-link.el-button--danger:hover {
  background: #d92d20 !important;
  box-shadow: 0 4px 8px rgba(228,73,63,0.25) !important;
}

/* ===== Stat Card ===== */
.stat-card {
  border-radius: var(--radius-lg);
  border-left: 4px solid var(--primary);
  transition: transform var(--transition-base), box-shadow var(--transition-base);
}
.stat-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }

/* ===== Tabs ===== */
.el-tabs__item {
  font-weight: 500 !important;
  font-size: 14px !important;
  transition: all var(--transition-fast) !important;
}
.el-tabs__item.is-active { color: var(--primary) !important; font-weight: 600 !important; }
.el-tabs__active-bar {
  background: var(--primary) !important;
  height: 2px !important;
  border-radius: 1px !important;
}

/* ===== Menu ===== */
.el-menu { border-right: none !important; }
.el-menu-item, .el-sub-menu__title { border-radius: 8px !important; margin: 2px 8px !important; }

/* ===== Badge ===== */
.el-badge__content {
  background: var(--danger) !important;
  border: 2px solid #fff !important;
  box-shadow: 0 1px 3px rgba(228,73,63,0.3) !important;
}

/* ===== Message Box ===== */
.el-message-box {
  border-radius: var(--radius-xl) !important;
  box-shadow: var(--shadow-xl) !important;
}

/* ===== DatePicker ===== */
.el-date-editor .el-range-separator { color: var(--text-muted) !important; }
.el-picker-panel { border-radius: var(--radius-md) !important; box-shadow: var(--shadow-lg) !important; }

/* ===== Loading ===== */
.el-loading-mask { backdrop-filter: blur(2px); background: rgba(255,255,255,0.5) !important; }

/* ===== Popover ===== */
.el-popover { border-radius: var(--radius-md) !important; box-shadow: var(--shadow-lg) !important; }

/* ===== Dropdown ===== */
.el-dropdown-menu { border-radius: var(--radius-md) !important; box-shadow: var(--shadow-lg) !important; padding: 4px !important; }
.el-dropdown-menu__item { border-radius: var(--radius-sm) !important; transition: all var(--transition-fast) !important; }

/* ===== Radio & Checkbox ===== */
.el-radio__input.is-checked .el-radio__inner,
.el-checkbox__input.is-checked .el-checkbox__inner {
  background: var(--primary) !important;
  border-color: var(--primary) !important;
}
</style>
