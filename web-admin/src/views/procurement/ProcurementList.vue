<template>
  <div class="procurement-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>采购需求列表</span>
          <el-button type="primary" @click="handleAdd">新增采购</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="单号/物料名称" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 150px">
            <el-option label="草稿" value="draft" />
            <el-option label="待领导审核" value="pending_leader_review" />
            <el-option label="待采购处理" value="pending_procurement" />
            <el-option label="采购处理中" value="procurement_processing" />
            <el-option label="已推送到货" value="arrival_pending" />
            <el-option label="领导已驳回" value="leader_rejected" />
            <el-option label="采购已驳回" value="procurement_rejected" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="request_no" label="单号" width="180" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" />
        <el-table-column label="规格型号" width="120">
          <template #default="{ row }">{{ row.specification || '-' }}</template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="requester_name" label="申请人" width="80" />
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusName(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160">
          <template #default="{ row }">{{ row.created_at ? row.created_at.slice(0, 16).replace('T', ' ') : '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="danger" link @click="handleDelete(row)" v-if="row.status === 'draft'">删除</el-button>
            <el-button type="success" link @click="handleLeaderApprove(row)" v-if="row.status === 'pending_leader_review'">审核通过</el-button>
            <el-button type="danger" link @click="handleLeaderReject(row)" v-if="row.status === 'pending_leader_review'">驳回</el-button>
            <el-button type="success" link @click="handleProcurementAccept(row)" v-if="row.status === 'pending_procurement'">接受处理</el-button>
            <el-button type="warning" link @click="handleConfirmOrder(row)" v-if="row.status === 'procurement_processing'">确认订单</el-button>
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

    <!-- 查看详情弹窗 -->
    <el-dialog v-model="detailVisible" title="采购需求详情" width="600px">
      <div v-if="detailRow">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="单号" :span="2">{{ detailRow.request_no }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ detailRow.material_name }}</el-descriptions-item>
          <el-descriptions-item label="规格型号">{{ detailRow.specification || '-' }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ detailRow.quantity }}</el-descriptions-item>
          <el-descriptions-item label="单位">{{ detailRow.unit || '-' }}</el-descriptions-item>
          <el-descriptions-item label="申请人">{{ detailRow.requester_name }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(detailRow.status)" size="small">{{ getStatusName(detailRow.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="紧急程度">
            <el-tag v-if="detailRow.urgency_level === 'urgent'" type="warning" size="small">紧急</el-tag>
            <el-tag v-else-if="detailRow.urgency_level === 'very_urgent'" type="danger" size="small">非常紧急</el-tag>
            <span v-else>普通</span>
          </el-descriptions-item>
          <el-descriptions-item label="用途说明" :span="2">{{ detailRow.reason || '-' }}</el-descriptions-item>
          <el-descriptions-item label="领导审核人">{{ detailRow.leader_reviewer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审核意见">{{ detailRow.leader_comment || '-' }}</el-descriptions-item>
          <el-descriptions-item label="采购员">{{ detailRow.procurement_officer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="采购备注">{{ detailRow.procurement_comment || '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="2">{{ detailRow.created_at ? detailRow.created_at.slice(0, 16).replace('T', ' ') : '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <!-- 领导审核弹窗 -->
    <el-dialog v-model="approveVisible" title="领导审核" width="400px">
      <el-form>
        <el-form-item label="审核意见">
          <el-input v-model="approveComment" type="textarea" :rows="3" placeholder="请输入审核意见（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveVisible = false">取消</el-button>
        <el-button type="success" @click="confirmApprove" :loading="approveLoading">审核通过</el-button>
      </template>
    </el-dialog>

    <!-- 采购处理弹窗 -->
    <el-dialog v-model="processVisible" title="采购处理" width="500px">
      <el-form>
        <el-form-item label="处理意见">
          <el-input v-model="processComment" type="textarea" :rows="2" placeholder="可选" />
        </el-form-item>
        <el-form-item label="预计交货日期">
          <el-date-picker v-model="processDeliveryDate" type="date" placeholder="选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="processVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAccept" :loading="processLoading">接受处理</el-button>
      </template>
    </el-dialog>

    <!-- 确认订单弹窗 -->
    <el-dialog v-model="confirmOrderVisible" title="确认采购订单" width="500px">
      <div v-if="confirmOrderRow">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="采购单号" :span="2">{{ confirmOrderRow.request_no }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ confirmOrderRow.material_name }}</el-descriptions-item>
          <el-descriptions-item label="规格型号">{{ confirmOrderRow.specification || '-' }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ confirmOrderRow.quantity }}</el-descriptions-item>
          <el-descriptions-item label="用途">{{ confirmOrderRow.reason || '-' }}</el-descriptions-item>
        </el-descriptions>
        <el-form style="margin-top: 16px">
          <el-form-item label="供应商" required>
            <el-input v-model="confirmOrderSupplier" placeholder="请输入供应商名称" />
          </el-form-item>
          <el-form-item label="预计到货日期">
            <el-date-picker
              v-model="confirmOrderDate"
              type="date"
              placeholder="选择预计到货日期"
              style="width: 100%"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="confirmOrderVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmOrderSubmit" :loading="confirmOrderLoading">
          确认并生成到货单
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { procurementAPI } from '@/api/services'

export default {
  name: 'ProcurementList',
  setup() {
    const router = useRouter()
    const loading = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ keyword: '', status: '' })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

    const getStatusType = (status) => {
      const map = {
        draft: 'info',
        pending_leader_review: 'warning',
        pending_procurement: 'warning',
        procurement_processing: 'primary',
        arrival_pending: 'success',
        leader_rejected: 'danger',
        procurement_rejected: 'danger'
      }
      return map[status] || 'info'
    }
    const getStatusName = (status) => {
      const map = {
        draft: '草稿',
        pending_leader_review: '待领导审核',
        pending_procurement: '待采购处理',
        procurement_processing: '采购处理中',
        arrival_pending: '已推送到货',
        leader_rejected: '领导已驳回',
        procurement_rejected: '采购已驳回'
      }
      return map[status] || status
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = { ...searchForm, page: pagination.page, page_size: pagination.pageSize }
        // 只传非空参数
        Object.keys(params).forEach(k => { if (!params[k]) delete params[k] })
        const res = await procurementAPI.list(params)
        tableData.value = res.data?.list || []
        pagination.total = res.data?.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }

    const handleAdd = () => { router.push('/procurement/create') }

    const handleReset = () => {
      Object.assign(searchForm, { keyword: '', status: '' })
      loadData()
    }

    // 查看详情
    const detailVisible = ref(false)
    const detailRow = ref(null)

    const handleView = async (row) => {
      try {
        const res = await procurementAPI.getDetail(row.id)
        detailRow.value = res.data || row
        detailVisible.value = true
      } catch (error) {
        // 降级显示行数据
        detailRow.value = row
        detailVisible.value = true
      }
    }

    // 删除（仅草稿）
    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm(`确定删除采购需求「${row.request_no}」吗？`, '提示', { type: 'warning' })
        await procurementAPI.delete(row.id)
        ElMessage.success('删除成功')
        loadData()
      } catch (error) { if (error !== 'cancel') console.error(error) }
    }

    // 领导审核
    const approveVisible = ref(false)
    const approveRow = ref(null)
    const approveComment = ref('')
    const approveLoading = ref(false)
    const approveIsReject = ref(false)

    const handleLeaderApprove = (row) => {
      approveRow.value = row
      approveComment.value = ''
      approveIsReject.value = false
      approveVisible.value = true
    }

    const handleLeaderReject = (row) => {
      approveRow.value = row
      approveComment.value = ''
      approveIsReject.value = true
      approveVisible.value = true
    }

    const confirmApprove = async () => {
      approveLoading.value = true
      try {
        if (approveIsReject.value) {
          await procurementAPI.leaderReject(approveRow.value.id, approveComment.value)
          ElMessage.success('已驳回')
        } else {
          await procurementAPI.leaderApprove(approveRow.value.id, approveComment.value)
          ElMessage.success('审核通过')
        }
        approveVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.message || '操作失败')
      } finally { approveLoading.value = false }
    }

    // 采购处理
    const processVisible = ref(false)
    const processRow = ref(null)
    const processComment = ref('')
    const processDeliveryDate = ref('')
    const processLoading = ref(false)

    const handleProcurementAccept = (row) => {
      processRow.value = row
      processComment.value = ''
      processDeliveryDate.value = ''
      processVisible.value = true
    }

    const confirmAccept = async () => {
      processLoading.value = true
      try {
        await procurementAPI.procurementAccept(processRow.value.id, {
          procurement_comment: processComment.value || undefined,
          expected_delivery_date: processDeliveryDate.value || undefined
        })
        ElMessage.success('已接受处理')
        processVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.message || '操作失败')
      } finally { processLoading.value = false }
    }

    // 确认订单
    const confirmOrderVisible = ref(false)
    const confirmOrderRow = ref(null)
    const confirmOrderSupplier = ref('')
    const confirmOrderDate = ref('')
    const confirmOrderLoading = ref(false)

    const handleConfirmOrder = (row) => {
      confirmOrderRow.value = row
      confirmOrderSupplier.value = ''
      confirmOrderDate.value = ''
      confirmOrderVisible.value = true
    }

    const confirmOrderSubmit = async () => {
      if (!confirmOrderSupplier.value.trim()) {
        ElMessage.warning('请输入供应商名称')
        return
      }
      confirmOrderLoading.value = true
      try {
        await procurementAPI.confirmOrder(confirmOrderRow.value.id, {
          supplier: confirmOrderSupplier.value.trim(),
          expected_arrival_date: confirmOrderDate.value || undefined,
        })
        ElMessage.success('订单确认成功，已生成待到货入库单')
        confirmOrderVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.message || '确认订单失败')
      } finally { confirmOrderLoading.value = false }
    }

    onMounted(() => { loadData() })

    return {
      loading, tableData, searchForm, pagination, getStatusType, getStatusName, loadData,
      handleAdd, handleReset, handleView, handleDelete,
      detailVisible, detailRow,
      approveVisible, approveRow, approveComment, approveLoading, handleLeaderApprove, handleLeaderReject, confirmApprove,
      processVisible, processRow, processComment, processDeliveryDate, processLoading, handleProcurementAccept, confirmAccept,
      confirmOrderVisible, confirmOrderRow, confirmOrderSupplier, confirmOrderDate, confirmOrderLoading, handleConfirmOrder, confirmOrderSubmit
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>
