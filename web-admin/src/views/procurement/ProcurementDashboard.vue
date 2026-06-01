<template>
  <div class="procurement-dashboard">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>采购执行跟踪仪表板</span>
          <el-button @click="loadData" :loading="loading">刷新</el-button>
        </div>
      </template>

      <h3>全链路漏斗</h3>
      <div ref="funnelRef" style="width: 100%; height: 350px"></div>

      <h3 style="margin-top: 24px">本月概要</h3>
      <el-row :gutter="20" style="margin-bottom: 24px">
        <el-col :span="12">
          <el-statistic title="本月新增采购申请" :value="overview.this_month?.new_requests || 0" />
        </el-col>
        <el-col :span="12">
          <el-statistic title="本月完成入库" :value="overview.this_month?.completed_inbound || 0" />
        </el-col>
      </el-row>

      <h3>申请趋势（近30天）</h3>
      <div ref="trendRef" style="width: 100%; height: 300px"></div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, nextTick } from "vue";
import * as echarts from "echarts";
import { procurementAPI } from "@/api/services";

export default {
  name: "ProcurementDashboard",
  setup() {
    const loading = ref(false);
    const overview = ref({ funnel: {}, this_month: {} });
    const funnelRef = ref(null);
    const trendRef = ref(null);
    let funnelChart = null;
    let trendChart = null;

    const loadData = async () => {
      loading.value = true;
      try {
        const [ovRes, trendRes] = await Promise.all([
          procurementAPI.getDashboardOverview(),
          procurementAPI.getDashboardTrend({ days: 30 }),
        ]);
        overview.value = ovRes.data || {};
        nextTick(() => {
          renderFunnel(ovRes.data?.funnel || {});
          renderTrend(trendRes.data || []);
        });
      } catch (e) {
        console.error(e);
      } finally {
        loading.value = false;
      }
    };

    const renderFunnel = (funnel) => {
      if (!funnelRef.value) return;
      funnelChart?.dispose();
      funnelChart = echarts.init(funnelRef.value);
      const data = [
        { name: "待领导审核", value: funnel.pending_review || 0 },
        { name: "待采购处理", value: funnel.pending_procurement || 0 },
        { name: "采购中", value: funnel.in_progress || 0 },
        { name: "待到货", value: funnel.arrival_pending || 0 },
        { name: "已完成", value: funnel.completed || 0 },
      ];
      funnelChart.setOption({
        tooltip: { trigger: "item", formatter: "{b}: {c}" },
        series: [{
          type: "funnel",
          left: "10%", right: "10%",
          label: { formatter: "{b}\n({c})" },
          data,
        }],
      });
    };

    const renderTrend = (data) => {
      if (!trendRef.value) return;
      trendChart?.dispose();
      trendChart = echarts.init(trendRef.value);
      const dates = data.map((d) => d.date);
      const counts = data.map((d) => d.count);
      trendChart.setOption({
        tooltip: { trigger: "axis" },
        xAxis: { type: "category", data: dates, axisLabel: { rotate: 45 } },
        yAxis: { type: "value", minInterval: 1 },
        series: [{
          type: "bar", data: counts,
          itemStyle: { color: "#409eff" },
        }],
      });
    };

    onMounted(() => loadData());
    onBeforeUnmount(() => {
      funnelChart?.dispose();
      trendChart?.dispose();
    });

    return { loading, overview, funnelRef, trendRef, loadData };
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
