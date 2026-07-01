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
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="操作人姓名/角色/操作类型/内容" clearable style="width: 260px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-select v-model="searchForm.action" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="新增" value="create" />
            <el-option label="编辑" value="update" />
            <el-option label="删除" value="delete" />
            <el-option label="审批" value="approve" />
            <el-option label="驳回" value="reject" />
            <el-option label="执行" value="execute" />
            <el-option label="提交" value="submit" />
            <el-option label="作废" value="cancel" />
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
        <el-table-column prop="role" label="角色" width="100" sortable />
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
import { ElMessage } from 'element-plus'
import { logAPI } from '@/api/services'

export default {
  name: 'OperationLog',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ keyword: '', username: '', action: '', dateRange: [] })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    
    const actionMap = [
      { key: 'create', label: '新增', type: 'success' },
      { key: 'update', label: '编辑', type: 'warning' },
      { key: 'delete', label: '删除', type: 'danger' },
      { key: 'approve', label: '审批', type: 'primary' },
      { key: 'reject', label: '驳回', type: 'danger' },
      { key: 'execute', label: '执行', type: 'info' },
      { key: 'submit', label: '提交', type: '' },
      { key: 'cancel', label: '作废', type: 'danger' },
      { key: 'review', label: '审核', type: 'primary' },
      { key: 'process', label: '处理', type: 'warning' },
      { key: 'login', label: '登录', type: '' },
    ]
    const getActionType = (action) => {
      const m = actionMap.find(a => (action || '').includes(a.key))
      return m?.type || 'info'
    }
    const getActionName = (action) => {
      const m = actionMap.find(a => (action || '').includes(a.key))
      return m?.label || action
    }
    const loadData = async () => {
      loading.value = true
      try {
        const params = { page: pagination.page, page_size: pagination.pageSize }
        if (searchForm.keyword) params.keyword = searchForm.keyword
        if (searchForm.username) params.username = searchForm.username
        if (searchForm.action) params.action = searchForm.action
        if (searchForm.dateRange?.length === 2) { params.start_date = searchForm.dateRange[0]; params.end_date = searchForm.dateRange[1] }
        const res = await logAPI.list(params)
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) {
        console.error(error)
        ElMessage.error('加载操作日志失败')
      }
      finally { loading.value = false }
    }
    const handleExport = async () => {
      try {
        const params = {}
        if (searchForm.keyword) params.keyword = searchForm.keyword
        if (searchForm.username) params.username = searchForm.username
        if (searchForm.action) params.action = searchForm.action
        if (searchForm.dateRange?.length === 2) { params.start_date = searchForm.dateRange[0]; params.end_date = searchForm.dateRange[1] }
        const response = await logAPI.exportLogs(params)
        const blob = response.data || response
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url; a.download = `操作日志_${new Date().toISOString().slice(0,10)}.csv`
        a.click()
        URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      } catch (e) {
        console.error('Export failed', e)
        ElMessage.error('导出失败')
      }
    }
    const handleReset = () => { Object.assign(searchForm, { keyword: '', username: '', action: '', dateRange: [] }); loadData() }
    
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