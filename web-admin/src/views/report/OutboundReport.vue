<template>
  <div class="outbound-report">
    <el-card>
      <template #header>
        <div class="card-header"><span>出库频次分析</span></div>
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
        <el-form-item label="TOP N">
          <el-input-number v-model="form.top_n" :min="5" :max="100" style="width:120px" />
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
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="specification" label="规格" width="100" />
        <el-table-column prop="unit" label="单位" width="60" />
        <el-table-column prop="outbound_count" label="出库次数" width="90" sortable />
        <el-table-column prop="total_quantity" label="出库总量" width="100" sortable />
        <el-table-column label="出库金额" width="120" sortable>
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
  name: 'OutboundReport',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const chartRef = ref(null)
    let chart = null

    const form = reactive({
      period: 'month',
      dateRange: null,
      top_n: 20,
    })

    async function loadData() {
      loading.value = true
      try {
        const params = { period: form.period, top_n: form.top_n }
        if (form.dateRange) {
          params.start_date = form.dateRange[0]
          params.end_date = form.dateRange[1]
        }
        const res = await reportAPI.outboundFrequency(params)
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
      const data = tableData.value.slice(0, 15).reverse()
      chart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 80, right: 80, top: 30, bottom: 60 },
        xAxis: { type: 'category', data: data.map(d => d.material_code), axisLabel: { rotate: 30, fontSize: 10 } },
        yAxis: { type: 'value', name: '次数 / 金额' },
        series: [
          {
            name: '出库次数', type: 'bar', data: data.map(d => d.outbound_count),
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                { offset: 0, color: '#409eff' }, { offset: 1, color: '#79bbff' }
              ]),
              borderRadius: [4, 4, 0, 0],
            },
          },
          {
            name: '出库金额', type: 'bar', data: data.map(d => d.total_amount),
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                { offset: 0, color: '#67c23a' }, { offset: 1, color: '#95d475' }
              ]),
              borderRadius: [4, 4, 0, 0],
            },
          },
        ]
      })
    }

    function onResize() { try { chart?.resize() } catch(e){} }

    function handleReset() {
      form.period = 'month'
      form.dateRange = null
      form.top_n = 20
      loadData()
    }

    watch(() => form.period, () => loadData())
    watch(() => form.dateRange, () => { if (form.dateRange) loadData() })
    watch(() => form.top_n, () => loadData())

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
