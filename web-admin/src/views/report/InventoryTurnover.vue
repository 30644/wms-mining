<template>
  <div class="inventory-turnover">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存周转率分析</span>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="分析周期">
          <el-select v-model="periodDays" @change="loadData" style="width:150px">
            <el-option :value="30" label="近30天" />
            <el-option :value="60" label="近60天" />
            <el-option :value="90" label="近90天" />
            <el-option :value="180" label="近180天" />
          </el-select>
        </el-form-item>
        <el-form-item label="物料分类">
          <el-select v-model="categoryId" placeholder="全部" clearable filterable @change="loadData" style="width:180px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
      </el-form>

      <div v-if="summary" class="summary-bar">
        <span>物料总数: <b>{{ summary.total_materials }}</b></span>
        <span style="margin-left:30px">平均周转率: <b>{{ summary.avg_turnover_rate }}</b></span>
      </div>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="150" sortable />
        <el-table-column prop="category_name" label="分类" width="100" sortable />
        <el-table-column prop="out_qty" label="出库量" width="90" align="right" sortable />
        <el-table-column prop="avg_stock" label="平均库存" width="100" align="right" sortable />
        <el-table-column prop="turnover_rate" label="周转率" width="90" align="right" sortable>
          <template #default="{ row }">
            <el-tag :type="row.turnover_rate >= 1 ? 'success' : row.turnover_rate >= 0.5 ? 'warning' : 'danger'" size="small">
              {{ row.turnover_rate }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="turnover_days" label="周转天数" width="100" align="right" sortable />
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { turnoverAPI } from '@/api/services'
import { materialAPI } from '@/api/services'

export default {
  name: 'InventoryTurnover',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const periodDays = ref(30)
    const categoryId = ref(null)
    const categories = ref([])
    const summary = ref(null)
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategoryList()
        categories.value = res.data?.list || []
      } catch (e) { console.error(e) }
    }

    const loadData = async () => {
      loading.value = true
      try {
        const res = await turnoverAPI.getList({
          period_days: periodDays.value,
          category_id: categoryId.value || undefined,
          page: pagination.page,
          page_size: pagination.pageSize,
        })
        tableData.value = res.data?.list || []
        pagination.total = res.data?.total || 0
        summary.value = res.data?.summary || null
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    onMounted(() => { loadCategories(); loadData() })

    return { loading, tableData, periodDays, categoryId, categories, summary, pagination, loadData }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.summary-bar { margin-bottom: 16px; font-size: 14px; color: #606266; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>
