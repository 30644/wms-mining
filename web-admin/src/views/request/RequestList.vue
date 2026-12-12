<template>
  <div class="request-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>领料申请列表</span>
          <el-button type="primary" @click="handleAdd">新增申请</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="申请单号">
          <el-input v-model="searchForm.order_no" placeholder="请输入单号" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable @change="loadData" style="width: 150px">
            <el-option label="待提交" value="draft" />
            <el-option label="待班长审批" value="pending_team_leader" />
            <el-option label="待部门审批" value="pending_dept_leader" />
            <el-option label="已审批" value="pending_warehouse_outbound" />
            <el-option label="已驳回" value="leader_rejected" />
            <el-option label="已领料" value="completed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="order_no" label="申请单号" width="150" sortable />
        <el-table-column prop="department_name" label="申请部门" width="120" sortable />
        <el-table-column prop="requester_name" label="申请人" width="80" sortable />
        <el-table-column prop="total_quantity" label="总数量" width="80" sortable />
        <el-table-column prop="use_purpose" label="用途" min-width="150" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'草稿',value:'draft'},{text:'待审批',value:'pending'},{text:'已通过',value:'approved'},{text:'已驳回',value:'rejected'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusName(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请时间" width="160" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button
              v-if="row.status === 'draft' || row.status === 'leader_rejected'"
              type="warning" link @click="handleResubmit(row)"
            >{{ row.status === 'leader_rejected' ? '重新提交' : '提交审批' }}</el-button>
            <el-button type="success" link @click="handleCopy(row)">再次申领</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { requestAPI } from '@/api/services'

export default {
  name: 'RequestList',
  setup() {
    const router = useRouter()
    const loading = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ order_no: '', status: '' })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

    const getStatusType = (status) => {
      const map = { draft: 'info', pending_team_leader: 'warning', pending_dept_leader: 'warning', pending_warehouse_outbound: 'success', leader_rejected: 'danger', completed: 'primary' }
      return map[status] || 'info'
    }
    const getStatusName = (status) => {
      const map = { draft: '待提交', pending_team_leader: '待班长审批', pending_dept_leader: '待部门审批', pending_warehouse_outbound: '已审批', leader_rejected: '已驳回', completed: '已领料' }
      return map[status] || status
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = { ...searchForm, page: pagination.page, page_size: pagination.pageSize }
        if (params.order_no) {
          params.search = params.order_no
        }
        delete params.order_no
        const res = await requestAPI.list(params)
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }

    const handleAdd = () => { router.push('/request/create') }
    const handleView = (row) => { router.push(`/request/create?id=${row.id}`) }
    const handleCopy = (row) => { router.push(`/request/create?copy_from=${row.id}`) }
    const handleResubmit = async (row) => {
      try {
        await requestAPI.submit(row.id)
        ElMessage.success('提交审批成功')
        loadData()
      } catch (error) {
        ElMessage.error(error?.response?.data?.detail || '提交失败')
      }
    }
    const handleReset = () => {
      Object.assign(searchForm, { order_no: '', status: '' })
      loadData()
    }

    onMounted(() => { loadData() })
    return { loading, tableData, searchForm, pagination, getStatusType, getStatusName, loadData, handleAdd, handleView, handleCopy, handleResubmit, handleReset }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>