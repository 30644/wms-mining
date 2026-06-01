<template>
  <div class="repair-kit-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>维修包列表</span>
          <el-button type="primary" @click="$router.push('/repair-kit/create')">创建维修包</el-button>
        </div>
      </template>

      <!-- 搜索 -->
      <el-form :inline="true" class="search-form">
        <el-form-item>
          <el-input v-model="keyword" placeholder="搜索名称或编码" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item>
          <el-select v-model="isActive" placeholder="状态" clearable style="width:120px">
            <el-option label="已启用" :value="true" />
            <el-option label="已停用" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="list" border stripe v-loading="loading">
        <el-table-column prop="code" label="编码" width="100" />
        <el-table-column prop="name" label="名称" min-width="140" />
        <el-table-column prop="applicable_equipment" label="适用设备" width="140" show-overflow-tooltip />
        <el-table-column prop="item_count" label="物料数" width="70" align="center" />
        <el-table-column prop="total_cost" label="总金额" width="110" align="right">
          <template #default="{ row }">{{ row.total_cost ? row.total_cost.toFixed(2) : '0.00' }}</template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? '启用' : '停用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建人" width="90" />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="success" size="small" @click="openIssueDialog(row)">发放</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadList"
        class="pagination"
      />
    </el-card>

    <!-- 发放对话框 -->
    <el-dialog v-model="issueVisible" title="发放维修包" width="500px">
      <el-form :model="issueForm" label-width="100px">
        <el-form-item label="维修包">
          <span>{{ currentKit?.code }} {{ currentKit?.name }}</span>
        </el-form-item>
        <el-form-item label="出库仓库" required>
          <el-select v-model="issueForm.warehouse_id" style="width:100%" placeholder="请选择仓库">
            <el-option v-for="w in warehouses" :key="w.id" :label="w.name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="领用人">
          <el-input v-model="issueForm.recipient_name" placeholder="领用人姓名" />
        </el-form-item>
        <el-form-item label="领用部门">
          <el-input v-model="issueForm.recipient_department" placeholder="领用部门" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="issueForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="issueVisible = false">取消</el-button>
        <el-button type="primary" :loading="issuing" @click="handleIssue">确认发放</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { repairKitAPI } from '@/api/services'
import { warehouseAPI } from '@/api/services'

const router = useRouter()

const list = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const isActive = ref(null)

// 发放
const issueVisible = ref(false)
const issuing = ref(false)
const currentKit = ref(null)
const warehouses = ref([])
const issueForm = ref({
  warehouse_id: null,
  recipient_name: '',
  recipient_department: '',
  remark: '',
})

function resetSearch() {
  keyword.value = ''
  isActive.value = null
  page.value = 1
  loadList()
}

async function loadList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    if (isActive.value !== null) params.is_active = isActive.value
    const res = await repairKitAPI.list(params)
    list.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (e) {
    ElMessage.error('加载维修包列表失败: ' + e.message)
  } finally {
    loading.value = false
  }
}

function handleEdit(row) {
  router.push(`/repair-kit/edit/${row.id}`)
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定删除维修包「${row.name}」吗？`, '确认删除', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
    const res = await repairKitAPI.delete(row.id)
    ElMessage.success(res.message || '删除成功')
    loadList()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败: ' + e.message)
  }
}

async function openIssueDialog(row) {
  currentKit.value = row
  issueForm.value = { warehouse_id: null, recipient_name: '', recipient_department: '', remark: '' }
  issueVisible.value = true
  try {
    const res = await warehouseAPI.list({ page: 1, page_size: 999 })
    warehouses.value = res.data?.list || []
  } catch (_) {}
}

async function handleIssue() {
  if (!issueForm.value.warehouse_id) {
    ElMessage.warning('请选择出库仓库')
    return
  }
  issuing.value = true
  try {
    const res = await repairKitAPI.issue(currentKit.value.id, issueForm.value)
    ElMessage.success(res.message || '发放成功')
    issueVisible.value = false
    loadList()
  } catch (e) {
    ElMessage.error('发放失败: ' + e.message)
  } finally {
    issuing.value = false
  }
}

onMounted(loadList)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; justify-content: flex-end; }
</style>
