<template>
  <div class="post-approval">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>事后审批 <el-tag type="danger" size="small" style="margin-left: 8px;">紧急领料</el-tag></span>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="50" />
        <el-table-column prop="outbound_no" label="出库单号" width="170" />
        <el-table-column prop="creator_name" label="操作人" width="90" />
        <el-table-column prop="material_name" label="物料名称" width="140" show-overflow-tooltip />
        <el-table-column prop="location_code" label="出库库位" width="100" />
        <el-table-column prop="quantity" label="数量" width="70" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ row.status_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="recipient_name" label="领用人" width="90" />
        <el-table-column prop="recipient_department" label="领用部门" width="100" />
        <el-table-column prop="reason" label="原因" min-width="120" show-overflow-tooltip />
        <el-table-column prop="created_at" label="出库时间" width="155">
          <template #default="{ row }">
            <span style="font-size:13px">{{ row.created_at ? row.created_at.slice(0, 16).replace('T', ' ') : '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" size="small" @click="handleAcknowledge(row)">已悉知</el-button>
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

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="紧急出库详情" width="600px" destroy-on-close>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="出库单号" :span="2">{{ detail.outbound_no }}</el-descriptions-item>
        <el-descriptions-item label="出库类型">{{ detail.outbound_type_name }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusType(detail.status)" size="small">{{ detail.status_name }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="物料名称">{{ detail.material_name }}</el-descriptions-item>
        <el-descriptions-item label="物料编码">{{ detail.material_code || '-' }}</el-descriptions-item>
        <el-descriptions-item label="规格型号">{{ detail.specification || '-' }}</el-descriptions-item>
        <el-descriptions-item label="出库库位">{{ detail.location_code }}</el-descriptions-item>
        <el-descriptions-item label="数量">{{ detail.quantity }}</el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detail.creator_name }}</el-descriptions-item>
        <el-descriptions-item label="领用人" :span="2">{{ detail.recipient_name }}</el-descriptions-item>
        <el-descriptions-item label="领用部门" :span="2">{{ detail.recipient_department }}</el-descriptions-item>
        <el-descriptions-item label="用途" :span="2">{{ detail.reason || '-' }}</el-descriptions-item>
        <el-descriptions-item label="出库时间" :span="2">{{ detail.created_at ? detail.created_at.slice(0, 16).replace('T', ' ') : '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { outboundAPI } from '@/api/services'

export default {
  name: 'PostApprovalList',
  setup() {
    const loading = ref(false)
    const submitting = ref(false)
    const tableData = ref([])
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    const detailVisible = ref(false)
    const detail = reactive({})

    const statusType = (s) => ({ out_of_stock: 'success', approved: 'success' }[s] || 'info')

    const loadData = async () => {
      loading.value = true
      try {
        const res = await outboundAPI.getPostApprovalList({
          page: pagination.page,
          page_size: pagination.pageSize,
        })
        tableData.value = res.data?.list || []
        pagination.total = res.data?.total || 0
      } catch (e) {
        console.error(e)
      } finally {
        loading.value = false
      }
    }

    const handleView = (row) => {
      Object.assign(detail, row)
      detailVisible.value = true
    }

    const handleAcknowledge = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确认已知悉紧急出库单 ${row.outbound_no}？`,
          '事后确认',
          { type: 'info', confirmButtonText: '已悉知', cancelButtonText: '取消' }
        )
      } catch { return }

      submitting.value = true
      try {
        await outboundAPI.postApprove(row.id, {
          action: 'acknowledge',
          comment: '已悉知',
        })
        ElMessage.success('已知悉')
        loadData()
      } catch (e) {
        ElMessage.error(e.message || '操作失败')
      } finally {
        submitting.value = false
      }
    }

    onMounted(() => loadData())

    return {
      loading, submitting, tableData, pagination,
      detailVisible, detail,
      statusType, loadData, handleView, handleAcknowledge,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; font-size: 16px; font-weight: 600; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>
