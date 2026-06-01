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
#app {
  font-family: 'Microsoft YaHei', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  height: 100%;
}

/* ===== 全局表格美化 ===== */

/* 卡片容器统一 */
.el-card {
  border-radius: 8px !important;
  border: 1px solid #e8ecf1 !important;
}
.el-card__body {
  padding: 20px !important;
}

/* 表格圆角 */
.el-table {
  border-radius: 6px !important;
  overflow: hidden;
}
.el-table th.el-table__cell {
  background-color: #f8fafc !important;
  color: #1e293b !important;
  font-weight: 600 !important;
  font-size: 13px !important;
}
.el-table th.el-table__cell > .cell {
  padding-left: 12px !important;
  padding-right: 12px !important;
}
.el-table td.el-table__cell > .cell {
  padding-left: 12px !important;
  padding-right: 12px !important;
}

/* 行悬浮效果 */
.el-table .el-table__row {
  transition: background-color 0.15s ease;
}
.el-table .el-table__row:hover td.el-table__cell {
  background-color: #f0f7ff !important;
}
.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background-color: #fafbfc;
}
.el-table--striped .el-table__body tr.el-table__row--striped:hover td.el-table__cell {
  background-color: #f0f7ff !important;
}

/* 操作列按钮组 */
.action-btns {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  flex-wrap: nowrap;
}
.action-btns .el-button.is-link {
  padding: 0 6px !important;
  font-size: 12px !important;
  height: 24px !important;
  border-radius: 4px !important;
  transition: all 0.15s ease;
}
.action-btns .el-button.is-link:hover {
  background: #f0f7ff !important;
}
.action-btns .el-button.is-link.el-button--danger:hover {
  background: #fef2f2 !important;
  color: #dc2626 !important;
}
.action-btns .el-button.is-link.el-button--warning:hover {
  background: #fffbeb !important;
  color: #d97706 !important;
}
.action-btns .el-button.is-link.el-button--success:hover {
  background: #f0fdf4 !important;
  color: #16a34a !important;
}

/* 分隔线 */
.action-divider {
  display: inline-block;
  width: 1px;
  height: 14px;
  background: #e2e8f0;
  margin: 0 2px;
  vertical-align: middle;
}

/* 状态标签统一 */
.el-tag {
  border-radius: 4px !important;
  font-weight: 500 !important;
}

/* 分页居中 */
.el-pagination {
  font-weight: 400 !important;
}
.el-pagination.is-background .el-pager li:not(.is-disabled).is-active {
  background: #409eff !important;
  font-weight: 600 !important;
}

/* 搜索表单 */
.search-form {
  margin-bottom: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid #f0f2f5;
}
.search-form .el-form-item {
  margin-bottom: 0;
}
/* 搜索表单下拉框统一加宽，避免选中后文字显示不全 */
.search-form .el-select {
  width: 170px;
}
.search-form .el-input {
  width: 170px;
}

/* 快捷筛选 Tab */
.filter-tabs {
  margin-bottom: 12px;
}
.filter-tabs .el-radio-button__inner {
  border-radius: 20px !important;
  padding: 4px 16px !important;
  border: 1px solid #e2e8f0 !important;
  margin-right: 6px;
  font-size: 12px !important;
}
.filter-tabs .el-radio-button.is-active .el-radio-button__inner {
  background: #409eff !important;
  border-color: #409eff !important;
  color: #fff !important;
  box-shadow: none !important;
}

/* 统计卡片 */
.stat-card {
  border-radius: 8px;
  border-left: 4px solid #409eff;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}
</style>