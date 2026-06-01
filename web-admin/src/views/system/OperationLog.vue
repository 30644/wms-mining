<template>
  <div class="operation-log">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>操作日志</span>
          <el-button @click="handleExport">导出</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="操作人">
          <el-input v-model="searchForm.username" placeholder="请输入操作人" clearable />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-select v-model="searchForm.action" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="新增" value="create" />
            <el-option label="编辑" value="update" />
            <el-option label="删除" value="delete" />
            <el-option label="审核" value="approve" />
            <el-option label="执行" value="execute" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker v-model="searchForm.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="username" label="操作人" width="100" sortable />
        <el-table-column prop="real_name" label="姓名" width="100" sortable />
        <el-table-column prop="action" label="操作类型" width="80" sortable :filters="[{text:'新增',value:'create'},{text:'编辑',value:'update'},{text:'删除',value:'delete'},{text:'审核',value:'approve'},{text:'执行',value:'execute'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)" size="small">{{ getActionName(row.action) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="module" label="模块" width="100" sortable />
        <el-table-column prop="content" label="操作内容" min-width="200" sortable />
        <el-table-column prop="ip" label="IP地址" width="120" sortable />
        <el-table-column prop="create_time" label="操作时间" width="160" sortable />
      </el-table>
      <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="loadData" @current-change="loadData" />
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { logAPI } from '@/api/services'

export default {
  name: 'OperationLog',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ username: '', action: '', dateRange: [] })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    
    const getActionType = (action) => ({ create: 'success', update: 'warning', delete: 'danger', approve: 'primary', execute: 'info' }[action] || 'info')
    const getActionName = (action) => ({ create: '新增', update: '编辑', delete: '删除', approve: '审核', execute: '执行' }[action] || action)
    const loadData = async () => {
      loading.value = true
      try {
        const params = { ...searchForm, page: pagination.page, page_size: pagination.pageSize }
        if (searchForm.dateRange?.length === 2) { params.start_date = searchForm.dateRange[0]; params.end_date = searchForm.dateRange[1] }
        const res = await logAPI.list(params)
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    const handleExport = () => { console.log('export') }
    const handleReset = () => { Object.assign(searchForm, { username: '', action: '', dateRange: [] }); loadData() }
    
    onMounted(() => { loadData() })
    return { loading, tableData, searchForm, pagination, getActionType, getActionName, loadData, handleExport, handleReset }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>