<template>
  <div class="fullscreen-dashboard">
    <!-- 顶部标题栏 -->
    <div class="fs-header">
      <div class="fs-header-left">
        <div class="fs-logo-dot"></div>
        <h1 class="fs-title">矿山智能仓储数据大屏</h1>
      </div>
      <div class="fs-header-right">
        <div class="fs-time">{{ nowStr }}</div>
        <el-button circle size="small" @click="toggleFull" class="fs-btn">
          <el-icon><FullScreen v-if="!isFullscreen" /><Close v-else /></el-icon>
        </el-button>
        <el-button size="small" @click="exportPDF" class="fs-btn-export">导出PDF</el-button>
        <el-button circle size="small" @click="$router.back()" class="fs-btn">
          <el-icon><ArrowLeft /></el-icon>
        </el-button>
      </div>
    </div>

    <!-- KPI 统计卡片行 -->
    <div class="fs-kpi-row">
      <div class="kpi-card" v-for="k in kpis" :key="k.key">
        <div class="kpi-icon" :style="{background: k.color}">
          <el-icon :size="18"><component :is="k.icon" /></el-icon>
        </div>
        <div class="kpi-body">
          <div class="kpi-value" :style="{color: k.color}" :title="k.label">{{ k.value }}</div>
          <div class="kpi-label">{{ k.label }}</div>
        </div>
        <div :ref="el => { if (el) sparkRefs[k.key] = el }" class="kpi-spark"></div>
      </div>
    </div>

    <!-- 图表行1 -->
    <el-row :gutter="12" class="fs-chart-row row-main">
      <el-col :span="16">
        <div class="fs-panel">
          <div class="fs-panel-header">
            <span class="fs-panel-title">出库趋势 & 预测</span>
            <span class="fs-panel-hint">{{ trendSubtitle }}</span>
          </div>
          <div ref="trendRef" class="fs-chart"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="fs-panel">
          <div class="fs-panel-header">
            <span class="fs-panel-title">部门领料占比</span>
          </div>
          <div ref="deptPieRef" class="fs-chart"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表行2 -->
    <el-row :gutter="12" class="fs-chart-row row-sub">
      <el-col :span="8">
        <div class="fs-panel">
          <div class="fs-panel-header">
            <span class="fs-panel-title">TOP10 高频物料</span>
          </div>
          <div ref="topBarRef" class="fs-chart"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="fs-panel">
          <div class="fs-panel-header">
            <span class="fs-panel-title">消耗日历热力图</span>
          </div>
          <div ref="heatmapRef" class="fs-chart"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="fs-panel">
          <div class="fs-panel-header">
            <span class="fs-panel-title">ABC 帕累托分析</span>
          </div>
          <div ref="paretoRef" class="fs-chart"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 底部跑马灯 -->
    <div class="fs-marquee">
      <div class="marquee-label">最近出库</div>
      <div class="marquee-track">
        <div class="marquee-inner" :class="{ 'is-idle': marqueeList.length <= 3 }">
          <span v-for="(m, i) in marqueeLoop" :key="i" class="marquee-item">
            {{ m.material_name }} ×{{ m.total_quantity }}{{ m.unit }} → {{ m.department || '未指定' }}
            <span class="marquee-sep">|</span>
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { reportAPI } from '@/api/services'
import * as echarts from 'echarts'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'
import {
  FullScreen, Close, ArrowLeft, TrendCharts, Money, Box,
  Clock, Bell, DataLine
} from '@element-plus/icons-vue'

export default {
  name: 'FullScreenDashboard',
  components: { FullScreen, Close, ArrowLeft, TrendCharts, Money, Box, Clock, Bell, DataLine },
  setup() {
    const trendRef = ref(null); const deptPieRef = ref(null)
    const topBarRef = ref(null); const heatmapRef = ref(null)
    const paretoRef = ref(null)
    const sparkRefs = reactive({})
    const charts = []
    const nowStr = ref('')
    const isFullscreen = ref(false)
    const marqueeData = ref([])
    const trendSubtitle = ref('')
    let timer = null

    // 跑马灯：内容复制一份，避免滚到一半出现空白断层
    const marqueeList = computed(() => (marqueeData.value || []).slice(0, 20))
    const marqueeLoop = computed(() => [...marqueeList.value, ...marqueeList.value])

    // 金额缩写，避免卡片里数字太长换行
    const fmtMoney = (v) => {
      const n = Number(v) || 0
      if (Math.abs(n) >= 100000000) return '¥' + (n / 100000000).toFixed(2) + '亿'
      if (Math.abs(n) >= 10000) return '¥' + (n / 10000).toFixed(1) + '万'
      return '¥' + n.toLocaleString()
    }

    const kpis = reactive([
      { key: 'qty', label: '本月出库次数', value: '--', color: '#409eff', icon: TrendCharts },
      { key: 'amt', label: '本月出库金额', value: '--', color: '#67c23a', icon: Money },
      { key: 'inv', label: '库存总价值', value: '--', color: '#e6a23c', icon: Box },
      { key: 'appr', label: '待审批', value: '--', color: '#f56c6c', icon: Clock },
      { key: 'alert', label: '库存预警', value: '--', color: '#9b59b6', icon: Bell },
      { key: 'mom', label: '环比增长率', value: '--', color: '#36cfc9', icon: DataLine },
    ])

    // ---- 工具函数 ----
    function initChart(el) {
      if (!el) return null
      const inst = echarts.getInstanceByDom(el)
      if (inst) inst.dispose()
      const c = echarts.init(el)
      charts.push(c)
      return c
    }
    function updateClock() { nowStr.value = new Date().toLocaleString() }
    function hexToRgba(hex, alpha) {
      if (typeof hex !== 'string' || hex[0] !== '#' || hex.length < 7) return hex
      const r = parseInt(hex.slice(1, 3), 16)
      const g = parseInt(hex.slice(3, 5), 16)
      const b = parseInt(hex.slice(5, 7), 16)
      return `rgba(${r},${g},${b},${alpha})`
    }
    const axisStyle = { axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }, axisTick: { show: false }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.04)' } } }

    // ---- API ----
    async function fetchAll() {
      const [dashRes, trendRes, deptRes, freqRes, abcRes, sparkRes, yoyRes] = await Promise.all([
        reportAPI.dashboard(), reportAPI.consumptionTrend({ months: 12 }),
        reportAPI.departmentComparison({}), reportAPI.outboundFrequency({ period: '', top_n: 10 }),
        reportAPI.abcAnalysis({}), reportAPI.sparkline(), reportAPI.yoyMom(),
      ])
      let heatData = []
      const now = new Date()
      try {
        const hRes = await reportAPI.calendarHeatmap({ year: now.getFullYear(), month: now.getMonth() + 1 })
        heatData = hRes.data || []
      } catch(e){}
      return {
        dash: dashRes.data || {}, trend: trendRes.data || {}, dept: deptRes.data || {},
        freq: freqRes.data || [], abc: abcRes.data || [], spark: sparkRes.data || {},
        yoy: yoyRes.data || {}, heat: heatData,
      }
    }

    // ---- 渲染函数 ----
    function renderTrend(data) {
      const c = initChart(trendRef.value); if (!c) return
      const h = data.history || []; const p = data.prediction || []
      const xData = [...h.map(x => x.period), ...p.map(x => x.period)]
      const hVals = h.map(x => x.total_quantity); const pVals = p.map(x => x.predicted_quantity)
      const trend = data.trend || 'stable'
      trendSubtitle.value = trend === 'up' ? '趋势 ↑' : trend === 'down' ? '趋势 ↓' : '趋势 →'
      c.setOption({
        tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(64,158,255,0.3)', textStyle: { color: '#e0e6ed', fontSize: 12 } },
        legend: { data: ['出库量', '预测量'], textStyle: { color: '#909399', fontSize: 11 }, top: 0, right: 10 },
        grid: { left: 55, right: 35, top: 40, bottom: 30 },
        xAxis: { type: 'category', data: xData, axisLabel: { color: '#909399', fontSize: 10, interval: 'auto', hideOverlap: true }, ...axisStyle },
        yAxis: { type: 'value', axisLabel: { color: '#909399', fontSize: 10 }, nameTextStyle: { color: '#909399' }, ...axisStyle },
        series: [
          {
            name: '出库量', type: 'line',
            data: [...hVals, ...Array(p.length).fill(null)],
            smooth: true, symbol: 'circle', symbolSize: 5,
            lineStyle: { width: 2.5, color: '#409eff' },
            itemStyle: { color: '#409eff' },
            areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1, [{ offset:0, color:'rgba(64,158,255,0.25)' },{ offset:1, color:'rgba(64,158,255,0.02)' }]) }
          },
          {
            name: '预测量', type: 'line',
            data: [...Array(h.length).fill(null), ...pVals],
            smooth: true, symbol: 'diamond', symbolSize: 6,
            lineStyle: { width: 2, type: 'dashed', color: '#e6a23c' },
            itemStyle: { color: '#e6a23c' },
          },
        ]
      })
    }

    function renderDeptPie(data) {
      const c = initChart(deptPieRef.value); if (!c) return
      const depts = (data.departments || []).slice(0, 8)
      const colors = ['#409eff','#67c23a','#e6a23c','#f56c6c','#9b59b6','#36cfc9','#f4d03f','#e67e22']
      c.setOption({
        tooltip: { trigger: 'item', formatter: '<b>{b}</b><br/>¥{c} ({d}%)', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(64,158,255,0.3)', textStyle: { color: '#e0e6ed' } },
        series: [{
          type: 'pie', radius: ['55%', '80%'], center: ['50%', '52%'],
          data: depts.map((d,i) => ({ name: d.department, value: d.total_amount, itemStyle: { color: colors[i % colors.length] } })),
          label: { color: '#909399', fontSize: 10, formatter: '{b}\n{d}%' },
          emphasis: { label: { fontSize: 14, fontWeight: 'bold' }, scaleSize: 8 },
        }]
      })
    }

    function renderTopBar(data) {
      const c = initChart(topBarRef.value); if (!c) return
      const items = (data || []).sort((a,b) => b.outbound_count - a.outbound_count)
      c.setOption({
        tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(64,158,255,0.3)', textStyle: { color: '#e0e6ed' } },
        grid: { left: 100, right: 20, top: 10, bottom: 30 },
        xAxis: { type: 'value', name: '次', axisLabel: { color: '#909399', fontSize: 10 }, ...axisStyle },
        yAxis: { type: 'category', data: items.map(d => d.material_code).reverse(), axisLabel: { color: '#909399', fontSize: 10 }, inverse: true, ...axisStyle },
        series: [{
          type: 'bar', data: items.map(d => d.outbound_count).reverse(),
          barWidth: 14,
          itemStyle: {
            borderRadius: [0, 4, 4, 0],
            color: new echarts.graphic.LinearGradient(0,0,1,0, [
              { offset:0, color:'#163a5c' },{ offset:1, color:'#409eff' }
            ])
          },
        }]
      })
    }

    function renderHeatmap(rawData) {
      const c = initChart(heatmapRef.value); if (!c) return
      const data = (rawData || []).map(d => [d.date, d.count])
      const max = data.length ? Math.max(...data.map(d => d[1]), 1) : 1
      const now = new Date()
      c.setOption({
        tooltip: { formatter: p => p.value ? `${p.value[0]}<br/><b>${p.value[1]}</b> 次出库` : '', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(64,158,255,0.3)', textStyle: { color: '#e0e6ed' } },
        visualMap: { min: 0, max, orient: 'horizontal', left: 'center', bottom: 4, textStyle: { color: '#909399', fontSize: 10 }, itemWidth: 14, itemHeight: 8, inRange: { color: ['#1a2a1a','#1e4d2b','#2e7d32','#66bb6a','#a5d6a7'] } },
        calendar: { top: 24, left: 26, right: 26, bottom: 26, cellSize: ['auto', 'auto'], range: `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}`, dayLabel: { color: '#c8d6e5', fontSize: 10 }, monthLabel: { color: '#c8d6e5', fontSize: 10 }, yearLabel: { show: false }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }, itemStyle: { color: 'rgba(255,255,255,0.03)', borderColor: 'rgba(255,255,255,0.08)', borderWidth: 2 } },
        series: [{ type: 'heatmap', coordinateSystem: 'calendar', data, itemStyle: { borderRadius: 3 } }]
      })
    }

    function renderPareto(data) {
      const c = initChart(paretoRef.value); if (!c) return
      const sorted = [...(data || [])].sort((a,b) => (b.total_amount||0) - (a.total_amount||0)).slice(0, 12)
      const amounts = sorted.map(d => d.total_amount || 0)
      const cumPct = []; let cum = 0; const t = amounts.reduce((s,v)=>s+v,0) || 1
      amounts.forEach(v => { cum += v; cumPct.push(+(cum/t*100).toFixed(1)) })
      c.setOption({
        tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(64,158,255,0.3)', textStyle: { color: '#e0e6ed' } },
        legend: { data: ['出库金额', '累计占比%', '80%线'], textStyle: { color: '#909399', fontSize: 10 }, top: 0 },
        grid: { left: 55, right: 55, top: 35, bottom: 40 },
        xAxis: { type: 'category', data: sorted.map(d => d.material_code), axisLabel: { color: '#909399', fontSize: 9, rotate: 30 }, ...axisStyle },
        yAxis: [
          { type: 'value', name: '¥', axisLabel: { color: '#909399', fontSize: 9 }, ...axisStyle },
          { type: 'value', name: '%', max: 100, axisLabel: { color: '#909399', fontSize: 9 }, ...axisStyle },
        ],
        series: [
          { name: '出库金额', type: 'bar', data: amounts, barWidth: 16, itemStyle: { borderRadius: [3,3,0,0], color: new echarts.graphic.LinearGradient(0,0,0,1, [{ offset:0, color:'#409eff' },{ offset:1, color:'#163a5c' }]) } },
          { name: '累计占比%', type: 'line', yAxisIndex: 1, data: cumPct, smooth: true, symbol: 'circle', symbolSize: 4, lineStyle: { width: 2.5, color: '#f56c6c' }, itemStyle: { color: '#f56c6c' } },
          { name: '80%线', type: 'line', yAxisIndex: 1, data: Array(sorted.length).fill(80), lineStyle: { type: 'dashed', color: '#e6a23c', width: 1.5 }, itemStyle: { color: '#e6a23c' }, symbol: 'none' },
        ]
      })
    }

    function renderSparklines(sparkData) {
      const qty = sparkData.daily_quantity || []; const amt = sparkData.daily_amount || []
      Object.keys(sparkRefs).forEach(key => {
        const el = sparkRefs[key]; if (!el) return
        const inst = echarts.getInstanceByDom(el); if (inst) inst.dispose()
        const c = echarts.init(el)
        const src = key === 'amt' ? amt : qty
        const vals = src.map(d => key === 'amt' ? (d.amount || 0) : (d.qty || 0))
        const mn = vals.length ? Math.min(...vals, 0) * 0.95 : 0
        const color = kpis.find(k => k.key === key)?.color || '#409eff'
        c.setOption({
          grid: { left: 0, right: 0, top: 2, bottom: 0 },
          xAxis: { show: false, data: src.map(d => d.day) },
          yAxis: { show: false, min: mn },
          series: [{
            type: 'line', data: vals, smooth: true, symbol: 'none',
            lineStyle: { width: 1.5, color },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: hexToRgba(color, 0.28) },
                { offset: 1, color: hexToRgba(color, 0.02) }
              ])
            }
          }]
        })
      })
    }

    // ---- 生命周期 ----
    async function loadAll() {
      const data = await fetchAll()
      // KPI
      kpis[0].value = data.dash.month_outbound_count ?? 0
      kpis[1].value = fmtMoney(data.dash.month_cost || 0)
      kpis[2].value = fmtMoney(data.dash.total_inventory_value || 0)
      kpis[3].value = (data.dash.pending_approvals || 0) + (data.dash.pending_purchases || 0)
      kpis[4].value = data.dash.pending_alerts ?? 0
      const mom = data.yoy.mom
      if (mom && mom.quantity_growth_pct !== undefined) {
        kpis[5].value = (mom.quantity_growth_pct >= 0 ? '↑' : '↓') + Math.abs(mom.quantity_growth_pct).toFixed(1) + '%'
      }
      marqueeData.value = (data.freq || []).slice(0, 20)

      await nextTick()
      await new Promise(r => setTimeout(r, 80))

      renderTrend(data.trend)
      renderDeptPie(data.dept)
      renderTopBar(data.freq)
      renderHeatmap(data.heat)
      renderPareto(data.abc)
      renderSparklines(data.spark)
      setTimeout(resizeAll, 200)
    }

    function toggleFull() {
      document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
    }
    function onFullChange() { isFullscreen.value = !!document.fullscreenElement; setTimeout(resizeAll, 300) }
    function resizeAll() { charts.forEach(c => { try { c.resize() } catch(e){} }) }

    async function exportPDF() {
      try {
        const el = document.querySelector('.fullscreen-dashboard')
        if (!el) return
        const canvas = await html2canvas(el, { backgroundColor: '#060e1a', scale: 2, logging: false })
        const pdf = new jsPDF('landscape', 'mm', 'a4')
        const w = pdf.internal.pageSize.getWidth()
        const h = (canvas.height * w) / canvas.width
        pdf.addImage(canvas.toDataURL('image/png'), 'PNG', 0, 0, w, h)
        pdf.save(`数据大屏_${new Date().toISOString().slice(0,10)}.pdf`)
      } catch(e){}
    }

    onMounted(() => {
      document.documentElement.classList.add('dark-theme')
      updateClock()
      timer = setInterval(updateClock, 1000)
      window.addEventListener('resize', resizeAll)
      document.addEventListener('fullscreenchange', onFullChange)
      setTimeout(loadAll, 100)
    })
    onBeforeUnmount(() => {
      document.documentElement.classList.remove('dark-theme')
      clearInterval(timer)
      window.removeEventListener('resize', resizeAll)
      document.removeEventListener('fullscreenchange', onFullChange)
      charts.forEach(c => { try { c.dispose() } catch(e){} })
    })

    return {
      trendRef, deptPieRef, topBarRef, heatmapRef, paretoRef, sparkRefs,
      kpis, nowStr, isFullscreen, marqueeData, marqueeList, marqueeLoop, trendSubtitle,
      toggleFull, exportPDF,
    }
  }
}
</script>

<style scoped>
/* ===== 容器：整屏 flex 布局，图表按剩余高度伸缩 ===== */
.fullscreen-dashboard {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0; z-index: 2000;
  background: radial-gradient(ellipse at 20% 20%, #0d1f3c 0%, #060e1a 60%);
  padding: 10px 20px 12px;
  display: flex; flex-direction: column; gap: 10px;
  overflow: hidden;
}

/* ===== 标题栏 ===== */
.fs-header {
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 8px;
  padding-bottom: 8px; flex-shrink: 0;
  border-bottom: 1px solid rgba(64,158,255,0.12);
}
.fs-header-left { display: flex; align-items: center; gap: 12px; }
.fs-logo-dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: #409eff;
  box-shadow: 0 0 10px #409eff, 0 0 20px rgba(64,158,255,0.4);
  animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
  0%, 100% { box-shadow: 0 0 10px #409eff, 0 0 20px rgba(64,158,255,0.4); }
  50% { box-shadow: 0 0 18px #409eff, 0 0 32px rgba(64,158,255,0.7); }
}
.fs-title {
  font-size: clamp(16px, 1.35vw, 24px); font-weight: 700; letter-spacing: 4px; margin: 0;
  background: linear-gradient(90deg, #a0c4ff, #409eff, #67c23a);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.fs-header-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.fs-time { color: #909399; font-size: 13px; font-family: 'Courier New', monospace; letter-spacing: 1px; }
.fs-btn { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1); color: #909399; }
.fs-btn:hover { border-color: #409eff; color: #409eff; }
.fs-btn-export { background: rgba(64,158,255,0.15); border: 1px solid rgba(64,158,255,0.3); color: #409eff; }
.fs-btn-export:hover { background: rgba(64,158,255,0.25); }

/* ===== KPI 卡片 ===== */
.fs-kpi-row {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 10px; flex-shrink: 0;
}
.kpi-card {
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 10px; padding: 10px 10px 6px;
  display: flex; align-items: flex-start; gap: 8px; flex-wrap: wrap;
  min-width: 0;
  transition: all 0.3s;
}
.kpi-card:hover {
  background: rgba(255,255,255,0.06); border-color: rgba(64,158,255,0.25);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.3);
}
.kpi-icon {
  width: 34px; height: 34px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; flex-shrink: 0;
}
.kpi-body { flex: 1; min-width: 0; }
.kpi-value {
  font-size: clamp(13px, 1.15vw, 21px); font-weight: 700; line-height: 1.15;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.kpi-label {
  font-size: 11px; color: #909399; margin-top: 2px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.kpi-spark { width: 100%; height: 26px; margin-top: 2px; }

/* ===== 面板 ===== */
.fs-chart-row { margin: 0 !important; min-height: 0; }
.fs-chart-row.row-main { flex: 1.12 1 0; }
.fs-chart-row.row-sub { flex: 1 1 0; }
.fs-chart-row > .el-col { height: 100%; min-width: 0; }
.fs-panel {
  background: rgba(255,255,255,0.025); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 14px; padding: 10px 12px; height: 100%;
  display: flex; flex-direction: column; min-height: 0;
}
.fs-panel-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 4px; flex-shrink: 0;
}
.fs-panel-title {
  font-size: 13.5px; font-weight: 600; color: #e0e6ed;
  padding-left: 9px; border-left: 3px solid #409eff;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.fs-panel-hint { font-size: 11px; color: #909399; white-space: nowrap; }
.fs-chart { flex: 1 1 auto; width: 100%; min-height: 0; border-radius: 12px; overflow: hidden; }

/* ===== 跑马灯 ===== */
.fs-marquee {
  display: flex; align-items: center; gap: 12px;
  padding: 6px 14px; background: rgba(255,255,255,0.025);
  border: 1px solid rgba(255,255,255,0.06); border-radius: 8px;
  flex-shrink: 0; overflow: hidden;
}
.marquee-label {
  font-size: 12px; color: #409eff; font-weight: 600;
  padding: 2px 10px; background: rgba(64,158,255,0.1);
  border-radius: 4px; white-space: nowrap; flex-shrink: 0;
}
.marquee-track { flex: 1; overflow: hidden; min-width: 0; }
.marquee-inner { display: inline-block; white-space: nowrap; animation: scroll-left 50s linear infinite; }
.marquee-inner.is-idle { animation: none; }
.marquee-item { color: #909399; font-size: 12px; }
.marquee-sep { color: rgba(255,255,255,0.08); margin: 0 12px; }
@keyframes scroll-left {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

/* ===== 不同屏幕尺寸适配 ===== */
@media (max-width: 1500px) {
  .fs-kpi-row { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 1100px) {
  .fs-panel { padding: 8px 9px; }
  .fs-panel-title { font-size: 12.5px; }
}
@media (max-width: 900px) {
  .fullscreen-dashboard { padding: 8px 10px 10px; overflow-y: auto; }
  .fs-kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .fs-chart-row.row-main, .fs-chart-row.row-sub { flex: none; }
  .fs-chart-row > .el-col { flex: 0 0 100% !important; max-width: 100% !important; margin-top: 8px; }
  .fs-chart { min-height: 220px; }
  .fs-panel-title { font-size: 12.5px; }
}
/* 屏幕太矮时不强行压扁，改为可滚动查看 */
@media (max-height: 640px) {
  .fullscreen-dashboard { overflow-y: auto; }
  .fs-chart-row.row-main, .fs-chart-row.row-sub { flex: none; }
  .fs-chart { min-height: 220px; }
}
</style>
