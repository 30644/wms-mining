<template>
  <div class="outbound-report">
    <el-card>
      <template #header>
        <div class="card-header"><span>出库分析</span></div>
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

      <el-table :data="tableData" v-loading="loading" border stripe max-height="400" empty-text="暂无出库数据">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="period" label="周期" width="100" sortable />
        <el-table-column prop="department" label="领用部门" min-width="130" sortable />
        <el-table-column prop="order_count" label="出库单数" width="100" sortable />
        <el-table-column prop="total_quantity" label="出库总量" width="110" sortable />
        <el-table-column label="出库金额" width="140" sortable>
          <template #default="{ row }">¥{{ row.total_amount?.toLocaleString() }}</template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 部门下钻对话框 -->
    <el-dialog v-model="detailVisible" :title="`${detailDept} - 领料明细`" width="900px" @open="loadDetail">
      <el-table :data="detailData" v-loading="detailLoading" border stripe max-height="500" empty-text="暂无明细数据">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="period" label="周期" width="100" sortable />
        <el-table-column prop="department" label="领用部门" width="120" />
        <el-table-column prop="order_count" label="出库单数" width="100" />
        <el-table-column prop="total_quantity" label="出库总量" width="110" />
        <el-table-column label="出库金额" width="140" sortable>
          <template #default="{ row }">¥{{ row.total_amount?.toLocaleString() }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>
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
    })

    // drill-down
    const detailVisible = ref(false)
    const detailDept = ref('')
    const detailData = ref([])
    const detailLoading = ref(false)

    const periodLabel = (p) => ({ month: '月', quarter: '季度', year: '年' }[p] || '月')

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

    async function loadDetail() {
      detailLoading.value = true
      try {
        const params = { period: form.period, department: detailDept.value }
        if (form.dateRange) {
          params.start_date = form.dateRange[0]
          params.end_date = form.dateRange[1]
        }
        const res = await reportAPI.departmentCost(params)
        detailData.value = res.data || []
      } catch (e) { console.error(e) }
      finally { detailLoading.value = false }
    }

    function renderChart() {
      if (!chartRef.value) return
      if (chart) { try { chart.dispose() } catch(e){} }
      chart = echarts.init(chartRef.value)

      // aggregate by department
      const deptMap = {}
      tableData.value.forEach(r => {
        deptMap[r.department] = (deptMap[r.department] || 0) + r.total_amount
      })
      const sorted = Object.entries(deptMap).sort((a, b) => b[1] - a[1]).slice(0, 12)

      if (sorted.length === 0) {
        chart.setOption({
          title: { text: '暂无出库数据', left: 'center', top: 'center', textStyle: { color: '#909399', fontSize: 14 } },
        })
        return
      }

      chart.setOption({
        tooltip: { trigger: 'axis', formatter: p => `${p[0].name}<br/>¥${p[0].value.toLocaleString()}<br/><span style="color:#909399;font-size:11px">点击查看明细</span>` },
        grid: { left: 100, right: 40, top: 20, bottom: 50 },
        xAxis: { type: 'value', name: '金额(¥)' },
        yAxis: { type: 'category', data: sorted.map(s => s[0]).reverse(), axisLabel: { fontSize: 12 } },
        series: [{
          type: 'bar', data: sorted.map(s => s[1]).reverse(),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#409eff' }, { offset: 1, color: '#67c23a' }
            ]),
            borderRadius: [6, 6, 6, 6],
          },
          emphasis: {
            itemStyle: { color: '#e6a23c' },
          },
        }],
      })

      chart.off('click')
      chart.on('click', params => {
        if (params.componentType === 'series') {
          detailDept.value = params.name
          detailVisible.value = true
        }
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

    return { loading, tableData, chartRef, form, loadData, handleReset, detailVisible, detailDept, detailData, detailLoading, loadDetail }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
