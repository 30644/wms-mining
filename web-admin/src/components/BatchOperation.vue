<template>
  <div class="batch-operation">
    <el-checkbox
      v-model="checkAll"
      :indeterminate="isIndeterminate"
      @change="handleCheckAll"
      :disabled="disabled"
    >
      全选
    </el-checkbox>
    <span class="selected-info">已选 {{ selectedIds.length }} 项</span>

    <div class="batch-actions">
      <slot :selected="selectedIds" :selectedRows="selectedRows"></slot>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from "vue";

export default {
  name: "BatchOperation",
  props: {
    data: {
      type: Array,
      default: () => [],
    },
    modelValue: {
      type: Array,
      default: () => [],
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    // 指定哪一列作为ID
    rowKey: {
      type: String,
      default: "id",
    },
  },
  emits: ["update:modelValue", "selection-change"],
  setup(props, { emit }) {
    const checkAll = ref(false);
    const isIndeterminate = ref(false);
    const selectedIds = ref([]);
    const selectedRows = ref([]);

    watch(
      () => props.modelValue,
      (val) => {
        selectedIds.value = val;
        updateStatus();
      },
      { immediate: true },
    );

    const updateStatus = () => {
      const total = props.data.length;
      const selected = selectedIds.value.length;

      checkAll.value = selected === total && total > 0;
      isIndeterminate.value = selected > 0 && selected < total;
    };

    const handleCheckAll = (val) => {
      selectedIds.value = val
        ? props.data.map((item) => item[props.rowKey])
        : [];
      selectedRows.value = val ? [...props.data] : [];
      emit("update:modelValue", selectedIds.value);
      emit("selection-change", selectedRows.value);
    };

    const handleSelectionChange = (rows) => {
      selectedRows.value = rows;
      selectedIds.value = rows.map((row) => row[props.rowKey]);
      emit("update:modelValue", selectedIds.value);
      emit("selection-change", rows);
      updateStatus();
    };

    const clearSelection = () => {
      selectedIds.value = [];
      selectedRows.value = [];
      checkAll.value = false;
      isIndeterminate.value = false;
    };

    return {
      checkAll,
      isIndeterminate,
      selectedIds,
      selectedRows,
      handleCheckAll,
      handleSelectionChange,
      clearSelection,
    };
  },
};
</script>

<style scoped>
.batch-operation {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #fafafa;
  border-radius: 4px;
}

.selected-info {
  font-size: 13px;
  color: var(--text-secondary);
}

.batch-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}
</style>
