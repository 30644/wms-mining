<template>
  <div class="demand-forecast">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>需求预测看板</span>
          <div>
            <el-select v-model="days" size="small" style="width: 120px; margin-right: 8px" @change="loadData">
              <el-option label="近30天" :value="30" />
              <el-option label="近60天" :value="60" />
              <el-option label="近90天" :value="90" />
            </el-select>
            <el-button @click="loadData" :loading="loading">刷新</el-button>
          </div>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>消耗概况</template>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="统计周期">{{ days }}天</el-descriptions-item>
              <el-descriptions-item label="当前周期消耗">{{ comparison.current_period?.total_consumption || 0 }}</el-descriptions-item>
              <el-descriptions-item label="上期消耗">{{ comparison.previous_period?.total_consumption || 0 }}</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>

      <h3 style="margin-top: 24px">Top N 物料消耗对比</h3>
      <div ref="chartRef" style="width: 100%; height: 400px"></div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, nextTick } from "vue";
import * as echarts from "echarts";
import { inventoryAPI } from "@/api/services";

export default {
  name: "DemandForecast",
  setup() {
    const loading = ref(false);
    const days = ref(30);
    const comparison = ref({});
    const chartRef = ref(null);
    let chart = null;

    const loadData = async () => {
      loading.value = true;
      try {
        const res = await inventoryAPI.getConsumptionComparison({ days: days.value, top_n: 10 });
        comparison.value = res.data || {};
        nextTick(() => renderChart(comparison.value.items || []));
      } catch (e) {
        console.error(e);
      } finally {
        loading.value = false;
      }
    };

    const renderChart = (items) => {
      if (!chartRef.value) return;
      chart?.dispose();
      chart = echarts.init(chartRef.value);
      const names = items.map((i) => i.material_name || i.material_code);
      const currentData = items.map((i) => i.current_qty);
      const previousData = items.map((i) => i.previous_qty);
      chart.setOption({
        tooltip: { trigger: "axis" },
        legend: { data: ["当前周期", "上期"] },
        xAxis: { type: "category", data: names, axisLabel: { rotate: 30 } },
        yAxis: { type: "value" },
        series: [
          { name: "当前周期", type: "bar", data: currentData, itemStyle: { color: "#409eff" } },
          { name: "上期", type: "bar", data: previousData, itemStyle: { color: "#dcdfe6" } },
        ],
      });
    };

    onMounted(() => loadData());
    onBeforeUnmount(() => chart?.dispose());

    return { loading, days, comparison, chartRef, loadData };
  },
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
h3 {
  margin-bottom: 12px;
}
</style>
