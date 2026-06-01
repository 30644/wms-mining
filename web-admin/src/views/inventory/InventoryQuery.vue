<template>
  <div class="inventory-query">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存查询</span>
        </div>
      </template>

      <!-- 搜索区域 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="仓库">
          <el-select
            v-model="searchForm.warehouse_id"
            placeholder="请选择"
            clearable
            style="width: 150px"
            @change="loadData"
          >
            <el-option
              v-for="w in warehouses"
              :key="w.id"
              :label="w.warehouse_name"
              :value="w.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="物料编码">
          <el-input
            v-model="searchForm.material_code"
            placeholder="请输入物料编码"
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
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-card
        class="inventory-chart-card"
        shadow="hover"
        style="margin-bottom: 20px"
      >
        <div class="chart-header">
          <div>
            <div class="chart-title">现存量可视化</div>
            <div class="chart-subtitle">
              支持按分类 / 按仓库切换展示，直观查看库存结构
            </div>
          </div>
          <div class="chart-controls">
            <el-radio-group
              v-model="chartMode"
              @change="loadChartData"
              size="small"
            >
              <el-radio-button label="category">分类视图</el-radio-button>
              <el-radio-button label="warehouse">仓库视图</el-radio-button>
            </el-radio-group>
            <el-select
              v-model="chartFilters.warehouse_id"
              placeholder="筛选仓库"
              clearable
              @change="loadChartData"
              style="width: 180px; margin-left: 16px"
            >
              <el-option
                v-for="w in warehouses"
                :key="w.id"
                :label="w.warehouse_name || w.name"
                :value="w.id"
              />
            </el-select>
            <el-select
              v-if="chartMode === 'category'"
              v-model="chartFilters.category_id"
              placeholder="筛选分类"
              clearable
              @change="loadChartData"
              style="width: 180px; margin-left: 16px"
            >
              <el-option
                v-for="c in categories"
                :key="c.id"
                :label="c.name"
                :value="c.id"
              />
            </el-select>
          </div>
        </div>

        <div class="chart-summary-row">
          <div class="summary-card">
            <div class="summary-label">总现存量</div>
            <div class="summary-value">{{ formattedTotalQuantity }}</div>
          </div>
          <div class="summary-card">
            <div class="summary-label">库存种类</div>
            <div class="summary-value">{{ summaryStats.skuCount }}</div>
          </div>
          <div class="summary-card">
            <div class="summary-label">数据来源</div>
            <div class="summary-value">实时库存台账</div>
          </div>
        </div>

        <div class="chart-wrapper" ref="chartRef"></div>
      </el-card>

      <!-- 表格 -->
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="warehouse_name" label="仓库" width="120" />
        <el-table-column prop="area_name" label="库区" width="100" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column
          prop="material_name"
          label="物料名称"
          min-width="150"
        />
        <el-table-column prop="specification" label="规格型号" width="120" />
        <el-table-column prop="quantity" label="库存数量" width="100" />
        <el-table-column prop="unit" label="单位" width="60" />
        <el-table-column prop="safety_stock" label="安全库存" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag
              v-if="row.quantity < row.safety_stock"
              type="danger"
              size="small"
              >低于安全库存</el-tag
            >
            <el-tag v-else type="success" size="small">正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)"
              >详情</el-button
            >
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        :current-page="pagination.page"
        :page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="库存详情" width="700px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="仓库">{{
          currentRow.warehouse_name
        }}</el-descriptions-item>
        <el-descriptions-item label="库区">{{
          currentRow.area_name
        }}</el-descriptions-item>
        <el-descriptions-item label="物料编码">{{
          currentRow.material_code
        }}</el-descriptions-item>
        <el-descriptions-item label="物料名称">{{
          currentRow.material_name
        }}</el-descriptions-item>
        <el-descriptions-item label="规格型号">{{
          currentRow.specification
        }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{
          currentRow.unit
        }}</el-descriptions-item>
        <el-descriptions-item label="库存数量">{{
          currentRow.quantity
        }}</el-descriptions-item>
        <el-descriptions-item label="安全库存">{{
          currentRow.safety_stock
        }}</el-descriptions-item>
        <el-descriptions-item label="可用数量">{{
          currentRow.available_quantity
        }}</el-descriptions-item>
        <el-descriptions-item label="锁定数量">{{
          currentRow.locked_quantity
        }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from "vue";
import * as echarts from "echarts";
import { inventoryAPI, warehouseAPI, materialAPI } from "@/api/services";

export default {
  name: "InventoryQuery",
  setup() {
    const loading = ref(false);
    const detailVisible = ref(false);
    const tableData = ref([]);
    const warehouses = ref([]);
    const categories = ref([]);
    const chartMode = ref("category");
    const chartFilters = reactive({
      warehouse_id: "",
      category_id: "",
    });
    const chartData = ref([]);
    const chartRef = ref(null);
    let chartInstance = null;
    const currentRow = ref({});

    const searchForm = reactive({
      warehouse_id: "",
      material_code: "",
      material_name: "",
    });

    const pagination = reactive({
      page: 1,
      pageSize: 20,
      total: 0,
    });

    const summaryStats = reactive({
      totalQuantity: 0,
      skuCount: 0,
    });

    const formattedTotalQuantity = computed(() => {
      return `${summaryStats.totalQuantity.toFixed(2)} 件`;
    });

    const normalizeList = (res) => {
      if (!res || !res.data) return [];
      return res.data.list || res.data || [];
    };

    const buildChartData = () => {
      const map = {};
      const keyField =
        chartMode.value === "warehouse" ? "warehouse_name" : "category_name";

      chartData.value.forEach((item) => {
        const key = item[keyField] || "未分类";
        if (!map[key]) {
          map[key] = { name: key, quantity: 0 };
        }
        map[key].quantity += item.quantity || 0;
      });

      return Object.values(map).sort((a, b) => b.quantity - a.quantity);
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const params = {
          ...searchForm,
          page: pagination.page,
          page_size: pagination.pageSize,
        };
        // 搜索时同步图表筛选条件
        chartFilters.warehouse_id = searchForm.warehouse_id;
        const res = await inventoryAPI.query(params);
        tableData.value = normalizeList(res);
        pagination.total = res.data?.total || 0;
        // 搜索后同步刷新图表
        await loadChartData();
      } catch (error) {
        console.error("加载失败:", error);
      } finally {
        loading.value = false;
      }
    };

    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list({ skip: 0, limit: 999 });
        warehouses.value = normalizeList(res);
      } catch (error) {
        console.error("加载仓库失败:", error);
      }
    };

    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategories();
        categories.value = res.data || [];
      } catch (error) {
        console.error("加载分类失败:", error);
      }
    };

    const loadChartData = async () => {
      try {
        const params = {
          warehouse_id: searchForm.warehouse_id || chartFilters.warehouse_id || undefined,
          page: 1,
          page_size: 9999,
        };
        if (searchForm.material_code) params.material_code = searchForm.material_code;
        if (searchForm.material_name) params.material_name = searchForm.material_name;
        if (chartMode.value === "category") {
          params.category_id = chartFilters.category_id || undefined;
        }

        const res = await inventoryAPI.query(params);
        const list = res.data?.list || [];
        chartData.value = list;
        summaryStats.totalQuantity = list.reduce(
          (sum, item) => sum + (item.quantity || 0),
          0,
        );
        summaryStats.skuCount = new Set(
          list.map((item) => item.material_id),
        ).size;
        updateChart();
      } catch (error) {
        console.error("加载可视化数据失败:", error);
      }
    };

    const initChart = () => {
      if (chartRef.value) {
        chartInstance = echarts.init(chartRef.value);
        updateChart();
        window.addEventListener("resize", resizeChart);
      }
    };

    const resizeChart = () => {
      if (chartInstance) {
        chartInstance.resize();
      }
    };

    const updateChart = () => {
      if (!chartInstance) return;

      const list = buildChartData();
      const option = {
        color: ["#00d3ff", "#5f7cff", "#a52bff", "#22c3ff", "#ff8a00"],
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const item = params[0];
            return `${item.name}<br/>现存量：${item.value.toFixed(2)} 件`;
          },
        },
        xAxis: {
          type: "category",
          data: list.map((item) => item.name),
          axisLabel: {
            color: "#fff",
            rotate: 30,
            interval: 0,
          },
          axisLine: { lineStyle: { color: "#3f6ef5" } },
          axisTick: { show: false },
        },
        yAxis: {
          type: "value",
          axisLabel: { color: "#fff" },
          splitLine: { lineStyle: { color: "rgba(255,255,255,0.12)" } },
          axisLine: { lineStyle: { color: "#3f6ef5" } },
        },
        grid: {
          left: "3%",
          right: "4%",
          bottom: "15%",
          top: "18%",
          containLabel: true,
        },
        series: [
          {
            type: "bar",
            data: list.map((item) => item.quantity),
            barWidth: "40%",
            itemStyle: {
              borderRadius: [4, 4, 0, 0],
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "#52b4ff" },
                { offset: 1, color: "#1b3f8f" },
              ]),
            },
          },
        ],
      };
      chartInstance.setOption(option);
    };

    const handleDetail = (row) => {
      currentRow.value = row;
      detailVisible.value = true;
    };

    const handleReset = () => {
      Object.assign(searchForm, {
        warehouse_id: "",
        material_code: "",
        material_name: "",
      });
      loadData();
    };

    onMounted(() => {
      loadData();
      loadWarehouses();
      loadCategories();
      loadChartData();
      initChart();
    });

    onBeforeUnmount(() => {
      if (chartInstance) {
        chartInstance.dispose();
        chartInstance = null;
      }
      window.removeEventListener("resize", resizeChart);
    });

    return {
      loading,
      detailVisible,
      tableData,
      warehouses,
      categories,
      chartMode,
      chartFilters,
      chartRef,
      searchForm,
      pagination,
      currentRow,
      summaryStats,
      formattedTotalQuantity,
      loadData,
      loadWarehouses,
      loadChartData,
      handleDetail,
      handleReset,
    };
  },
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.inventory-chart-card {
  background: linear-gradient(135deg, #0f1d43 0%, #15274f 100%);
  color: #fff;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
}

.chart-title {
  font-size: 16px;
  font-weight: 700;
  color: #ffffff;
}

.chart-subtitle {
  margin-top: 4px;
  color: rgba(255, 255, 255, 0.72);
}

.chart-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}

.chart-summary-row {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.summary-card {
  flex: 1;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 12px;
  padding: 16px;
}

.summary-label {
  color: rgba(255, 255, 255, 0.68);
  font-size: 12px;
}

.summary-value {
  margin-top: 8px;
  font-size: 24px;
  font-weight: 700;
}

.chart-wrapper {
  height: 320px;
  width: 100%;
  border-radius: 16px;
  background: rgba(0, 0, 0, 0.14);
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
