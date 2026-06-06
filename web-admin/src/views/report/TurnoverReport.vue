<template>
  <div class="turnover-report">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存分析（周转率 · 呆滞 · 库龄）</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" @tab-change="loadData">
        <el-tab-pane label="周转率分析" name="turnover" />
        <el-tab-pane label="呆滞物料" name="slow" />
        <el-tab-pane label="库龄分析" name="age" />
      </el-tabs>

      <el-form :inline="true" :model="form" class="search-form" v-if="activeTab === 'turnover'">
        <el-form-item label="周期天数">
          <el-input-number v-model="form.period_days" :min="7" :max="365" :step="7" style="width:140px" />
        </el-form-item>
        <el-form-item label="物料分类">
          <el-select v-model="form.category_id" clearable placeholder="全部分类" style="width:160px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>

      <div ref="chartRef" class="chart-container"></div>

      <el-table :data="tableData" v-loading="loading" border stripe max-height="400" empty-text="暂无周转率数据">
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
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { turnoverAPI, materialAPI } from '@/api/services'
import * as echarts from 'echarts'

export default {
  name: 'TurnoverReport',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const chartRef = ref(null)
    const categories = ref([])
    let chart = null
    const form = reactive({ period_days: 30, category_id: null })

    async function loadCategories() {
      try {
        const res = await materialAPI.getCategories()
        categories.value = res.data || []
      } catch (e) {
        console.error('加载分类失败', e)
      }
    }

    async function loadData() {
      loading.value = true
      try {
        const params = { period_days: form.period_days }
        if (form.category_id) params.category_id = form.category_id
        const res = await turnoverAPI.getList(params)
        const items = res.data?.list || []
        tableData.value = items
        await nextTick()
        renderChart()
      } catch (e) {
        console.error('加载周转率失败', e)
        ElMessage.error('加载库存周转率失败')
        tableData.value = []
      } finally {
        loading.value = false
      }
    }

    function renderChart() {
      if (!chartRef.value) return
      if (chart) {
        try { chart.dispose() } catch (e) { /* ignore */ }
      }
      chart = echarts.init(chartRef.value)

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

    function onResize() {
      try { chart?.resize() } catch (e) { /* ignore */ }
    }

    watch(() => form.period_days, () => loadData())
    watch(() => form.category_id, () => loadData())

    onMounted(() => {
      loadCategories()
      loadData()
      window.addEventListener('resize', onResize)
    })

    onBeforeUnmount(() => {
      window.removeEventListener('resize', onResize)
      try { chart?.dispose() } catch (e) { /* ignore */ }
    })

    return { loading, tableData, chartRef, categories, form, loadData }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.chart-container { height: 320px; margin-bottom: 16px; }
</style>
