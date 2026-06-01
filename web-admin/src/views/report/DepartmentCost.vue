<template>
  <div class="dept-cost">
    <el-card>
      <template #header>
        <div class="card-header"><span>部门领料金额分析</span></div>
      </template>

      <el-form :inline="true" :model="form" class="search-form">
        <el-form-item label="统计周期">
          <el-select v-model="form.period" style="width:120px">
            <el-option label="按月" value="month" />
            <el-option label="按季度" value="quarter" />
            <el-option label="按年" value="year" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker v-model="form.dateRange" type="daterange" range-separator="至"
            start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD"
            />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <div ref="chartRef" style="height:350px; margin-bottom:16px"></div>

      <el-table :data="tableData" v-loading="loading" border stripe max-height="400">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="period" label="周期" width="100" sortable />
        <el-table-column prop="department" label="领用部门" width="120" sortable />
        <el-table-column prop="order_count" label="出库单数" width="90" sortable />
        <el-table-column prop="total_quantity" label="领料总量" width="100" sortable />
        <el-table-column label="领料金额" width="130" sortable>
          <template #default="{ row }">¥{{ row.total_amount?.toLocaleString() }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { reportAPI } from '@/api/services'
import * as echarts from 'echarts'

export default {
  name: 'DepartmentCost',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const chartRef = ref(null)
    let chart = null

    const form = reactive({
      period: 'month',
      dateRange: null,
    })

    async function loadData() {
      loading.value = true
      try {
        const params = { period: form.period }
        if (form.dateRange) {
          params.start_date = form.dateRange[0]
          params.end_date = form.dateRange[1]
        }
        const res = await reportAPI.departmentCost(params)
        tableData.value = res.data || []
        await nextTick()
        renderChart()
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    function renderChart() {
      if (!chartRef.value) return
      if (chart) { try { chart.dispose() } catch(e){} }
      chart = echarts.init(chartRef.value)

      // 聚合各部门总金额
      const deptMap = {}
      tableData.value.forEach(r => {
        deptMap[r.department] = (deptMap[r.department] || 0) + r.total_amount
      })
      const sorted = Object.entries(deptMap).sort((a, b) => b[1] - a[1]).slice(0, 12)

      chart.clear()
      chart.setOption({
        tooltip: { trigger: 'axis', formatter: p => `${p[0].name}<br/>¥${p[0].value}` },
        grid: { left: 100, right: 40, top: 20, bottom: 50 },
        xAxis: { type: 'value', name: '金额(¥)' },
        yAxis: { type: 'category', data: sorted.map(s => s[0]).reverse(), axisLabel: { fontSize: 12 } },
        series: [{
          type: 'bar', data: sorted.map(s => s[1]).reverse(),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#409eff' }, { offset: 1, color: '#67c23a' }
            ]),
            borderRadius: [0, 4, 4, 0],
          },
        }]
      })
    }

    function onResize() { try { chart?.resize() } catch(e){} }

    function handleReset() {
      form.period = 'month'
      form.dateRange = null
      loadData()
    }

    watch(() => form.period, () => loadData())
    watch(() => form.dateRange, () => { if (form.dateRange) loadData() })

    onMounted(() => { loadData(); window.addEventListener('resize', onResize) })
    onBeforeUnmount(() => {
      window.removeEventListener('resize', onResize)
      try { chart?.dispose() } catch(e){}
    })

    return { loading, tableData, chartRef, form, loadData, handleReset }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
