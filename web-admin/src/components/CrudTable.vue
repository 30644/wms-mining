<template>
  <div class="crud-table">
    <!-- 工具栏 -->
    <div class="crud-toolbar" v-if="$slots.toolbar || title || $slots.actions">
      <div class="crud-toolbar-left">
        <span v-if="title" class="crud-title">{{ title }}</span>
        <slot name="toolbar" />
      </div>
      <div class="crud-toolbar-right">
        <slot name="actions" />
      </div>
    </div>

    <!-- 表格 -->
    <TableScrollWrapper>
    <el-table
      ref="tableRef"
      :data="data"
      v-loading="loading"
      border
      stripe
      style="width: 100%"
      :max-height="maxHeight"
      :row-class-name="rowClassName"
      :header-cell-style="headerCellStyle"
      @selection-change="$emit('selectionChange', $event)"
      @row-click="$emit('rowClick', $event)"
    >
      <el-table-column v-if="showSelection" type="selection" width="44" align="center" />
      <el-table-column v-if="showIndex" type="index" label="序号" width="56" align="center" />
      <slot />
      <template #empty>
        <el-empty :description="emptyText" :image-size="72" />
      </template>
    </el-table>
    </TableScrollWrapper>

    <!-- 分页 -->
    <div class="crud-pagination" v-if="showPagination">
      <el-pagination
        :current-page="page"
        :page-size="pageSize"
        :total="total"
        :page-sizes="pageSizes"
        :layout="paginationLayout"
        background
        small
        @current-change="$emit('update:page', $event); $emit('pageChange', $event)"
        @size-change="$emit('update:pageSize', $event); $emit('sizeChange', $event)"
      />
    </div>
  </div>
</template>

<script>
import TableScrollWrapper from '@/components/TableScrollWrapper.vue'

export default {
  name: 'CrudTable',
  components: { TableScrollWrapper },
  props: {
    data: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false },
    title: { type: String, default: '' },
    total: { type: Number, default: 0 },
    page: { type: Number, default: 1 },
    pageSize: { type: Number, default: 20 },
    pageSizes: { type: Array, default: () => [10, 20, 50, 100] },
    showSelection: { type: Boolean, default: false },
    showIndex: { type: Boolean, default: true },
    showPagination: { type: Boolean, default: true },
    maxHeight: { type: [Number, String], default: null },
    emptyText: { type: String, default: '暂无数据' },
    paginationLayout: { type: String, default: 'total, sizes, prev, pager, next, jumper' },
    rowClassName: { type: [String, Function], default: '' },
  },
  emits: ['selectionChange', 'rowClick', 'update:page', 'update:pageSize', 'pageChange', 'sizeChange'],
  computed: {
    headerCellStyle() {
      return {
        background: '#f5f7fa',
        color: '#1e293b',
        fontWeight: 600,
        fontSize: '13px',
        borderBottom: '2px solid #e8ecf1',
      }
    },
  },
}
</script>

<style scoped>
.crud-table {
  width: 100%;
}
.crud-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}
.crud-toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.crud-toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
.crud-title {
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
  position: relative;
  padding-left: 12px;
}
.crud-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 16px;
  background: #409eff;
  border-radius: 2px;
}
.crud-pagination {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
  margin-top: 4px;
}

/* 表格内边距优化 */
:deep(.el-table .cell) {
  padding-left: 10px;
  padding-right: 10px;
}
:deep(.el-table th.el-table__cell) {
  padding: 8px 0;
}
:deep(.el-table td.el-table__cell) {
  padding: 7px 0;
}
</style>
