<template>
  <div class="report-dashboard">
    <!-- 操作按钮 -->
    <div class="dashboard-actions">
      <el-button type="warning" @click="$router.push('/report/fullscreen')">全屏大屏</el-button>
      <el-button type="primary" @click="exportPDF">导出PDF</el-button>
    </div>

    <!-- 统计卡片 + sparkline + 同比环比 -->
    <div class="stat-cards">
      <el-card shadow="hover" v-for="card in statCards" :key="card.label" :class="['stat-card', card.color]">
        <div class="stat-value" :title="String(card.value)">{{ card.value }}</div>
        <div class="stat-label">{{ card.label }}</div>
        <div v-if="card.growth !== undefined" class="stat-growth" :style="{color: card.growth >= 0 ? '#67c23a' : '#f56c6c'}">
          {{ card.growth >= 0 ? '↑' : '↓' }}{{ Math.abs(card.growth) }}%
          <span class="growth-hint">{{ card.growthLabel }}</span>
        </div>
        <div :ref="el => { if (el && card.sparkKey) sparkRefs[card.sparkKey] = el }" class="stat-spark"></div>
      </el-card>
    </div>

    <!-- 图表行1: 趋势 + 部门饼图 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <el-card header="出库趋势（近12月+预测）">
          <div ref="trendChartRef" class="rpt-chart"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="部门领料占比">
          <div ref="deptPieRef" class="rpt-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表行2: TOP10 + 帕累托图 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <el-card header="TOP10 高频出库物料">
          <div ref="freqBarRef" class="rpt-chart"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="ABC 帕累托分析">
          <div ref="paretoRef" class="rpt-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表行3: 采购准时率 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="24">
        <el-card header="采购准时率（按供应商）">
          <div ref="ontimeRef" class="rpt-chart"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick, computed } from 'vue'
import { reportAPI } from '@/api/services'
import * as echarts from 'echarts'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'

export default {
  name: 'ReportDashboard',
  setup() {
    const trendChartRef = ref(null)
    const deptPieRef = ref(null)
    const freqBarRef = ref(null)
    const paretoRef = ref(null)
    const ontimeRef = ref(null)
    const sparkRefs = reactive({})
    const charts = []

    const stats = reactive({
      month_outbound_count: 0, month_cost: 0, total_inventory_value: 0,
      pending_approvals: 0, pending_purchases: 0, pending_alerts: 0,
    })

    const growth = reactive({ mom_qty: 0, mom_amt: 0 })

    const statCards = computed(() => [
      { label: '本月出库次数', value: stats.month_outbound_count, color: 'blue', sparkKey: 'qty', growth: growth.mom_qty, growthLabel: '环比' },
      { label: '本月出库金额', value: '¥' + (stats.month_cost || 0).toLocaleString(), color: 'green', sparkKey: 'amt', growth: growth.mom_amt, growthLabel: '环比' },
      { label: '库存总价值', value: '¥' + (stats.total_inventory_value || 0).toLocaleString(), color: 'purple' },
      { label: '待审批出库', value: stats.pending_approvals, color: 'orange' },
      { label: '待审批采购', value: stats.pending_purchases, color: 'orange' },
      { label: '库存预警', value: stats.pending_alerts, color: 'red' },
    ])

    function initChart(refEl) {
      if (!refEl.value) return null
      const c = echarts.init(refEl.value)
      charts.push(c)
      return c
    }

    function resizeAll() { charts.forEach(c => { try { c.resize() } catch(e){} }) }

    async function loadAll() {
      try {
        const [dashRes, yoyRes, sparkRes] = await Promise.all([
          reportAPI.dashboard(), reportAPI.yoyMom(), reportAPI.sparkline()
        ])
        Object.assign(stats, dashRes.data)
        if (yoyRes.data?.mom) {
          growth.mom_qty = yoyRes.data.mom.quantity_growth_pct
          growth.mom_amt = yoyRes.data.mom.amount_growth_pct
        }
        await nextTick()
        renderSparklines(sparkRes.data)
        // 图表在 nextTick 后渲染
      } catch (e) { console.error(e) }
    }

    function renderSparklines(sparkData) {
      Object.keys(sparkRefs).forEach(key => {
        const el = sparkRefs[key]; if (!el) return
        try { echarts.dispose(el) } catch(e){}
        const c = echarts.init(el)
        const data = key === 'amt' ? (sparkData.daily_amount || []) : (sparkData.daily_quantity || [])
        const vals = data.map(d => key === 'amt' ? d.amount : d.qty)
        c.setOption({
          grid: { left: 0, right: 0, top: 0, bottom: 0 },
          xAxis: { show: false, data: data.map(d => d.day) },
          yAxis: { show: false, min: Math.min(...vals, 0) * 0.9 },
          series: [{ type: 'line', data: vals, smooth: true, symbol: 'none', lineStyle: { width: 2, color: '#409eff' }, areaStyle: { color: 'rgba(64,158,255,0.12)' } }]
        })
      })
    }

    async function loadTrend() {
      try {
        const res = await reportAPI.consumptionTrend({ months: 12 })
        const data = res.data
        const c = initChart(trendChartRef)
        if (!c) return
        c.setOption({
          tooltip: { trigger: 'axis' },
          legend: { data: ['出库量', '预测量'] },
          xAxis: { type: 'category', data: [...data.history.map(h => h.period), ...data.prediction.map(p => p.period)] },
          yAxis: { type: 'value', name: '数量' },
          series: [
            { name: '出库量', type: 'line', data: [...data.history.map(h => h.total_quantity), ...Array(data.prediction.length).fill(null)], smooth: true, itemStyle: { color: '#409eff' } },
            { name: '预测量', type: 'line', data: [...Array(data.history.length).fill(null), ...data.prediction.map(p => p.predicted_quantity)], smooth: true, lineStyle: { type: 'dashed' }, itemStyle: { color: '#e6a23c' } },
          ]
        })
      } catch (e) { console.error(e) }
    }

    async function loadDeptPie() {
      try {
        const res = await reportAPI.departmentComparison({})
        const depts = res.data.departments || []
        const c = initChart(deptPieRef)
        if (!c) return
        c.setOption({
          tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
          series: [{
            type: 'pie', radius: ['40%', '70%'], center: ['50%', '55%'],
            data: depts.slice(0, 8).map(d => ({ name: d.department, value: d.total_amount })),
            label: { formatter: '{b}\n{d}%' },
          }]
        })
      } catch (e) { console.error(e) }
    }

    async function loadFreqBar() {
      try {
        const res = await reportAPI.outboundFrequency({ period: '', top_n: 10 })
        const data = res.data || []
        const c = initChart(freqBarRef)
        if (!c) return
        c.setOption({
          tooltip: { trigger: 'axis' },
          xAxis: { type: 'category', data: data.map(d => d.material_code), axisLabel: { rotate: 30 } },
          yAxis: { type: 'value', name: '出库次数' },
          series: [{ type: 'bar', data: data.map(d => d.outbound_count), itemStyle: { color: '#409eff' } }]
        })
      } catch (e) { console.error(e) }
    }

    async function loadPareto() {
      try {
        const res = await reportAPI.abcAnalysis({})
        const data = (res.data || []).sort((a, b) => b.total_amount - a.total_amount).slice(0, 15)
        const amounts = data.map(d => d.total_amount)
        const cumPct = []
        let cum = 0; const total = amounts.reduce((s, v) => s + v, 0) || 1
        amounts.forEach(v => { cum += v; cumPct.push(+(cum / total * 100).toFixed(1)) })
        const c = initChart(paretoRef)
        if (!c) return
        c.setOption({
          tooltip: { trigger: 'axis' },
          legend: { data: ['金额', '累计占比', '80%线'] },
          xAxis: { type: 'category', data: data.map(d => d.material_code), axisLabel: { rotate: 30, fontSize: 10 } },
          yAxis: [
            { type: 'value', name: '¥' },
            { type: 'value', name: '%', max: 100 },
          ],
          series: [
            { name: '金额', type: 'bar', data: amounts, itemStyle: { color: '#409eff' } },
            { name: '累计占比', type: 'line', yAxisIndex: 1, data: cumPct, smooth: true, itemStyle: { color: '#f56c6c' } },
            { name: '80%线', type: 'line', yAxisIndex: 1, data: Array(data.length).fill(80), lineStyle: { type: 'dashed', color: '#e6a23c', width: 1 }, symbol: 'none' },
          ]
        })
      } catch (e) { console.error(e) }
    }

    async function loadOntime() {
      try {
        const res = await reportAPI.procurementOntime()
        const suppliers = (res.data?.suppliers || []).slice(0, 12)
        const c = initChart(ontimeRef)
        if (!c) return
        c.setOption({
          tooltip: { trigger: 'axis' },
          legend: { data: ['准时率', '偏差天数'] },
          xAxis: { type: 'category', data: suppliers.map(s => s.supplier_name), axisLabel: { rotate: 20, fontSize: 11 } },
          yAxis: [
            { type: 'value', name: '%', max: 100 },
            { type: 'value', name: '天' },
          ],
          series: [
            { name: '准时率', type: 'bar', data: suppliers.map(s => s.ontime_rate), itemStyle: { color: '#67c23a' } },
            { name: '偏差天数', type: 'line', yAxisIndex: 1, data: suppliers.map(s => s.avg_deviation_days), itemStyle: { color: '#f56c6c' }, symbol: 'diamond' },
          ]
        })
      } catch (e) { console.error(e) }
    }

    async function exportPDF() {
      try {
        const el = document.querySelector('.report-dashboard')
        const canvas = await html2canvas(el, { backgroundColor: '#fff', scale: 2 })
        const img = canvas.toDataURL('image/png')
        const pdf = new jsPDF('landscape', 'mm', 'a4')
        const w = pdf.internal.pageSize.getWidth()
        const h = (canvas.height * w) / canvas.width
        pdf.addImage(img, 'PNG', 0, 0, w, h)
        pdf.save(`报表仪表盘_${new Date().toISOString().slice(0,10)}.pdf`)
      } catch (e) { console.error(e) }
    }

    onMounted(async () => {
      await loadAll()
      await nextTick()
      loadTrend(); loadDeptPie(); loadFreqBar(); loadPareto(); loadOntime()
      setTimeout(resizeAll, 500)
      window.addEventListener('resize', resizeAll)
    })

    onBeforeUnmount(() => {
      window.removeEventListener('resize', resizeAll)
      charts.forEach(c => { try { c.dispose() } catch(e){} })
    })

    return { statCards, trendChartRef, deptPieRef, freqBarRef, paretoRef, ontimeRef, sparkRefs, exportPDF }
  }
}
</script>

<style scoped>
.dashboard-actions { text-align: right; margin-bottom: 12px; }

/* 统计卡片：按屏幕宽度自适应列数，避免 6 张卡在 1366 屏被挤扁 */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}
.stat-card { text-align: center; }
.stat-card :deep(.el-card__body) { padding: 14px 10px !important; }
.stat-value {
  font-size: clamp(15px, 1.4vw, 22px); font-weight: 700;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.stat-label { font-size: 12.5px; color: #909399; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.stat-growth { font-size: 12px; font-weight: 600; margin-top: 2px; }
.growth-hint { font-weight: 400; color: #909399; margin-left: 2px; }
.stat-spark { height: 34px; margin-top: 2px; }
.stat-card.blue .stat-value { color: #409eff; }
.stat-card.green .stat-value { color: #67c23a; }
.stat-card.purple .stat-value { color: #9b59b6; }
.stat-card.orange .stat-value { color: #e6a23c; }
.stat-card.red .stat-value { color: #f56c6c; }
.chart-row { margin-bottom: 16px; }
.rpt-chart { height: clamp(240px, 32vh, 340px); width: 100%; }

/* 中等屏幕：3 列 x 2 行 */
@media (max-width: 1500px) {
  .stat-cards { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 900px) {
  .stat-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .stat-card :deep(.el-card__body) { padding: 10px 8px !important; }
  .stat-value { font-size: 17px; }
  .stat-label { font-size: 11.5px; }
  .stat-spark { height: 26px; }
  /* 图表行：单列 */
  .chart-row .el-col { flex: 0 0 100% !important; max-width: 100% !important; margin-bottom: 8px !important; }
}
</style>
