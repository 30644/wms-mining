<template>
  <div class="slow-moving">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>呆滞物料分析</span>
          <el-button @click="handleExport">导出</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="仓库">
          <el-select v-model="searchForm.warehouse_id" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option v-for="item in warehouseList" :key="item.id" :label="item.warehouse_name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="呆滞天数">
          <el-input-number v-model="searchForm.days" :min="30" :step="30" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe show-summary>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="150" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="120" sortable />
        <el-table-column prop="quantity" label="库存数量" width="100" sortable />
        <el-table-column prop="last_outbound_date" label="最后出库日期" width="120" sortable />
        <el-table-column prop="days_since_last_outbound" label="呆滞天数" width="100" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-warning': row.days_since_last_outbound > 90 }">{{ row.days_since_last_outbound }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_value" label="库存价值" width="120" sortable>
          <template #default="{ row }">¥{{ row.total_value }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { reportAPI, warehouseAPI } from '@/api/services'

export default {
  name: 'SlowMoving',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const warehouseList = ref([])
    const searchForm = reactive({ warehouse_id: '', days: 90 })
    
    const loadWarehouse = async () => { const res = await warehouseAPI.list(); warehouseList.value = res.data.list || [] }
    const loadData = async () => {
      loading.value = true
      try {
        const res = await reportAPI.getSlowMoving(searchForm)
        tableData.value = res.data.list || []
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    const handleExport = () => { console.log('export') }
    
    onMounted(() => { loadWarehouse(); loadData() })
    return { loading, tableData, warehouseList, searchForm, loadData, handleExport }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.text-warning { color: #e6a23c; font-weight: 600; }
</style>