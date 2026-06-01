<template>
  <div class="pagination-container">
    <div class="pagination-info">
      <span>共</span>
      <span class="total-count">{{ total }}</span>
      <span>条记录</span>
    </div>
    <el-pagination
      v-model:current-page="currentPage"
      v-model:page-size="currentPageSize"
      :page-sizes="pageSizes"
      :total="total"
      :disabled="disabled"
      :small="small"
      layout="total, sizes, prev, pager, next, jumper"
      @size-change="handleSizeChange"
      @current-change="handleCurrentChange"
    />
  </div>
</template>

<script>
import { ref, watch } from "vue";

export default {
  name: "Pagination",
  props: {
    total: {
      type: Number,
      default: 0,
    },
    page: {
      type: Number,
      default: 1,
    },
    pageSize: {
      type: Number,
      default: 20,
    },
    pageSizes: {
      type: Array,
      default: () => [10, 20, 50, 100],
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    small: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["update:page", "update:pageSize", "change"],
  setup(props, { emit }) {
    const currentPage = ref(props.page);
    const currentPageSize = ref(props.pageSize);

    watch(
      () => props.page,
      (val) => {
        currentPage.value = val;
      },
    );

    watch(
      () => props.pageSize,
      (val) => {
        currentPageSize.value = val;
      },
    );

    const handleSizeChange = (val) => {
      emit("update:pageSize", val);
      emit("change", { page: 1, pageSize: val });
    };

    const handleCurrentChange = (val) => {
      emit("update:page", val);
      emit("change", { page: val, pageSize: currentPageSize.value });
    };

    return {
      currentPage,
      currentPageSize,
      handleSizeChange,
      handleCurrentChange,
    };
  },
};
</script>

<style scoped>
.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
}

.pagination-info {
  font-size: 13px;
  color: var(--text-secondary);
}

.total-count {
  margin: 0 4px;
  font-weight: 600;
  color: var(--text-primary);
}
</style>
