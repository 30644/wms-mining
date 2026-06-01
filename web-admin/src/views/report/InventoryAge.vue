<template>
  <div class="inventory-age">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库龄分析</span>
          <el-button @click="handleExport">导出</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="仓库">
          <el-select v-model="warehouseId" placeholder="全部" clearable @change="loadData" style="width:200px">
            <el-option v-for="w in warehouseList" :key="w.id" :label="w.warehouse_name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="物料分类">
          <el-select v-model="categoryId" placeholder="全部" clearable filterable @change="loadData" style="width:200px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
      </el-form>

      <!-- 库龄分布图 -->
      <el-row :gutter="20" class="chart-row">
        <el-col :span="12">
          <div ref="pieChart" style="height:300px"></div>
        </el-col>
        <el-col :span="12">
          <div ref="barChart" style="height:300px"></div>
        </el-col>
      </el-row>

      <!-- 分布统计表 -->
      <el-table :data="distributionData" border stripe size="small" class="dist-table">
        <el-table-column prop="level" label="库龄层级" width="150" sortable />
        <el-table-column prop="material_count" label="物料种类数" width="120" align="center" sortable />
        <el-table-column prop="total_qty" label="库存数量" align="right" sortable />
      </el-table>

      <!-- 明细表 -->
      <el-table :data="tableData" v-loading="loading" border stripe class="detail-table">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="140" sortable />
        <el-table-column prop="specification" label="规格" width="100" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="100" sortable />
        <el-table-column prop="quantity" label="库存量" width="90" align="right" sortable />
        <el-table-column prop="first_inbound_date" label="最早入库" width="110" sortable />
        <el-table-column prop="age_days" label="库龄(天)" width="90" align="right" sortable />
        <el-table-column prop="age_level" label="库龄分级" width="120">
          <template #default="{ row }">
            <el-tag :type="row.age_days > 365 ? 'danger' : row.age_days > 180 ? 'warning' : 'info'" size="small">
              {{ row.age_level }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { reportAPI, warehouseAPI } from '@/api/services'
import { materialAPI } from '@/api/services'
import * as echarts from 'echarts'

export default {
  name: 'InventoryAge',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const distributionData = ref([])
    const warehouseId = ref(null)
    const categoryId = ref(null)
    const warehouseList = ref([])
    const categories = ref([])
    const pieChart = ref(null)
    const barChart = ref(null)

    let pieInstance = null
    let barInstance = null

    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list()
        warehouseList.value = res.data?.list || []
      } catch (e) { console.error(e) }
    }

    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategoryList()
        categories.value = res.data?.list || []
      } catch (e) { console.error(e) }
    }

    const renderCharts = (distribution) => {
      nextTick(() => {
        const labels = distribution.map(d => d.level)
        const counts = distribution.map(d => d.material_count)
        const qtys = distribution.map(d => d.total_qty)

        if (pieInstance) pieInstance.dispose()
        if (barInstance) barInstance.dispose()

        pieInstance = echarts.init(pieChart.value)
        pieInstance.setOption({
          title: { text: '库龄分布(物料种类)', left: 'center', textStyle: { fontSize: 14 } },
          tooltip: { trigger: 'item' },
          series: [{
            type: 'pie',
            radius: ['30%', '60%'],
            data: labels.map((l, i) => ({ name: l, value: counts[i] })),
            label: { formatter: '{b}\n{d}%' },
          }],
        })

        barInstance = echarts.init(barChart.value)
        barInstance.setOption({
          title: { text: '库龄分布(库存数量)', left: 'center', textStyle: { fontSize: 14 } },
          tooltip: { trigger: 'axis' },
          xAxis: { type: 'category', data: labels },
          yAxis: { type: 'value' },
          series: [{ type: 'bar', data: qtys, itemStyle: { color: '#409eff' } }],
        })
      })
    }

    const loadData = async () => {
      loading.value = true
      try {
        const res = await reportAPI.getInventoryAge({
          warehouse_id: warehouseId.value || undefined,
          category_id: categoryId.value || undefined,
        })
        tableData.value = res.data?.list || []
        distributionData.value = res.data?.distribution || []
        renderCharts(res.data?.distribution || [])
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    const handleExport = () => {
      const params = new URLSearchParams({
        warehouse_id: warehouseId.value || '',
        category_id: categoryId.value || '',
      })
      window.open(`/api/report/inventory-age/export?${params}`, '_blank')
    }

    onMounted(() => { loadWarehouses(); loadCategories(); loadData() })

    return { loading, tableData, distributionData, warehouseId, categoryId, warehouseList, categories, pieChart, barChart, loadData, handleExport }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.chart-row { margin-bottom: 20px; }
.dist-table { margin-bottom: 20px; }
.detail-table { margin-top: 16px; }
</style>
