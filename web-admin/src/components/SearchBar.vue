<template>
  <div class="search-bar">
    <el-form :inline="true" :model="searchForm" class="search-form">
      <slot></slot>
      <el-form-item>
        <el-button type="primary" @click="handleSearch" :loading="loading">
          <el-icon><Search /></el-icon>
          搜索
        </el-button>
        <el-button @click="handleReset">
          <el-icon><Refresh /></el-icon>
          重置
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script>
import { Search, Refresh } from "@element-plus/icons-vue";

export default {
  name: "SearchBar",
  components: { Search, Refresh },
  props: {
    modelValue: {
      type: Object,
      default: () => ({}),
    },
    loading: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["search", "reset", "update:modelValue"],
  setup(props, { emit }) {
    const searchForm = props.modelValue;

    const handleSearch = () => {
      emit("search", { ...searchForm });
    };

    const handleReset = () => {
      emit("reset");
    };

    return {
      searchForm,
      handleSearch,
      handleReset,
    };
  },
};
</script>

<style scoped>
.search-bar {
  margin-bottom: 16px;
  padding: 12px 16px;
  background: #fafafa;
  border-radius: 4px;
  border: 1px solid var(--border-color);
}

.search-form {
  margin-bottom: 0;
}

.search-form .el-form-item {
  margin-bottom: 0;
}
</style>
