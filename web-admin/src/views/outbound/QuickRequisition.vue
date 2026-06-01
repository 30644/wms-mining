<template>
  <div class="history-requisition">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>历史领料</span>
        </div>
      </template>

      <TableScrollWrapper>
        <el-table :data="tableData" v-loading="loading" border stripe @sort-change="handleSortChange" style="min-width: 900px">
          <el-table-column type="index" label="序号" width="50" />
          <el-table-column prop="material_name" label="物料名称" width="140" show-overflow-tooltip />
          <el-table-column prop="material_code" label="物料编码" width="110" />
          <el-table-column prop="specification" label="规格型号" width="120" show-overflow-tooltip />
          <el-table-column prop="unit" label="单位" width="60" />
          <el-table-column prop="total_quantity" label="数量" width="80" sortable="custom" />
          <el-table-column prop="use_purpose" label="用途" min-width="140" show-overflow-tooltip />
          <el-table-column prop="urgency_level" label="类型" width="80">
            <template #default="{ row }">
              <el-tag :type="row.urgency_level === 'urgent' || row.urgency_level === 'very_urgent' ? 'danger' : ''" size="small">
                {{ row.urgency_level === 'urgent' || row.urgency_level === 'very_urgent' ? '紧急' : '普通' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="申请时间" width="155" sortable="custom">
            <template #default="{ row }">
              <span style="font-size:13px">{{ row.created_at ? row.created_at.slice(0, 16).replace('T', ' ') : '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100" fixed="right">
            <template #default="{ row }">
              <el-button type="danger" size="small" :loading="reorderLoading === row.id" @click="handleQuickReorder(row)">
                再次领用
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </TableScrollWrapper>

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
import { ElMessage, ElMessageBox } from 'element-plus'
import { requestAPI } from '@/api/services'
import { useStore } from '@/stores'
import TableScrollWrapper from '@/components/TableScrollWrapper.vue'

export default {
  name: 'QuickRequisition',
  components: { TableScrollWrapper },
  setup() {
    const store = useStore()
    const loading = ref(false)
    const reorderLoading = ref(null)
    const tableData = ref([])
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    const sortParams = reactive({ sort_by: 'created_at', sort_order: 'desc' })

    const loadData = async () => {
      loading.value = true
      try {
        const params = {
          page: pagination.page,
          page_size: pagination.pageSize,
          sort_by: sortParams.sort_by,
          sort_order: sortParams.sort_order,
          requester_id: store.user?.id,
        }
        const res = await requestAPI.list(params)
        tableData.value = res.data?.list || []
        pagination.total = res.data?.total || 0
      } catch (e) {
        console.error(e)
      } finally {
        loading.value = false
      }
    }

    const handleSortChange = ({ prop, order }) => {
      if (order) {
        sortParams.sort_by = prop
        sortParams.sort_order = order === 'ascending' ? 'asc' : 'desc'
      } else {
        sortParams.sort_by = 'created_at'
        sortParams.sort_order = 'desc'
      }
      loadData()
    }

    const handleQuickReorder = async (row) => {
      const materialId = row.material_id
      const quantity = Number(row.total_quantity)
      const isUrgent = row.urgency_level === 'urgent' || row.urgency_level === 'very_urgent'
      const reason = row.use_purpose || '再次领用'

      if (!materialId) {
        ElMessage.error('数据异常：缺少物料ID，请刷新页面后重试')
        return
      }
      if (!quantity || quantity <= 0) {
        ElMessage.error('数据异常：数量无效')
        return
      }

      const typeLabel = isUrgent ? '紧急领料（跳过审批直接出库）' : '普通领料（提交审批流程）'
      try {
        await ElMessageBox.confirm(
          `确认再次领用 "${row.material_name}"？\n数量：${quantity} ${row.unit || ''}\n类型：${typeLabel}\n用途：${reason}`,
          '历史领用',
          { type: 'info', confirmButtonText: '确认领用', cancelButtonText: '取消' }
        )
      } catch { return }

      reorderLoading.value = row.id
      try {
        if (isUrgent) {
          await requestAPI.emergencyOutbound({ material_id: materialId, quantity, reason })
        } else {
          await requestAPI.createAndSubmit({
            material_id: materialId,
            quantity,
            reason,
            urgency_level: 'normal',
          })
        }
        ElMessage.success('领用成功')
        loadData()
      } catch (e) {
        const detail = e.response?.data?.detail
        const msg = Array.isArray(detail) ? detail.join('；') : (detail || e.message || '领用失败')
        ElMessage.error(msg)
      } finally {
        reorderLoading.value = null
      }
    }

    onMounted(() => loadData())

    return {
      loading, reorderLoading, tableData, pagination,
      loadData, handleSortChange, handleQuickReorder,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; font-size: 16px; font-weight: 600; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>
