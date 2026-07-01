<template>
  <div class="data-reconciliation">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>账务核对</span>
          <el-button type="primary" @click="handleSync">同步NC数据</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="仓库">
          <el-select v-model="searchForm.warehouse_id" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option v-for="item in warehouseList" :key="item.id" :label="item.warehouse_name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="月份">
          <el-date-picker v-model="searchForm.month" type="month" placeholder="请选择月份" value-format="YYYY-MM" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>
      <div ref="chartRef" style="height:300px; margin-bottom:20px"></div>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="150" sortable />
        <el-table-column prop="wms_quantity" label="WMS数量" width="100" sortable />
        <el-table-column prop="nc_quantity" label="NC数量" width="100" sortable />
        <el-table-column prop="diff_quantity" label="差异数量" width="100" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.diff_quantity !== 0 }">{{ row.diff_quantity }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="wms_amount" label="WMS金额" width="120" sortable>
          <template #default="{ row }">¥{{ row.wms_amount }}</template>
        </el-table-column>
        <el-table-column prop="nc_amount" label="NC金额" width="120" sortable>
          <template #default="{ row }">¥{{ row.nc_amount }}</template>
        </el-table-column>
        <el-table-column prop="diff_amount" label="差异金额" width="120" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.diff_amount !== 0 }">¥{{ row.diff_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.diff_quantity === 0 ? 'success' : 'danger'" size="small">{{ row.diff_quantity === 0 ? '一致' : '差异' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <div class="summary">
        <span>WMS总金额：¥{{ summary.wmsAmount }}</span>
        <span>NC总金额：¥{{ summary.ncAmount }}</span>
        <span>差异金额：¥{{ summary.diffAmount }}</span>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { reportAPI, warehouseAPI } from '@/api/services'
import * as echarts from 'echarts'

export default {
  name: 'DataReconciliation',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const warehouseList = ref([])
    const chartRef = ref(null)
    let chart = null
    const searchForm = reactive({ warehouse_id: '', month: new Date().toISOString().slice(0, 7) })

    const summary = computed(() => {
      const wmsAmount = tableData.value.reduce((sum, row) => sum + (row.wms_amount || 0), 0)
      const ncAmount = tableData.value.reduce((sum, row) => sum + (row.nc_amount || 0), 0)
      return { wmsAmount: wmsAmount.toFixed(2), ncAmount: ncAmount.toFixed(2), diffAmount: (wmsAmount - ncAmount).toFixed(2) }
    })

    const loadWarehouse = async () => { const res = await warehouseAPI.list(); warehouseList.value = res.data.list || [] }
    const loadData = async () => {
      loading.value = true
      try {
        const res = await reportAPI.getDataReconciliation(searchForm)
        tableData.value = res.data.list || []
        await nextTick()
        renderChart()
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    const renderChart = () => {
      if (!chartRef.value) return
      if (chart) { try { chart.dispose() } catch(e){} }
      chart = echarts.init(chartRef.value)
      const top = tableData.value.slice(0, 12).reverse() // bottom→top
      if (top.length === 0) {
        chart.setOption({
          title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#909399', fontSize: 14 } },
        })
        return
      }
      chart.setOption({
        tooltip: { trigger: 'axis', formatter: p => `${p[0].name}<br/>WMS: ${p[0].value}  |  NC: ${p[1].value}` },
        grid: { left: 100, right: 60, top: 10, bottom: 30 },
        legend: { data: ['WMS', 'NC'], bottom: 0 },
        xAxis: { type: 'value', name: '数量' },
        yAxis: { type: 'category', data: top.map(d => d.material_name || d.material_code), axisLabel: { fontSize: 11 } },
        series: [
          {
            name: 'WMS', type: 'bar', data: top.map(d => d.wms_quantity),
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                { offset: 0, color: '#409eff' }, { offset: 1, color: '#79bbff' }
              ]),
              borderRadius: [0, 6, 6, 0],
            },
          },
          {
            name: 'NC', type: 'bar', data: top.map(d => d.nc_quantity),
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                { offset: 0, color: '#67c23a' }, { offset: 1, color: '#95d475' }
              ]),
              borderRadius: [0, 6, 6, 0],
            },
          },
        ],
      })
    }
    const handleSync = async () => {
      try {
        const res = await reportAPI.syncNCData(searchForm)
        ElMessage.success(res?.message || '同步成功')
        loadData()
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || '同步失败'
        ElMessage.error(msg)
      }
    }

    onMounted(() => { loadWarehouse(); loadData() })
    onBeforeUnmount(() => { if (chart) { chart.dispose() } })
    return { loading, tableData, warehouseList, chartRef, searchForm, summary, loadData, handleSync }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.text-danger { color: #f56c6c; font-weight: 600; }
.summary { margin-top: 20px; padding: 15px; background: #f5f7fa; border-radius: 4px; display: flex; gap: 30px; font-weight: 600; }
</style>