// filepath: web-admin/src/views/report/InventorySummary.vue
<template>
  <div class="inventory-summary">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存汇总报表</span>
          <el-button type="primary" @click="handleExport">导出报表</el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <div class="search-area">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="仓库">
            <el-select
              v-model="searchForm.warehouse_id"
              placeholder="请选择"
              clearable
              style="width: 150px"
              @change="handleSearch"
            >
              <el-option
                v-for="item in warehouseList"
                :key="item.id"
                :label="item.name"
                :value="item.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="物料分类">
            <el-cascader
              v-model="searchForm.category_id"
              :options="categoryList"
              :props="{ checkStrictly: true, emitPath: false }"
              placeholder="请选择分类"
              clearable
            />
          </el-form-item>
          <el-form-item label="物料名称">
            <el-input
              v-model="searchForm.material_name"
              placeholder="请输入物料名称"
              clearable
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 统计卡片 -->
      <el-row :gutter="16" class="stat-row">
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-value">{{ stats.totalItems }}</div>
            <div class="stat-label">物料种类</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-value">{{ stats.totalQuantity }}</div>
            <div class="stat-label">库存总量</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-value">¥{{ stats.totalAmount }}</div>
            <div class="stat-label">库存金额</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-value">{{ stats.warehouseCount }}</div>
            <div class="stat-label">仓库数量</div>
          </div>
        </el-col>
      </el-row>

      <!-- 表格 -->
      <el-table :data="tableData" border stripe v-loading="loading">
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="180" sortable />
        <el-table-column prop="specification" label="规格型号" width="120" sortable />
        <el-table-column prop="unit" label="单位" width="60" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="120" sortable />
        <el-table-column prop="area_name" label="库区" width="100" sortable />
        <el-table-column prop="quantity" label="库存数量" width="100" sortable />
        <el-table-column prop="available_quantity" label="可用数量" width="100" sortable />
        <el-table-column prop="frozen_quantity" label="冻结数量" width="100" sortable />
        <el-table-column prop="unit_price" label="单价" width="100" sortable>
          <template #default="{ row }"> ¥{{ row.unit_price }} </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="金额" width="120" sortable>
          <template #default="{ row }"> ¥{{ row.total_amount }} </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { reportAPI, warehouseAPI, materialAPI } from "@/api/services";

export default {
  name: "InventorySummary",
  setup() {
    const loading = ref(false);
    const tableData = ref([]);
    const warehouseList = ref([]);
    const categoryList = ref([]);

    const searchForm = reactive({
      warehouse_id: null,
      category_id: null,
      material_name: "",
    });

    const pagination = reactive({
      page: 1,
      pageSize: 10,
      total: 0,
    });

    const stats = reactive({
      totalItems: 0,
      totalQuantity: 0,
      totalAmount: 0,
      warehouseCount: 0,
    });

    const loadWarehouseList = async () => {
      try {
        const res = await warehouseAPI.list();
        warehouseList.value = res.data.list || [];
      } catch (error) {
        console.error("加载仓库失败:", error);
      }
    };

    const loadCategoryList = async () => {
      try {
        const res = await materialAPI.getCategories();
        categoryList.value = res.data.list || [];
      } catch (error) {
        console.error("加载分类失败:", error);
      }
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const res = await reportAPI.getInventorySummary({
          ...searchForm,
          page: pagination.page,
          page_size: pagination.pageSize,
        });
        tableData.value = res.data.list || [];
        pagination.total = res.data.total || 0;
        // 统计信息
        stats.totalItems = res.data.stats?.total_items || 0;
        stats.totalQuantity = res.data.stats?.total_quantity || 0;
        stats.totalAmount = res.data.stats?.total_amount || 0;
        stats.warehouseCount = res.data.stats?.warehouse_count || 0;
      } catch (error) {
        console.error("加载失败:", error);
      } finally {
        loading.value = false;
      }
    };

    const handleSearch = () => {
      pagination.page = 1;
      loadData();
    };

    const handleReset = () => {
      Object.assign(searchForm, {
        warehouse_id: null,
        category_id: null,
        material_name: "",
      });
      handleSearch();
    };

    const handleExport = async () => {
      try {
        await reportAPI.exportReport("inventory-summary", searchForm);
        ElMessage.success("导出成功");
      } catch (error) {
        ElMessage.error("导出失败");
      }
    };

    onMounted(() => {
      loadWarehouseList();
      loadCategoryList();
      loadData();
    });

    return {
      loading,
      tableData,
      warehouseList,
      categoryList,
      searchForm,
      pagination,
      stats,
      handleSearch,
      handleReset,
      handleExport,
    };
  },
};
</script>

<style scoped>
.inventory-summary {
  padding: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-area {
  margin-bottom: 16px;
}

.stat-row {
  margin-bottom: 16px;
}

.stat-card {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #1a56db;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 8px;
}

.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
