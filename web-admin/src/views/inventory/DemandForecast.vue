<template>
  <div class="demand-forecast">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>需求预测看板</span>
          <div>
            <el-switch v-model="useAI" active-text="AI预测" inactive-text="统计预测" style="margin-right: 12px" @change="loadData" />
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
              <el-descriptions-item label="变化率">
                <el-tag :type="changeRateType" size="small">{{ comparisonChangeRate }}</el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>AI 预测摘要</template>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="预测周期">{{ days }}天</el-descriptions-item>
              <el-descriptions-item label="预测总消耗">{{ prediction.summary?.total_predicted ?? '-' }}</el-descriptions-item>
              <el-descriptions-item label="整体趋势">
                <el-tag :type="trendTagType" size="small">{{ trendLabel }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="预测来源">
                <el-tag :type="prediction.ai_generated ? 'success' : 'warning'" size="small" effect="plain">
                  {{ prediction.ai_generated ? 'AI 智能预测' : '统计回退' }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="洞察分析">{{ prediction.summary?.insights || '-' }}</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>

      <h3 style="margin-top: 24px">Top N 物料消耗对比</h3>
      <div ref="chartRef" style="width: 100%; height: 420px"></div>

      <h3 style="margin-top: 24px">物料消耗预测明细</h3>
      <el-table :data="prediction.predictions || []" v-loading="predictionLoading" border stripe empty-text="暂无预测数据">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="140" sortable />
        <el-table-column prop="specification" label="规格型号" width="120" show-overflow-tooltip />
        <el-table-column prop="unit" label="单位" width="60" align="center" />
        <el-table-column prop="previous_qty" label="上期消耗" width="100" align="right" sortable />
        <el-table-column prop="current_qty" label="当前消耗" width="100" align="right" sortable />
        <el-table-column prop="predicted_qty" label="预测消耗" width="110" align="right" sortable>
          <template #default="{ row }">
            <span style="color: #409eff; font-weight: 600">{{ row.predicted_qty ?? '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="置信度" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="confidenceType(row.confidence)" size="small" effect="plain" round>
              {{ confidenceLabel(row.confidence) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="趋势" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="trendType(row.trend)" size="small">
              {{ trendIcon(row.trend) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="analysis" label="分析" min-width="120" show-overflow-tooltip />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from "vue";
import * as echarts from "echarts";
import { inventoryAPI } from "@/api/services";

export default {
  name: "DemandForecast",
  setup() {
    const loading = ref(false);
    const predictionLoading = ref(false);
    const days = ref(30);
    const useAI = ref(true);
    const comparison = ref({});
    const prediction = ref({ predictions: [], summary: {}, ai_generated: true });
    const chartRef = ref(null);
    let chart = null;

    const comparisonChangeRate = computed(() => {
      const cur = comparison.value.current_period?.total_consumption || 0;
      const prev = comparison.value.previous_period?.total_consumption || 0;
      if (prev === 0) return 'N/A';
      const pct = ((cur - prev) / prev * 100).toFixed(1);
      return `${pct > 0 ? '+' : ''}${pct}%`;
    });

    const changeRateType = computed(() => {
      const cur = comparison.value.current_period?.total_consumption || 0;
      const prev = comparison.value.previous_period?.total_consumption || 0;
      if (prev === 0) return 'info';
      const pct = (cur - prev) / prev;
      if (pct > 0.1) return 'danger';
      if (pct < -0.1) return 'success';
      return 'info';
    });

    const trendTagType = computed(() => {
      const t = prediction.value.summary?.overall_trend;
      if (t === 'up') return 'danger';
      if (t === 'down') return 'success';
      return 'info';
    });

    const trendLabel = computed(() => {
      const t = prediction.value.summary?.overall_trend;
      if (t === 'up') return '上升 ↑';
      if (t === 'down') return '下降 ↓';
      return '平稳 →';
    });

    const confidenceType = (val) => {
      const map = { high: 'success', medium: 'warning', low: 'danger' };
      return map[val] || 'info';
    };
    const confidenceLabel = (val) => {
      const map = { high: '高', medium: '中', low: '低' };
      return map[val] || val || '-';
    };
    const trendType = (val) => {
      const map = { up: 'danger', down: 'success', stable: 'info' };
      return map[val] || 'info';
    };
    const trendIcon = (val) => {
      const map = { up: '上升 ↑', down: '下降 ↓', stable: '→' };
      return map[val] || val || '-';
    };

    const loadData = async () => {
      loading.value = true;
      predictionLoading.value = true;
      try {
        const params = { days: days.value, top_n: 10 };
        const [compRes, predRes] = await Promise.all([
          inventoryAPI.getConsumptionComparison(params),
          inventoryAPI.getAIConsumptionPrediction({ ...params, use_ai: useAI.value }),
        ]);
        comparison.value = compRes.data || {};
        const predData = predRes.data || {};
        prediction.value = predData.prediction || { predictions: [], summary: {}, ai_generated: true };
        nextTick(() => renderChart());
      } catch (e) {
        console.error(e);
      } finally {
        loading.value = false;
        predictionLoading.value = false;
      }
    };

    const renderChart = () => {
      if (!chartRef.value) return;
      chart?.dispose();
      chart = echarts.init(chartRef.value);

      const items = comparison.value.items || [];
      const names = items.map((i) => i.material_name || i.material_code);
      const currentData = items.map((i) => i.current_qty);
      const previousData = items.map((i) => i.previous_qty);

      // 合并预测数据
      const predList = prediction.value.predictions || [];
      const predMap = {};
      predList.forEach((p) => { predMap[p.material_id] = p.predicted_qty; });
      const predictedData = items.map((i) => predMap[i.material_id] || null);

      chart.setOption({
        tooltip: { trigger: "axis" },
        legend: { data: ["当前周期", "上期", "AI 预测"] },
        xAxis: { type: "category", data: names, axisLabel: { rotate: 30 } },
        yAxis: { type: "value" },
        series: [
          { name: "当前周期", type: "bar", data: currentData, itemStyle: { color: "#409eff" } },
          { name: "上期", type: "bar", data: previousData, itemStyle: { color: "#dcdfe6" } },
          {
            name: "AI 预测",
            type: "bar",
            data: predictedData,
            itemStyle: { color: "#67c23a" },
            barGap: "10%",
          },
        ],
      });
    };

    onMounted(() => loadData());
    onBeforeUnmount(() => chart?.dispose());

    return {
      loading, predictionLoading, days, useAI, comparison, prediction, chartRef,
      comparisonChangeRate, changeRateType, trendTagType, trendLabel,
      confidenceType, confidenceLabel, trendType, trendIcon, loadData,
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
h3 {
  margin-bottom: 12px;
}
</style>
