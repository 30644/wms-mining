<template>
  <div class="purchase-list">
    <!-- 搜索条件 -->
    <el-card shadow="never" class="search-card">
      <el-form :model="queryParams" inline>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部状态" clearable style="width:160px">
            <el-option label="全部" value="" />
            <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="queryParams.keyword" placeholder="单号/备注" clearable style="width:180px" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width:240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button type="success" @click="handleCreate">新建采购</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表 -->
    <el-card shadow="never" class="table-card">
      <el-table :data="list" v-loading="loading" stripe border style="width:100%">
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="purchase_no" label="采购单号" width="160" />
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="material_spec" label="规格型号" width="120" show-overflow-tooltip />
        <el-table-column prop="material_unit" label="单位" width="60" align="center" />
        <el-table-column prop="quantity" label="数量" width="80" align="center" />
        <el-table-column prop="warehouse_name" label="仓库" width="120" />
        <el-table-column prop="applicant_name" label="申请人" width="100" />
        <el-table-column label="状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请日期" width="160" />
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="handleDetail(row)">详情</el-button>
            <el-button
              v-if="row.status === 'approved' && hasPermission('purchase:execute')"
              size="small" type="success" link @click="handleExecute(row)"
            >确认采购</el-button>
            <el-button
              v-if="['draft','pending_team_leader','pending_technical','pending_auditor','approved'].includes(row.status) && hasPermission('purchase:cancel')"
              size="small" type="danger" link @click="handleCancel(row)"
            >作废</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.pageSize"
        :total="total"
        layout="total, prev, pager, next, jumper"
        @current-change="fetchData"
        style="margin-top:16px; justify-content:flex-end"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="采购清单详情" width="600px">
      <el-descriptions :column="2" border v-if="detailData">
        <el-descriptions-item label="采购单号" span="2">{{ detailData.purchase_no }}</el-descriptions-item>
        <el-descriptions-item label="物料编码">{{ detailData.material_code }}</el-descriptions-item>
        <el-descriptions-item label="物料名称">{{ detailData.material_name }}</el-descriptions-item>
        <el-descriptions-item label="规格型号" span="2">{{ detailData.material_spec }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{ detailData.material_unit }}</el-descriptions-item>
        <el-descriptions-item label="数量">{{ detailData.quantity }}</el-descriptions-item>
        <el-descriptions-item label="仓库">{{ detailData.warehouse_name }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ detailData.applicant_name }}</el-descriptions-item>
        <el-descriptions-item label="当前状态" span="2">
          <el-tag :type="getStatusType(detailData.status)" size="small">{{ detailData.status_name }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item v-if="detailData.reviewer_name" label="审核人">{{ detailData.reviewer_name }}</el-descriptions-item>
        <el-descriptions-item v-if="detailData.review_comment" label="审核意见" span="2">{{ detailData.review_comment }}</el-descriptions-item>
        <el-descriptions-item v-if="detailData.purchaser_name" label="采购员">{{ detailData.purchaser_name }}</el-descriptions-item>
        <el-descriptions-item label="来源">{{ detailData.source === 'alert' ? '预警触发' : '手动创建' }}</el-descriptions-item>
        <el-descriptions-item label="备注" span="2">{{ detailData.remark || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ detailData.created_at }}</el-descriptions-item>
        <el-descriptions-item v-if="detailData.reviewed_at" label="审核时间">{{ detailData.reviewed_at }}</el-descriptions-item>
        <el-descriptions-item v-if="detailData.completed_at" label="完成时间" span="2">{{ detailData.completed_at }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 新建采购对话框 -->
    <el-dialog v-model="createVisible" title="新建采购申请" width="550px">
      <el-form :model="createForm" ref="createFormRef" label-width="100px" :rules="createRules">
        <el-form-item label="物料方式">
          <el-radio-group v-model="createForm.material_mode">
            <el-radio value="existing">现有物料</el-radio>
            <el-radio value="new">新增物料</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="createForm.material_mode === 'existing'" label="选择物料" prop="material_id">
          <el-select
            v-model="createForm.material_id"
            filterable
            remote
            reserve-keyword
            placeholder="搜索物料"
            :remote-method="searchMaterial"
            :loading="materialLoading"
            style="width:100%"
          >
            <el-option
              v-for="m in materialOptions"
              :key="m.id"
              :label="`${m.code} - ${m.name}`"
              :value="m.id"
            />
          </el-select>
        </el-form-item>
        <template v-if="createForm.material_mode === 'new'">
          <el-form-item label="物料名称" prop="material_name">
            <el-input v-model="createForm.material_name" placeholder="输入新物料名称" />
          </el-form-item>
          <el-form-item label="规格型号">
            <el-input v-model="createForm.material_spec" placeholder="规格型号（选填）" />
          </el-form-item>
          <el-form-item label="单位" prop="material_unit">
            <el-input v-model="createForm.material_unit" placeholder="如：个、台、套" style="width:120px" />
          </el-form-item>
          <el-form-item label="物料分类">
            <el-input v-model="createForm.material_category_name" placeholder="分类名称（选填，默认通用物资）" />
          </el-form-item>
        </template>
        <el-form-item label="仓库" prop="warehouse_id">
          <el-select v-model="createForm.warehouse_id" placeholder="选择仓库" style="width:100%">
            <el-option v-for="w in warehouseOptions" :key="w.id" :label="w.name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="数量" prop="quantity">
          <el-input-number v-model="createForm.quantity" :min="0.01" :precision="2" style="width:100%" />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="createForm.remark" type="textarea" :rows="2" maxlength="200" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateSubmit" :loading="submitLoading">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { purchaseAPI } from '@/api/services'
import { materialAPI } from '@/api/services'
import { warehouseAPI } from '@/api/services'
import { useStore } from '@/stores'

const store = useStore()
const hasPermission = (perm) => store.hasPermission(perm)

// 查询参数
const queryParams = reactive({
  status: '',
  keyword: '',
  page: 1,
  pageSize: 20,
})
const dateRange = ref([])

const statusOptions = [
  { value: 'pending_team_leader', label: '待班长审批' },
  { value: 'pending_technical', label: '待技术员审批' },
  { value: 'pending_auditor', label: '待审核员审批' },
  { value: 'approved', label: '已审批' },
  { value: 'rejected', label: '已驳回' },
  { value: 'completed', label: '已采购' },
  { value: 'cancelled', label: '已作废' },
]

const list = ref([])
const total = ref(0)
const loading = ref(false)

// 详情
const detailVisible = ref(false)
const detailData = ref(null)

// 新建
const createVisible = ref(false)
const createForm = reactive({
  material_mode: 'existing',
  material_id: null,
  material_name: '',
  material_spec: '',
  material_unit: '个',
  material_category_name: '',
  warehouse_id: null,
  quantity: 1,
  remark: '',
})
const createRules = {
  warehouse_id: [{ required: true, message: '请选择仓库', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }],
}
const createFormRef = ref(null)
const submitLoading = ref(false)
const materialOptions = ref([])
const materialLoading = ref(false)
const warehouseOptions = ref([])

const getStatusType = (status) => {
  const map = {
    draft: 'info',
    pending_team_leader: 'warning',
    pending_technical: 'warning',
    pending_auditor: 'warning',
    approved: 'success',
    rejected: 'danger',
    completed: '',
    cancelled: 'info',
  }
  return map[status] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { skip: (queryParams.page - 1) * queryParams.pageSize, limit: queryParams.pageSize }
    if (queryParams.status) params.status = queryParams.status
    if (queryParams.keyword) params.keyword = queryParams.keyword
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await purchaseAPI.list(params)
    list.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (e) {
    ElMessage.error(e.message || '获取列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.status = ''
  queryParams.keyword = ''
  dateRange.value = []
  queryParams.page = 1
  fetchData()
}

const handleDetail = async (row) => {
  try {
    const res = await purchaseAPI.getDetail(row.id)
    detailData.value = res.data
    detailVisible.value = true
  } catch (e) {
    ElMessage.error(e.message || '获取详情失败')
  }
}

const handleCreate = () => {
  createForm.material_mode = 'existing'
  createForm.material_id = null
  createForm.material_name = ''
  createForm.material_spec = ''
  createForm.material_unit = '个'
  createForm.material_category_name = ''
  createForm.warehouse_id = null
  createForm.quantity = 1
  createForm.remark = ''
  materialOptions.value = []
  loadWarehouses()
  createVisible.value = true
}

const loadWarehouses = async () => {
  try {
    const res = await warehouseAPI.list({ limit: 999 })
    warehouseOptions.value = res.data?.list || res.data || []
  } catch (e) {
    // ignore
  }
}

const searchMaterial = async (query) => {
  if (!query) return
  materialLoading.value = true
  try {
    const res = await materialAPI.list({ keyword: query, limit: 20 })
    materialOptions.value = res.data?.list || []
  } catch (e) {
    // ignore
  } finally {
    materialLoading.value = false
  }
}

const handleCreateSubmit = async () => {
  // 根据物料方式校验
  if (createForm.material_mode === 'existing' && !createForm.material_id) {
    ElMessage.warning('请选择物料')
    return
  }
  if (createForm.material_mode === 'new' && !createForm.material_name?.trim()) {
    ElMessage.warning('请输入物料名称')
    return
  }
  const valid = await createFormRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    const payload = {
      warehouse_id: createForm.warehouse_id,
      quantity: createForm.quantity,
      remark: createForm.remark || undefined,
    }
    if (createForm.material_mode === 'existing') {
      payload.material_id = createForm.material_id
    } else {
      payload.material_name = createForm.material_name.trim()
      if (createForm.material_spec) payload.material_spec = createForm.material_spec
      if (createForm.material_unit) payload.material_unit = createForm.material_unit
      if (createForm.material_category_name) payload.material_category_name = createForm.material_category_name
    }
    await purchaseAPI.create(payload)
    ElMessage.success('采购申请提交成功，等待审批')
    createVisible.value = false
    fetchData()
  } catch (e) {
    ElMessage.error(e.message || '提交失败')
  } finally {
    submitLoading.value = false
  }
}

const handleExecute = async (row) => {
  try {
    await ElMessageBox.confirm(`确认已完成采购单 ${row.purchase_no} 的采购？`, '确认采购', {
      type: 'warning', confirmButtonText: '确认采购', cancelButtonText: '取消',
    })
    await purchaseAPI.execute(row.id)
    ElMessage.success('采购完成')
    fetchData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '操作失败')
  }
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm(`确认作废采购单 ${row.purchase_no}？`, '作废确认', {
      type: 'warning', confirmButtonText: '确认作废', cancelButtonText: '取消',
    })
    await purchaseAPI.cancel(row.id, { reason: '手动作废' })
    ElMessage.success('已作废')
    fetchData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '操作失败')
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.search-card { margin-bottom: 12px; }
.table-card { min-height: 400px; }
</style>
