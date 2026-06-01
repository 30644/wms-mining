<template>
  <div class="slow-moving-report">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>呆滞物料分析</span>
          <div>
            <el-button type="warning" @click="handleGenerateAlerts" :loading="genLoading">生成预警</el-button>
            <el-button @click="handleExport">导出CSV</el-button>
          </div>
        </div>
      </template>

      <el-form :inline="true" :model="form" class="search-form">
        <el-form-item label="滞销天数">
          <el-input-number v-model="form.days" :min="30" :max="730" :step="30" style="width:140px" />
        </el-form-item>
        <el-form-item label="仓库">
          <el-select v-model="form.warehouse_id" clearable placeholder="全部仓库" style="width:160px">
            <el-option v-for="w in warehouses" :key="w.id" :label="w.name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border stripe max-height="500" empty-text="暂无呆滞物料">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="last_outbound_date" label="最后出库日期" width="130" sortable>
          <template #default="{ row }">{{ row.last_outbound_date || '从未出库' }}</template>
        </el-table-column>
        <el-table-column prop="days_since_last_outbound" label="滞销天数" width="100" sortable>
          <template #default="{ row }">
            <el-tag :type="row.days_since_last_outbound > 180 ? 'danger' : 'warning'">{{ row.days_since_last_outbound }}天</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="当前库存" width="100" />
        <el-table-column prop="total_value" label="库存价值" width="120">
          <template #default="{ row }">¥{{ row.total_value?.toLocaleString() }}</template>
        </el-table-column>
        <el-table-column prop="warehouse_name" label="所在仓库" width="110" />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import service, { reportAPI, warehouseAPI } from '@/api/services'

export default {
  name: 'SlowMovingReport',
  setup() {
    const loading = ref(false)
    const genLoading = ref(false)
    const tableData = ref([])
    const warehouses = ref([])
    const form = reactive({ days: 90, warehouse_id: null })

    async function loadWarehouses() {
      try {
        const res = await warehouseAPI.list({ limit: 99 })
        warehouses.value = res.data?.items || []
      } catch (e) {
        console.error('加载仓库失败', e)
      }
    }

    async function loadData() {
      loading.value = true
      try {
        const params = { days: form.days }
        if (form.warehouse_id) params.warehouse_id = form.warehouse_id
        const res = await reportAPI.getSlowMoving(params)
        const items = res.data?.list || []
        tableData.value = items
      } catch (e) {
        console.error('加载呆滞物料失败', e)
        ElMessage.error('加载呆滞物料失败')
        tableData.value = []
      } finally {
        loading.value = false
      }
    }

    async function handleGenerateAlerts() {
      genLoading.value = true
      try {
        const res = await service.post('/api/report/slow-moving/generate-alerts', null, { params: { days: form.days } })
        console.log('generate-alerts response:', res)
        ElMessage.success(res?.message || '预警生成成功')
        await loadData()
      } catch (e) {
        console.error('生成预警失败', e)
        ElMessage.error('生成预警失败: ' + (e.response?.data?.message || e.message))
      } finally {
        genLoading.value = false
      }
    }

    function handleExport() {
      reportAPI.exportSlowMoving({ days: form.days, warehouse_id: form.warehouse_id }).then(res => {
        console.log('export response type:', typeof res, Object.keys(res))
        const blobData = res.data || res
        const blob = blobData instanceof Blob ? blobData : new Blob([blobData], { type: 'text/csv;charset=utf-8' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `呆滞物料_${new Date().toISOString().slice(0, 10)}.csv`
        a.click()
        URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      }).catch(e => {
        console.error('导出失败', e)
        ElMessage.error('导出失败: ' + (e.response?.data?.message || e.message))
      })
    }

    watch(() => form.days, () => loadData())
    watch(() => form.warehouse_id, () => loadData())

    onMounted(() => { loadWarehouses(); loadData() })

    return { loading, genLoading, tableData, warehouses, form, loadData, handleGenerateAlerts, handleExport }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
