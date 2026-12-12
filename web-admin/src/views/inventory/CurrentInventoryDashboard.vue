<template>
  <div class="inventory-dashboard">
    <!-- Top Stats Row -->
    <div class="stats-row">
      <div class="stat-card total">
        <div class="stat-icon"><span class="iconfont">&#x1F4E6;</span></div>
        <div class="stat-body">
          <div class="stat-label">总现存量</div>
          <div class="stat-value" ref="totalRef">{{ animatedTotal }}</div>
          <div class="stat-footer">{{ totalSkuCount }} 类物料</div>
        </div>
      </div>
      <div class="stat-card warehouse">
        <div class="stat-icon"><span class="iconfont">&#x1F3E2;</span></div>
        <div class="stat-body">
          <div class="stat-label">仓库数量</div>
          <div class="stat-value">{{ warehouseCount }}</div>
          <div class="stat-footer">全部在线</div>
        </div>
      </div>
      <div class="stat-card category">
        <div class="stat-icon"><span class="iconfont">&#x1F4C1;</span></div>
        <div class="stat-body">
          <div class="stat-label">物料分类</div>
          <div class="stat-value">{{ categoryCount }}</div>
          <div class="stat-footer">{{ activeCategoryCount }} 项启用</div>
        </div>
      </div>
      <div class="stat-card alert">
        <div class="stat-icon"><span class="iconfont">&#x26A0;</span></div>
        <div class="stat-body">
          <div class="stat-label">预警库存</div>
          <div class="stat-value alert-num">{{ alertCount }}</div>
          <div class="stat-footer">低于安全库存</div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="filter-bar">
      <div class="filter-left">
        <el-input
          v-model="keyword"
          placeholder="搜索物料名称 / 编码 / 规格"
          clearable
          class="filter-input"
          @input="onSearchInput"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="filterWarehouseId" placeholder="选择仓库" clearable @change="onFilterChange" class="filter-select">
          <el-option label="全部仓库" :value="null" />
          <el-option v-for="w in warehouseList" :key="w.id" :label="w.name" :value="w.id" />
        </el-select>
        <el-select v-model="filterCategoryId" placeholder="选择分类" clearable @change="onFilterChange" class="filter-select">
          <el-option label="全部分类" :value="null" />
          <el-option v-for="c in categoryList" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="库存状态" clearable @change="onFilterChange" class="filter-select filter-select-sm">
          <el-option label="全部状态" :value="null" />
          <el-option label="正常" value="ok" />
          <el-option label="低库存" value="warn" />
          <el-option label="预警" value="danger" />
        </el-select>
      </div>
      <div class="filter-right">
        <span class="filter-count">共 {{ filteredData.length }} 条</span>
        <el-button type="primary" size="small" @click="safetyStockVisible = true" style="margin-right: 8px">安全库存计算</el-button>
        <el-radio-group v-model="chartView" size="small">
          <el-radio-button value="category">按分类</el-radio-button>
          <el-radio-button value="warehouse">按仓库</el-radio-button>
          <el-radio-button value="material">按物料</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="charts-row">
      <div class="chart-card pie-card">
        <div class="chart-header">
          <span class="chart-title">库存分布</span>
          <span class="chart-subtitle">按{{ chartView === 'category' ? '分类' : chartView === 'warehouse' ? '仓库' : '物料' }}</span>
        </div>
        <div ref="pieChartRef" class="chart-box"></div>
      </div>
      <div class="chart-card bar-card">
        <div class="chart-header">
          <span class="chart-title">Top 10 物料</span>
          <span class="chart-subtitle">按现存量排序</span>
        </div>
        <div ref="barChartRef" class="chart-box"></div>
      </div>
    </div>

    <!-- Trend Chart -->
    <div class="chart-card trend-card">
      <div class="chart-header">
        <span class="chart-title">库存趋势</span>
        <span class="chart-subtitle">近30天库存总量走势</span>
      </div>
      <div ref="trendChartRef" class="chart-box trend-box"></div>
    </div>

    <!-- Data Table -->
    <div class="table-section">
      <div class="table-header">
        <span class="table-title">现存量详情</span>
        <el-button type="primary" size="small" @click="handleExport" :loading="exporting">导出 Excel</el-button>
      </div>
      <el-table
        :data="pagedData"
        v-loading="loading"
        border
        highlight-current-row
        size="small"
        class="inventory-table"
        empty-text="没有符合条件的库存记录"
      >
        <el-table-column type="index" label="#" width="40" align="center" />
        <el-table-column prop="warehouse_name" label="仓库" width="84" show-overflow-tooltip />
        <el-table-column prop="location_code" label="库位" width="72" show-overflow-tooltip />
        <el-table-column prop="material_code" label="编码" width="96" show-overflow-tooltip />
        <el-table-column prop="material_name" label="物料名称" min-width="120" show-overflow-tooltip />
        <el-table-column prop="category_name" label="分类" width="76" show-overflow-tooltip />
        <el-table-column prop="material_spec" label="规格" width="88" show-overflow-tooltip />
        <el-table-column prop="material_unit" label="单位" width="46" align="center" />
        <el-table-column label="现存量" width="84" align="right">
          <template #default="{ row }">
            <span class="qty-cell">{{ formatQty(row.current_quantity) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="72" align="center">
          <template #default="{ row }">
            <span :class="statusClass(row)">{{ statusLabel(row) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="62" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" text size="small" @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[20, 50, 100]"
        :total="filteredData.length"
        layout="total, sizes, prev, pager, next"
        @size-change="onSizeChange"
        @current-change="onPageChange"
        class="pagination"
      />
    </div>

    <!-- Detail Dialog -->
    <el-dialog v-model="detailVisible" title="库存详情" width="640px" class="detail-dialog">
      <div class="detail-grid" v-if="detailData.id">
        <div class="detail-item"><label>仓库</label><span>{{ detailData.warehouse_name }}</span></div>
        <div class="detail-item"><label>库位</label><span>{{ detailData.location_code }}</span></div>
        <div class="detail-item"><label>物料编码</label><span>{{ detailData.material_code }}</span></div>
        <div class="detail-item"><label>物料名称</label><span class="hl">{{ detailData.material_name }}</span></div>
        <div class="detail-item"><label>分类</label><span>{{ detailData.category_name }}</span></div>
        <div class="detail-item"><label>规格</label><span>{{ detailData.material_spec || '-' }}</span></div>
        <div class="detail-item"><label>单位</label><span>{{ detailData.material_unit }}</span></div>
        <div class="detail-item"><label>现存量</label><span class="hl qty">{{ formatQty(detailData.current_quantity) }}</span></div>
        <div class="detail-item"><label>入库总量</label><span>{{ formatQty(detailData.inbound_total) }}</span></div>
        <div class="detail-item"><label>出库总量</label><span>{{ formatQty(detailData.outbound_total) }}</span></div>
      </div>
    </el-dialog>

    <!-- 安全库存计算弹窗 -->
    <el-dialog v-model="safetyStockVisible" title="安全库存计算" width="550px">
      <el-form :model="safetyForm" label-width="120px">
        <el-form-item label="物料">
          <el-select v-model="safetyForm.material_id" placeholder="请选择物料" filterable style="width: 100%">
            <el-option v-for="m in materialList" :key="m.id" :label="`${m.code} - ${m.name}`" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="统计天数">
          <el-input-number v-model="safetyForm.days" :min="7" :max="365" :step="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="安全系数">
          <el-input-number v-model="safetyForm.safety_factor" :min="1" :max="5" :step="0.1" :precision="1" style="width: 100%" />
        </el-form-item>
      </el-form>
      <div v-if="safetyResult" class="safety-result">
        <el-divider />
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="物料">{{ safetyResult.material_name }}</el-descriptions-item>
          <el-descriptions-item label="统计天数">{{ safetyResult.stat_days }}天</el-descriptions-item>
          <el-descriptions-item label="出库总量">{{ safetyResult.total_outbound }}</el-descriptions-item>
          <el-descriptions-item label="日均消耗">{{ safetyResult.daily_avg_consumption }}</el-descriptions-item>
          <el-descriptions-item label="采购提前期">{{ safetyResult.lead_time_days }}天</el-descriptions-item>
          <el-descriptions-item label="安全系数">{{ safetyResult.safety_factor }}</el-descriptions-item>
          <el-descriptions-item label="计算安全库存" :span="2">
            <span style="color: #409eff; font-weight: 700; font-size: 18px">{{ safetyResult.calculated_safety_stock }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      <template #footer>
        <el-button @click="safetyStockVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleCalcSafetyStock" :loading="safetyLoading">计算</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { inventoryAPI, warehouseAPI, materialAPI } from '@/api/services'
import { inventoryAlertAPI } from '@/api/services'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

export default {
  name: 'CurrentInventoryDashboard',
  components: { Search },
  setup() {
    const loading = ref(false)
    const exporting = ref(false)
    const inventoryData = ref([])
    const warehouseList = ref([])
    const categoryList = ref([])
    const filterWarehouseId = ref(null)
    const filterCategoryId = ref(null)
    const keyword = ref('')
    const filterStatus = ref(null)
    const chartView = ref('category')
    const detailVisible = ref(false)
    const detailData = ref({})
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    // 安全库存计算
    const safetyStockVisible = ref(false)
    const safetyLoading = ref(false)
    const safetyResult = ref(null)
    const safetyForm = reactive({
      material_id: null,
      days: 30,
      safety_factor: 1.5,
    })
    const materialList = ref([])
    const loadMaterialList = async () => {
      try {
        const res = await materialAPI.list({ page: 1, page_size: 100 })
        materialList.value = res.data?.list || []
      } catch (e) { console.error(e) }
    }
    const handleCalcSafetyStock = async () => {
      if (!safetyForm.material_id) {
        ElMessage.warning('请选择物料')
        return
      }
      safetyLoading.value = true
      try {
        const res = await inventoryAPI.calculateSafetyStock({
          material_id: safetyForm.material_id,
          days: safetyForm.days,
          safety_factor: safetyForm.safety_factor,
        })
        safetyResult.value = res.data
      } catch (e) {
        ElMessage.error(e.message || '计算失败')
      } finally {
        safetyLoading.value = false
      }
    }

    // Chart refs
    const pieChartRef = ref(null)
    const barChartRef = ref(null)
    const trendChartRef = ref(null)
    let pieChart = null
    let barChart = null
    let trendChart = null

    // Animated total
    const animatedTotal = ref('0')
    const targetTotal = ref(0)

    // Computed
    const totalSkuCount = computed(() => new Set(inventoryData.value.map(i => i.material_id)).size)
    const warehouseCount = computed(() => warehouseList.value.length)
    const categoryCount = computed(() => categoryList.value.length)
    const activeCategoryCount = computed(() => categoryList.value.filter(c => c.is_active !== false).length)
    const alertCount = ref(0)

    const loadAlertStats = async () => {
      try {
        const res = await inventoryAlertAPI.getStatistics()
        alertCount.value = res.data?.pending || 0
      } catch (e) { console.error(e) }
    }

    // 状态判定：有安全库存用安全库存，没有则用 10/50 经验阈值
    const rowStatus = (row) => {
      const q = Number(row.current_quantity) || 0
      const safe = Number(row.safety_stock) || 0
      if (safe > 0) {
        if (q < safe) return 'danger'
        if (q < safe * 1.5) return 'warn'
        return 'ok'
      }
      if (q < 10) return 'danger'
      if (q < 50) return 'warn'
      return 'ok'
    }

    const filteredData = computed(() => {
      const kw = keyword.value.trim().toLowerCase()
      return inventoryData.value.filter((row) => {
        if (filterStatus.value && rowStatus(row) !== filterStatus.value) return false
        if (!kw) return true
        return [row.material_name, row.material_code, row.material_spec, row.location_code, row.warehouse_name]
          .some((v) => v && String(v).toLowerCase().includes(kw))
      })
    })

    const pagedData = computed(() => {
      const start = (pagination.page - 1) * pagination.pageSize
      return filteredData.value.slice(start, start + pagination.pageSize)
    })

    const onSearchInput = () => { pagination.page = 1 }
    const onSizeChange = () => { pagination.page = 1 }

    // Methods
    const formatQty = (v) => {
      const n = Number(v)
      if (!Number.isFinite(n)) return '0'
      return n % 1 === 0 ? n.toFixed(0) : n.toFixed(2)
    }

    const statusClass = (row) => `status-tag ${rowStatus(row)}`

    const statusLabel = (row) => {
      const s = rowStatus(row)
      return s === 'danger' ? '预警' : s === 'warn' ? '低库存' : '正常'
    }

    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list()
        warehouseList.value = (res.data?.list || []).filter(w => w.is_active !== false)
      } catch (e) { console.error(e) }
    }

    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategories()
        categoryList.value = res.data || []
      } catch (e) { console.error(e) }
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = {}
        if (filterWarehouseId.value) params.warehouse_id = filterWarehouseId.value
        if (filterCategoryId.value) params.category_id = filterCategoryId.value
        const res = await inventoryAPI.getLedgerSummary(params)
        inventoryData.value = res.data || []
        pagination.page = 1
        pagination.total = inventoryData.value.length

        // Calculate total
        const total = inventoryData.value.reduce((s, i) => s + (Number(i.current_quantity) || 0), 0)
        targetTotal.value = total
        animateNumber(total)

        await nextTick()
        updateCharts()
        loadTrend()
      } catch (e) {
        console.error(e)
        ElMessage.error('加载库存数据失败')
      } finally {
        loading.value = false
      }
    }

    // 真实库存总量走势（近30天，来自流水倒推）
    const loadTrend = async () => {
      try {
        const params = { days: 30 }
        if (filterWarehouseId.value) params.warehouse_id = filterWarehouseId.value
        const res = await inventoryAPI.getDailyTrend(params)
        trendPoints.value = res.data || []
        updateTrendChart()
      } catch (e) {
        console.error('趋势数据加载失败', e)
        trendPoints.value = []
        updateTrendChart()
      }
    }

    const animateNumber = (target) => {
      let current = 0
      const step = Math.max(1, Math.floor(target / 60))
      const interval = setInterval(() => {
        current += step
        if (current >= target) {
          current = target
          clearInterval(interval)
        }
        animatedTotal.value = current % 1 === 0 ? current.toFixed(0) : current.toFixed(1)
      }, 20)
    }

    const onFilterChange = () => loadData()
    const onPageChange = () => {} // computed handles it

    // 趋势数据
    const trendPoints = ref([])

    // Charts
    const initCharts = () => {
      if (pieChartRef.value && !pieChart) pieChart = echarts.init(pieChartRef.value)
      if (barChartRef.value && !barChart) barChart = echarts.init(barChartRef.value)
      if (trendChartRef.value && !trendChart) trendChart = echarts.init(trendChartRef.value)
      const resize = () => { pieChart?.resize(); barChart?.resize(); trendChart?.resize() }
      window.addEventListener('resize', resize)
      return resize
    }

    const updateCharts = () => {
      updatePieChart()
      updateBarChart()
      updateTrendChart()
    }

    const updatePieChart = () => {
      if (!pieChart) return
      const groupKey = chartView.value === 'category' ? 'category_name'
        : chartView.value === 'warehouse' ? 'warehouse_name' : 'material_name'
      const map = {}
      inventoryData.value.forEach(i => {
        const k = i[groupKey] || '未分类'
        map[k] = (map[k] || 0) + (i.current_quantity || 0)
      })
      const names = Object.keys(map)
      const values = names.map(n => map[n])
      const colors = ['#00d4ff', '#7c3aed', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899', '#14b8a6', '#f97316', '#8b5cf6']

      pieChart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        legend: {
          type: 'scroll', bottom: 0, left: 'center',
          textStyle: { color: '#94a3b8', fontSize: 10 },
          itemWidth: 10, itemHeight: 8, pageIconColor: '#60a5fa', pageTextStyle: { color: '#94a3b8' }
        },
        series: [{
          type: 'pie', radius: ['32%', '52%'],
          center: ['50%', '45%'],
          data: names.map((n, i) => ({ name: n, value: values[i] })),
          itemStyle: { borderRadius: 4, borderColor: 'transparent' },
          label: {
            color: '#c8d6e5', fontSize: 10,
            formatter: (p) => (p.name && p.name.length > 8 ? p.name.slice(0, 8) + '…' : p.name) + ' ' + p.percent + '%'
          },
          labelLine: { length: 6, length2: 6 },
          avoidLabelOverlap: true,
          minShowLabelAngle: 4,
          emphasis: { itemStyle: { shadowBlur: 20, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' } }
        }],
        color: colors
      }, true)
    }

    const updateBarChart = () => {
      if (!barChart) return
      const sorted = [...inventoryData.value]
        .sort((a, b) => (b.current_quantity || 0) - (a.current_quantity || 0))
        .slice(0, 10)
      const names = sorted.map(i => i.material_name || i.material_code)
      const values = sorted.map(i => i.current_quantity || 0)

      barChart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        grid: { left: '3%', right: '10%', bottom: '6%', top: '4%', containLabel: true },
        xAxis: { type: 'value', axisLabel: { color: '#94a3b8', fontSize: 10 }, splitLine: { lineStyle: { color: 'rgba(148,163,184,0.1)' } } },
        yAxis: {
          type: 'category', data: [...names].reverse(),
          axisLabel: {
            color: '#c8d6e5', fontSize: 10, width: 80, overflow: 'truncate',
            formatter: (v) => (v && v.length > 7 ? v.slice(0, 7) + '…' : v)
          }
        },
        series: [{
          type: 'bar', data: [...values].reverse(),
          barWidth: '55%',
          itemStyle: {
            borderRadius: [0, 4, 4, 0],
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#3b82f6' }, { offset: 1, color: '#00d4ff' }
            ])
          },
          animationDuration: 800
        }]
      }, true)
    }

    const updateTrendChart = () => {
      if (!trendChart) return
      const points = trendPoints.value || []
      if (!points.length) {
        trendChart.clear()
        trendChart.setOption({
          title: {
            text: '暂无库存流水数据',
            left: 'center', top: 'middle',
            textStyle: { color: '#475569', fontSize: 13, fontWeight: 'normal' }
          }
        })
        return
      }
      const categories = points.map(p => (p.date || '').slice(5))
      const data = points.map(p => Number(p.total_quantity) || 0)
      const avg = data.length ? data.reduce((a, b) => a + b, 0) / data.length : 0

      trendChart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: '3%', right: '4%', bottom: '10%', top: '10%', containLabel: true },
        xAxis: {
          type: 'category', data: categories, boundaryGap: false,
          axisLabel: { color: '#94a3b8', fontSize: 10, interval: 'auto' }
        },
        yAxis: {
          type: 'value', scale: true,
          axisLabel: { color: '#94a3b8', fontSize: 10 },
          splitLine: { lineStyle: { color: 'rgba(148,163,184,0.1)' } }
        },
        series: [{
          name: '库存总量', type: 'line', smooth: true, data, symbol: 'none',
          lineStyle: { width: 2, color: '#3b82f6' },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(59,130,246,0.3)' }, { offset: 1, color: 'rgba(59,130,246,0.02)' }
            ])
          },
          markLine: {
            silent: true,
            data: [{ yAxis: avg, label: { formatter: '均值 {c}', color: '#94a3b8' } }],
            lineStyle: { color: '#f59e0b', type: 'dashed' }
          }
        }]
      }, true)
    }

    const showDetail = (row) => { detailData.value = { ...row }; detailVisible.value = true }

    const csvEscape = (v) => {
      const s = String(v ?? '')
      return s.includes(',') || s.includes('"') || s.includes('\n') ? `"${s.replace(/"/g, '""')}"` : s
    }

    const handleExport = async () => {
      exporting.value = true
      try {
        const data = filteredData.value || []
        if (data.length === 0) {
          ElMessage.warning('没有数据可导出')
          return
        }

        // BOM header for Excel UTF-8
        const BOM = '﻿'
        const headers = ['仓库', '库位', '物料编码', '物料名称', '分类', '规格', '单位', '现存量']
        const rows = data.map(item => [
          csvEscape(item.warehouse_name),
          csvEscape(item.location_code),
          csvEscape(item.material_code),
          csvEscape(item.material_name),
          csvEscape(item.category_name),
          csvEscape(item.material_spec),
          csvEscape(item.material_unit),
          csvEscape(item.current_quantity ?? 0),
        ])

        const csv = BOM + [headers.join(','), ...rows.map(r => r.join(','))].join('\n')
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `现存量_${new Date().toISOString().slice(0, 10)}.csv`
        a.click()
        URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      } catch (e) {
        ElMessage.error('导出失败: ' + (e.message || ''))
      } finally {
        exporting.value = false
      }
    }

    let resizeHandler
    onMounted(async () => {
      resizeHandler = initCharts()
      warehouseList.value = [{ id: 1, name: '主仓库', is_active: true }]
      categoryList.value = [{ id: 1, name: '示例分类', is_active: true }]
      await loadWarehouses()
      await loadCategories()
      await loadData()
      await loadMaterialList()
      await loadAlertStats()
    })

    onBeforeUnmount(() => {
      window.removeEventListener('resize', resizeHandler)
      pieChart?.dispose()
      barChart?.dispose()
      trendChart?.dispose()
    })

    return {
      loading, exporting, inventoryData, warehouseList, categoryList,
      filterWarehouseId, filterCategoryId, keyword, filterStatus,
      chartView, onSearchInput, onSizeChange, filteredData, pagedData,
      detailVisible, detailData, pagination,
      animatedTotal, totalSkuCount, warehouseCount,
      categoryCount, activeCategoryCount, alertCount, targetTotal,
      pieChartRef, barChartRef, trendChartRef,
      formatQty, statusClass, statusLabel,
      onFilterChange, onPageChange, showDetail, handleExport,
      safetyStockVisible, safetyLoading, safetyForm, safetyResult, materialList,
      handleCalcSafetyStock, loadAlertStats
    }
  }
}
</script>

<style scoped>
.inventory-dashboard {
  padding: 24px;
  min-height: 100vh;
  background: linear-gradient(135deg, #0f1724 0%, #1a2332 50%, #0f1724 100%);
}

/* Stats Row */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 22px 24px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(16px);
  transition: all 0.35s ease;
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
}

.stat-card.total::before { background: linear-gradient(90deg, #3b82f6, #00d4ff); }
.stat-card.warehouse::before { background: linear-gradient(90deg, #10b981, #34d399); }
.stat-card.category::before { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.stat-card.alert::before { background: linear-gradient(90deg, #ef4444, #f87171); }

.stat-card:hover {
  transform: translateY(-4px);
  border-color: rgba(255, 255, 255, 0.12);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.stat-icon {
  width: 54px; height: 54px;
  display: flex; align-items: center; justify-content: center;
  border-radius: 14px;
  margin-right: 16px;
  font-size: 26px;
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.stat-card.warehouse .stat-icon { background: rgba(16, 185, 129, 0.1); border-color: rgba(16, 185, 129, 0.15); }
.stat-card.category .stat-icon { background: rgba(245, 158, 11, 0.1); border-color: rgba(245, 158, 11, 0.15); }
.stat-card.alert .stat-icon { background: rgba(239, 68, 68, 0.1); border-color: rgba(239, 68, 68, 0.15); }

.stat-body { flex: 1; }
.stat-label { font-size: 12px; color: #64748b; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 1px; }
.stat-value { font-size: 26px; font-weight: 700; color: #e2e8f0; margin-bottom: 4px; font-variant-numeric: tabular-nums; }
.stat-value.alert-num { color: #ef4444; }
.stat-footer { font-size: 12px; color: #475569; }

/* Filter Bar */
.filter-bar {
  display: flex; justify-content: space-between; align-items: center;
  flex-wrap: wrap; gap: 12px;
  margin-bottom: 20px; padding: 14px 18px;
  background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px;
}
.filter-left { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.filter-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.filter-input { width: 230px; }
.filter-input :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.05) !important;
  box-shadow: 0 0 0 1px rgba(255,255,255,0.08) inset !important;
}
.filter-input :deep(.el-input__inner) { color: #c8d6e5; }
.filter-input :deep(.el-input__inner::placeholder) { color: #64748b; }
.filter-input :deep(.el-input__prefix) { color: #64748b; }
.filter-count { color: #64748b; font-size: 12px; margin-right: 4px; }
.filter-select { width: 150px; }
.filter-select-sm { width: 120px; }
.filter-select :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.05) !important; border: 1px solid rgba(255,255,255,0.08);
  box-shadow: none !important;
}
.filter-select :deep(.el-input__inner) { color: #c8d6e5; }
.filter-select :deep(.el-select__placeholder) { color: #64748b; }

/* Charts */
.charts-row {
  display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px;
}
.chart-card {
  background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 16px; padding: 20px;
}
.chart-header { display: flex; align-items: baseline; gap: 12px; margin-bottom: 16px; }
.chart-title { font-size: 15px; font-weight: 600; color: #e2e8f0; }
.chart-subtitle { font-size: 12px; color: #64748b; }
.chart-box { height: 320px; }
.trend-box { height: 260px; }

/* Table */
.table-section {
  margin-top: 20px;
  background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 16px; padding: 20px;
}
.table-header {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;
}
.table-title { font-size: 15px; font-weight: 600; color: #e2e8f0; }
.qty-cell { color: #60a5fa; font-weight: 600; font-size: 13.5px; }
.inventory-table { width: 100%; }
.pagination { margin-top: 14px; text-align: right; }

/* Status tags */
.status-tag {
  display: inline-block; padding: 2px 12px; border-radius: 20px;
  font-size: 12px; font-weight: 500;
}
.status-tag.ok { background: rgba(16,185,129,0.12); color: #34d399; }
.status-tag.warn { background: rgba(245,158,11,0.12); color: #fbbf24; }
.status-tag.danger { background: rgba(239,68,68,0.12); color: #f87171; }

/* Detail dialog */
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.detail-item { display: flex; flex-direction: column; gap: 4px; }
.detail-item label { font-size: 12px; color: #64748b; }
.detail-item span { font-size: 14px; color: #c8d6e5; }
.detail-item .hl { color: #60a5fa; font-weight: 600; }
.detail-item .qty { font-size: 18px; }

:deep(.el-table) {
  --el-table-border-color: rgba(255,255,255,0.08);
  --el-table-header-bg-color: rgba(255,255,255,0.03);
  background: transparent !important;
}
:deep(.el-table tr) { background: transparent !important; }
:deep(.el-table th) { background: rgba(255,255,255,0.03) !important; color: #fff; font-weight: 500; }
:deep(.el-table td) { background: transparent !important; color: #fff; border-bottom-color: rgba(255,255,255,0.04); }
.table-section :deep(.el-table__body-wrapper tr:hover td) { background-color: rgba(0,0,0,0.25) !important; }
:deep(.el-pagination) { --el-pagination-text-color: #94a3b8; }
:deep(.el-pagination button) { color: #94a3b8; }
:deep(.el-pagination .el-input__wrapper) { background: rgba(255,255,255,0.05); }

/* Override Element Plus dark theme */
:deep(.el-radio-button__inner) {
  background: rgba(255,255,255,0.03) !important;
  border-color: rgba(255,255,255,0.08) !important;
  color: #64748b !important;
}
:deep(.el-radio-button.is-active .el-radio-button__inner) {
  background: rgba(59,130,246,0.15) !important;
  border-color: rgba(59,130,246,0.3) !important;
  color: #60a5fa !important;
}
:deep(.el-dialog) { background: #1a2332; border: 1px solid rgba(255,255,255,0.08); }
:deep(.el-dialog__title) { color: #e2e8f0; }
:deep(.el-dialog__body) { color: #c8d6e5; }
:deep(.el-dialog .el-descriptions__label) { color: #94a3b8 !important; background: rgba(255,255,255,0.03) !important; }
:deep(.el-dialog .el-descriptions__content) { color: #e2e8f0 !important; background: transparent !important; }
:deep(.el-dialog .el-descriptions__body) { background: transparent !important; }
:deep(.el-dialog .el-descriptions__cell) { border-color: rgba(255,255,255,0.08) !important; }
:deep(.el-dialog .el-input-number .el-input__wrapper) {
  background: rgba(255,255,255,0.05) !important;
  box-shadow: 0 0 0 1px rgba(255,255,255,0.08) inset !important;
}
:deep(.el-dialog .el-input-number .el-input__inner) { color: #e2e8f0; }
:deep(.el-pagination .el-select .el-input__wrapper) {
  background: rgba(255,255,255,0.05) !important;
  box-shadow: 0 0 0 1px rgba(255,255,255,0.08) inset !important;
}
:deep(.el-pagination .el-select .el-input__inner) { color: #c8d6e5; }
:deep(.el-pagination__total) { color: #94a3b8; }

@media (max-width: 1200px) {
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .filter-input { width: 100%; }
  .filter-left { width: 100%; }
}

@media (max-width: 900px) {
  .inventory-dashboard { padding: 14px; }
  .stats-row { grid-template-columns: repeat(2, 1fr); gap: 12px; }
  .charts-row { grid-template-columns: 1fr; }
  .filter-bar { flex-direction: column; align-items: stretch; }
  .filter-right { justify-content: space-between; }
  .chart-box { height: 260px; }
  .trend-box { height: 220px; }
  .table-section { padding: 14px; }
  .detail-grid { grid-template-columns: 1fr; }
}
</style>
