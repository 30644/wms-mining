<template>
  <div class="turnover-report">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存分析（周转率 · 呆滞 · 库龄）</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" @tab-change="onTabChange">
        <el-tab-pane label="周转率分析" name="turnover" />
        <el-tab-pane label="呆滞物料" name="slow" />
        <el-tab-pane label="库龄分析" name="age" />
      </el-tabs>

      <!-- 周转率筛选 -->
      <el-form :inline="true" :model="turnoverForm" class="search-form" v-if="activeTab === 'turnover'">
        <el-form-item label="周期天数">
          <el-input-number v-model="turnoverForm.period_days" :min="7" :max="365" :step="7" style="width:140px" />
        </el-form-item>
        <el-form-item label="物料分类">
          <el-select v-model="turnoverForm.category_id" clearable placeholder="全部分类" style="width:160px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>

      <!-- 呆滞物料筛选 -->
      <el-form :inline="true" :model="slowForm" class="search-form" v-if="activeTab === 'slow'">
        <el-form-item label="呆滞天数阈值">
          <el-input-number v-model="slowForm.days" :min="30" :max="365" :step="30" style="width:140px" />
        </el-form-item>
        <el-form-item label="仓库">
          <el-select v-model="slowForm.warehouse_id" clearable placeholder="全部仓库" style="width:160px">
            <el-option v-for="w in warehouseList" :key="w.id" :label="w.warehouse_name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>

      <!-- 库龄分析筛选 -->
      <el-form :inline="true" :model="ageForm" class="search-form" v-if="activeTab === 'age'">
        <el-form-item label="仓库">
          <el-select v-model="ageForm.warehouse_id" clearable placeholder="全部仓库" style="width:160px">
            <el-option v-for="w in warehouseList" :key="w.id" :label="w.warehouse_name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="物料分类">
          <el-select v-model="ageForm.category_id" clearable placeholder="全部分类" style="width:160px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>

      <div ref="chartRef" class="chart-container"></div>

      <!-- 周转率表格 -->
      <el-table :data="tableData" v-loading="loading" border stripe max-height="400" v-if="activeTab === 'turnover'" empty-text="暂无周转率数据">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="specification" label="规格型号" width="110" show-overflow-tooltip />
        <el-table-column prop="category_name" label="分类" width="100" />
        <el-table-column prop="beginning_stock" label="期初库存" width="90" />
        <el-table-column prop="current_stock" label="期末库存" width="90" />
        <el-table-column prop="avg_stock" label="平均库存" width="90" sortable />
        <el-table-column prop="out_qty" label="出库量" width="85" sortable />
        <el-table-column prop="turnover_rate" label="周转率" width="90" sortable>
          <template #default="{ row }">
            <el-tag :type="row.turnover_rate > 3 ? 'success' : row.turnover_rate > 1 ? 'warning' : 'danger'" size="small">
              {{ row.turnover_rate }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="turnover_days" label="周转天数" width="90" sortable>
          <template #default="{ row }">{{ row.turnover_days }}天</template>
        </el-table-column>
      </el-table>

      <!-- 呆滞物料表格 -->
      <el-table :data="slowData" v-loading="loading" border stripe max-height="400" v-if="activeTab === 'slow'" empty-text="暂无呆滞物料">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="warehouse_name" label="所在仓库" width="120" />
        <el-table-column prop="quantity" label="库存数量" width="100" sortable />
        <el-table-column prop="last_outbound_date" label="最后出库日期" width="130" sortable>
          <template #default="{ row }">{{ row.last_outbound_date || '从未出库' }}</template>
        </el-table-column>
        <el-table-column prop="days_since_last_outbound" label="呆滞天数" width="110" sortable>
          <template #default="{ row }">
            <el-tag :type="row.days_since_last_outbound > 180 ? 'danger' : row.days_since_last_outbound > 90 ? 'warning' : 'info'" size="small">
              {{ row.days_since_last_outbound }}天
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_value" label="呆滞金额" width="120" sortable>
          <template #default="{ row }">¥{{ row.total_value?.toLocaleString() }}</template>
        </el-table-column>
      </el-table>

      <!-- 库龄分析表格 -->
      <el-table :data="ageData" v-loading="loading" border stripe max-height="400" v-if="activeTab === 'age'" empty-text="暂无库龄数据">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="specification" label="规格型号" width="110" show-overflow-tooltip />
        <el-table-column prop="warehouse_name" label="所在仓库" width="120" />
        <el-table-column prop="quantity" label="库存数量" width="100" sortable />
        <el-table-column prop="first_inbound_date" label="最早入库日期" width="130" sortable />
        <el-table-column prop="age_days" label="库龄天数" width="100" sortable>
          <template #default="{ row }">
            <el-tag :type="row.age_days > 365 ? 'danger' : row.age_days > 180 ? 'warning' : 'info'" size="small">
              {{ row.age_days }}天
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="age_level" label="库龄区间" width="110" sortable />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { turnoverAPI, materialAPI, reportAPI, warehouseAPI } from '@/api/services'
import * as echarts from 'echarts'

export default {
  name: 'TurnoverReport',
  setup() {
    const loading = ref(false)
    const activeTab = ref('turnover')
    const tableData = ref([])
    const slowData = ref([])
    const ageData = ref([])
    const ageDistribution = ref([])
    const chartRef = ref(null)
    const categories = ref([])
    const warehouseList = ref([])
    let chart = null

    const turnoverForm = reactive({ period_days: 30, category_id: null })
    const slowForm = reactive({ days: 90, warehouse_id: null })
    const ageForm = reactive({ warehouse_id: null, category_id: null })

    async function loadCategories() {
      try {
        const res = await materialAPI.getCategories()
        categories.value = res.data || []
      } catch (e) { console.error('加载分类失败', e) }
    }

    async function loadWarehouses() {
      try {
        const res = await warehouseAPI.list()
        warehouseList.value = res.data.list || []
      } catch (e) { console.error('加载仓库失败', e) }
    }

    async function loadTurnover() {
      const params = { period_days: turnoverForm.period_days }
      if (turnoverForm.category_id) params.category_id = turnoverForm.category_id
      const res = await turnoverAPI.getList(params)
      tableData.value = res.data?.list || []
    }

    async function loadSlowMoving() {
      const params = { days: slowForm.days }
      if (slowForm.warehouse_id) params.warehouse_id = slowForm.warehouse_id
      const res = await reportAPI.getSlowMoving(params)
      slowData.value = res.data?.list || []
    }

    async function loadInventoryAge() {
      const params = {}
      if (ageForm.warehouse_id) params.warehouse_id = ageForm.warehouse_id
      if (ageForm.category_id) params.category_id = ageForm.category_id
      const res = await reportAPI.getInventoryAge(params)
      ageData.value = res.data?.list || []
      ageDistribution.value = res.data?.distribution || []
    }

    async function loadData() {
      loading.value = true
      try {
        if (activeTab.value === 'turnover') await loadTurnover()
        else if (activeTab.value === 'slow') await loadSlowMoving()
        else if (activeTab.value === 'age') await loadInventoryAge()
        await nextTick()
        renderChart()
      } catch (e) {
        console.error('加载失败', e)
        ElMessage.error('加载数据失败')
        if (activeTab.value === 'turnover') tableData.value = []
        else if (activeTab.value === 'slow') slowData.value = []
        else ageData.value = []
      } finally {
        loading.value = false
      }
    }

    function onTabChange() { loadData() }

    function renderChart() {
      if (!chartRef.value) return
      if (chart) { try { chart.dispose() } catch (e) { /* ignore */ } }
      chart = echarts.init(chartRef.value)

      if (activeTab.value === 'turnover') renderTurnoverChart()
      else if (activeTab.value === 'slow') renderSlowBarChart()
      else if (activeTab.value === 'age') renderAgeChart()
    }

    function renderTurnoverChart() {
      const top = [...tableData.value]
        .filter(d => d.turnover_rate > 0)
        .sort((a, b) => b.turnover_rate - a.turnover_rate)
        .slice(0, 15)

      if (top.length === 0) {
        chart.setOption({
          title: { text: '暂无周转率数据', left: 'center', top: 'center', textStyle: { color: '#909399', fontSize: 14 } },
        })
        return
      }

      chart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        grid: { left: 80, right: 40, top: 20, bottom: 60 },
        xAxis: {
          type: 'category',
          data: top.map(d => d.material_code),
          axisLabel: { rotate: 30, fontSize: 10 },
        },
        yAxis: { type: 'value', name: '周转率(次)' },
        series: [{
          type: 'bar',
          data: top.map(d => +d.turnover_rate.toFixed(2)),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#67c23a' },
              { offset: 1, color: '#409eff' },
            ]),
            borderRadius: [6, 6, 6, 6],
          },
        }],
      })
    }

    function renderSlowBarChart() {
      if (!chartRef.value) return
      if (chart) { try { chart.dispose() } catch(e){} }
      chart = echarts.init(chartRef.value)

      const top = [...slowData.value]
        .sort((a, b) => b.days_since_last_outbound - a.days_since_last_outbound)
        .slice(0, 12)
        .reverse()

      if (top.length === 0) {
        chart.setOption({
          title: { text: '暂无呆滞物料', left: 'center', top: 'center', textStyle: { color: '#909399', fontSize: 14 } },
        })
        return
      }

      chart.setOption({
        tooltip: { trigger: 'axis', formatter: p => `${p[0].name}<br/>呆滞${p[0].value}天  |  数量${top[p[0].dataIndex].quantity}  |  ¥${(top[p[0].dataIndex].total_value || 0).toLocaleString()}` },
        grid: { left: 100, right: 40, top: 10, bottom: 30 },
        xAxis: { type: 'value', name: '呆滞天数' },
        yAxis: { type: 'category', data: top.map(d => d.material_name), axisLabel: { fontSize: 11 } },
        series: [{
          type: 'bar', data: top.map(d => d.days_since_last_outbound),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#409eff' }, { offset: 1, color: '#67c23a' }
            ]),
            borderRadius: [6, 6, 6, 6],
          },
        }],
      })
    }

    function renderAgeChart() {
      const dist = ageDistribution.value
      if (dist.length === 0) {
        // fallback: bar chart of top items
        const top = [...ageData.value]
          .sort((a, b) => b.age_days - a.age_days)
          .slice(0, 15)
        if (top.length === 0) {
          chart.setOption({
            title: { text: '暂无库龄数据', left: 'center', top: 'center', textStyle: { color: '#909399', fontSize: 14 } },
          })
          return
        }
        chart.setOption({
          tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
          grid: { left: 80, right: 40, top: 20, bottom: 60 },
          xAxis: { type: 'category', data: top.map(d => d.material_code), axisLabel: { rotate: 30, fontSize: 10 } },
          yAxis: { type: 'value', name: '库龄(天)' },
          series: [{
            type: 'bar',
            data: top.map(d => d.age_days),
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: '#409eff' },
                { offset: 1, color: '#67c23a' },
              ]),
              borderRadius: [6, 6, 6, 6],
            },
          }],
        })
        return
      }

      // Pie chart for age distribution
      chart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} 种物料 ({d}%)' },
        series: [{
          type: 'pie',
          radius: ['45%', '70%'],
          center: ['50%', '55%'],
          data: dist.filter(d => d.material_count > 0).map(d => ({ name: d.level, value: d.material_count })),
          label: { formatter: '{b}\n{d}%' },
          itemStyle: {
            borderRadius: 6,
            borderColor: '#fff',
            borderWidth: 2,
          },
          color: ['#67c23a', '#409eff', '#e6a23c', '#f56c6c', '#909399'],
        }],
      })
    }

    function onResize() {
      try { chart?.resize() } catch (e) { /* ignore */ }
    }

    watch(() => turnoverForm.period_days, () => { if (activeTab.value === 'turnover') loadData() })
    watch(() => turnoverForm.category_id, () => { if (activeTab.value === 'turnover') loadData() })

    onMounted(() => {
      loadCategories()
      loadWarehouses()
      loadData()
      window.addEventListener('resize', onResize)
    })

    onBeforeUnmount(() => {
      window.removeEventListener('resize', onResize)
      try { chart?.dispose() } catch (e) { /* ignore */ }
    })

    return {
      loading, activeTab, tableData, slowData, ageData, ageDistribution,
      chartRef, categories, warehouseList,
      turnoverForm, slowForm, ageForm,
      loadData, onTabChange,
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.chart-container { height: 320px; margin-bottom: 16px; }
</style>
